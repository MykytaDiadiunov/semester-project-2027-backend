import uuid
from collections import Counter

from django.db import transaction
from rest_framework.exceptions import NotFound, ValidationError

from game.models.card import CardDraw
from game.models.round import GameRound, RoundKindChoices
from game.models.vote import Vote
from game.services.types import CandidateResult, GameResults, VoteProgress
from player.models.player import PLAYER_CANDIDATE_SLUG, Player
from room.events import VOTE_CAST, broadcast
from room.models.room import Room, RoomStatusChoice


class VoteService:
    @staticmethod
    def vote_progress(vote_round: GameRound) -> VoteProgress:
        return {
            "voted": vote_round.votes.count(),
            "total": vote_round.room.players.exclude(role__slug=PLAYER_CANDIDATE_SLUG).count(),
        }

    @staticmethod
    def get_results(room: Room) -> GameResults:
        candidates = list(
            Player.objects.filter(room=room, role__slug=PLAYER_CANDIDATE_SLUG)
            .select_related("role")
            .order_by("joined_at")
        )
        votes = Counter(Vote.objects.filter(round__room=room).values_list("candidate_id", flat=True))
        picked_cards = {
            draw.player.id: draw.card
            for draw in CardDraw.objects.filter(player__room=room, is_picked=True).select_related("card", "player")
        }

        max_votes = max((votes[c.id] for c in candidates), default=0)
        results: list[CandidateResult] = [
            {
                "player": candidate,
                "votes": votes[candidate.id],
                "is_winner": max_votes > 0 and votes[candidate.id] == max_votes,
                "picked_card": picked_cards.get(candidate.id),
            }
            for candidate in candidates
        ]
        results.sort(key=lambda r: r["votes"], reverse=True)

        return {
            "candidates": results,
            "voted": sum(votes.values()),
            "total": room.players.exclude(role__slug=PLAYER_CANDIDATE_SLUG).count(),
        }

    @staticmethod
    def get_room_results(player: Player) -> GameResults:
        if player.room.status != RoomStatusChoice.FINISHED:
            raise ValidationError("Game is not finished yet")
        return VoteService.get_results(player.room)

    @staticmethod
    @transaction.atomic
    def vote_for_player(player: Player, candidate_id: uuid.UUID):
        player = Player.objects.select_for_update(of=("self",)).select_related("room", "role").get(id=player.id)
        player_room = player.room

        if player_room.status != RoomStatusChoice.IN_GAME.value:
            raise ValidationError("Game not started or already finished")

        try:
            vote_round = GameRound.objects.get(room=player_room, kind=RoundKindChoices.VOTING.value)
        except GameRound.DoesNotExist:
            raise NotFound("Voting round not started yet")

        if vote_round.is_over:
            raise ValidationError("Round is over")

        try:
            candidate = Player.objects.select_related("role").get(
                id=candidate_id,
                room=player_room,
                role__slug=PLAYER_CANDIDATE_SLUG,
            )
        except Player.DoesNotExist:
            raise NotFound("Candidate not found")

        assert player.role is not None
        if player.role.slug == PLAYER_CANDIDATE_SLUG:
            raise ValidationError("Candidate cannot have a vote")

        if Vote.objects.filter(voter=player).exists():
            raise ValidationError("You already voted")

        vote = Vote.objects.create(
            round=vote_round,
            voter=player,
            candidate=candidate,
        )

        broadcast(player_room.id, VOTE_CAST, VoteService.vote_progress(vote_round))

        return vote
