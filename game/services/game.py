import random
from datetime import timedelta

from django.db import transaction
from django.db.models import QuerySet
from django.utils import timezone
from rest_framework.exceptions import NotFound, ValidationError

from game.models.card import Card, CardDraw
from game.models.round import GameRound, RoundKindChoices
from game.serializers.round import ReadRoundModelSerializer
from game.serializers.vote import GameResultsSerializer
from game.services.vote import VoteService
from player.models.player import PLAYER_CANDIDATE_SLUG, Player, PlayerRole
from player.utils.role import assign_role
from room.events import GAME_FINISHED, GAME_STARTED, ROUND_STARTED, broadcast
from room.models.room import Room, RoomStatusChoice
from room.serializers.room import ReadRoomModelSerializer

MIN_PLAYERS = 5
CARDS_PER_PLAYER = 3

ROLE_TABLE: dict[int, dict[str, int]] = {
    5: {"kandydat": 2, "telewizja": 1, "wyborca": 2},
    6: {"kandydat": 2, "telewizja": 1, "wyborca": 3},
    8: {"kandydat": 3, "telewizja": 2, "wyborca": 3},
    10: {"kandydat": 4, "telewizja": 3, "wyborca": 3},
}

ROUND_DURATION = {
    RoundKindChoices.SPEECH: 30,
    RoundKindChoices.VOTING: 120,
}


class GameService:
    @staticmethod
    def get_host_room(host: Player) -> Room:
        return Room.objects.select_for_update().get(id=host.room.id)

    @staticmethod
    def get_room_candidates(room: Room) -> QuerySet[Player]:
        return Player.objects.filter(room=room, role__slug=PLAYER_CANDIDATE_SLUG)

    @staticmethod
    def get_current_round(player: Player):
        last_round = GameRound.objects.filter(room_id=player.room.id).order_by("number").last()
        if not last_round:
            raise NotFound("Round not found")

        return last_round

    @staticmethod
    def role_slugs_for(players_count: int) -> list[str]:
        if players_count < MIN_PLAYERS:
            raise ValidationError(f"Need at least {MIN_PLAYERS} players")

        base = max(size for size in ROLE_TABLE if size <= players_count)
        counts = dict(ROLE_TABLE[base])
        counts["wyborca"] += players_count - base

        return [slug for slug, count in counts.items() for _ in range(count)]

    @staticmethod
    @transaction.atomic
    def assign_roles(room: Room) -> None:
        players = list(room.players.all())

        if not all(player.is_ready for player in players):
            raise ValidationError("Not all players are ready")

        slugs = GameService.role_slugs_for(len(players))
        random.shuffle(slugs)

        roles = {role.slug: role for role in PlayerRole.objects.all()}
        for player, slug in zip(players, slugs):
            assign_role(player, roles[slug])

    @staticmethod
    @transaction.atomic
    def deal_cards(room: Room) -> None:
        candidates = GameService.get_room_candidates(room)
        cards_needed = len(candidates) * CARDS_PER_PLAYER

        cards = list(Card.objects.all())
        if len(cards) < cards_needed:
            raise ValidationError("Not enough cards in the deck")

        picked = random.sample(cards, cards_needed)

        CardDraw.objects.bulk_create(
            CardDraw(player=player, card=card, slot_idx=slot)
            for i, player in enumerate(candidates)
            for slot, card in enumerate(picked[i * CARDS_PER_PLAYER : (i + 1) * CARDS_PER_PLAYER])
        )

    @staticmethod
    @transaction.atomic
    def start_game(host: Player) -> None:
        room = GameService.get_host_room(host)

        if room.status != RoomStatusChoice.LOBBY.value:
            raise ValidationError("Game already started or finished")

        GameService.assign_roles(room)
        GameService.deal_cards(room)

        room.status = RoomStatusChoice.IN_GAME.value
        room.save(update_fields=["status"])

        broadcast(room.id, GAME_STARTED, ReadRoomModelSerializer(room).data)

    @staticmethod
    @transaction.atomic
    def start_next_round(host: Player) -> GameRound | None:
        room = Room.objects.select_for_update().get(id=host.room_id)

        if room.status != RoomStatusChoice.IN_GAME:
            raise ValidationError("The game is not in progress")

        current = room.current_round
        if current is not None and not current.is_over and not GameService.everyone_voted(current):
            raise ValidationError("Current round is not over yet")

        if current is not None and current.kind == RoundKindChoices.VOTING:
            GameService.finish_game(room)
            return None

        candidates = GameService.get_room_candidates(room)

        if current is None and candidates.exclude(draws__is_picked=True).exists():
            raise ValidationError("Not all candidates have picked a card")

        next_candidate = candidates.exclude(speech_rounds__room=room).order_by("?").first()

        kind = RoundKindChoices.SPEECH if next_candidate else RoundKindChoices.VOTING
        duration = ROUND_DURATION[kind]
        now = timezone.now()

        new_round = GameRound.objects.create(
            room=room,
            number=current.number + 1 if current else 1,
            kind=kind,
            candidate=next_candidate,
            duration_sec=duration,
            started_at=now,
            ends_at=now + timedelta(seconds=duration),
        )

        broadcast(room.id, ROUND_STARTED, ReadRoundModelSerializer(new_round).data)
        return new_round

    @staticmethod
    def everyone_voted(game_round: GameRound) -> bool:
        """A voting round can be closed early once every voter has voted."""
        if game_round.kind != RoundKindChoices.VOTING:
            return False
        progress = VoteService.vote_progress(game_round)
        return progress["voted"] >= progress["total"]

    @staticmethod
    def finish_game(room: Room) -> None:
        room.status = RoomStatusChoice.FINISHED
        room.save(update_fields=["status"])
        broadcast(room.id, GAME_FINISHED, GameResultsSerializer(VoteService.get_results(room)).data)
