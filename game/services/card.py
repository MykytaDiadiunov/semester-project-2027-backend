import uuid

from django.db import transaction
from django.db.models import QuerySet
from rest_framework.exceptions import NotFound, ValidationError

from game.models.card import CardDraw
from player.models.player import Player
from room.events import CARD_PICKED, broadcast
from room.models.status import RoomStatusChoice


class CardDrawService:
    @staticmethod
    def get_player_picked_card(player: Player) -> CardDraw:
        try:
            draw = CardDraw.objects.get(player=player, is_picked=True)
        except CardDraw.DoesNotExist:
            raise NotFound("Picked player card not found")

        return draw

    @staticmethod
    def get_player_cards(player: Player) -> QuerySet[CardDraw]:
        return CardDraw.objects.select_related("card").filter(player=player).order_by("slot_idx")

    @staticmethod
    @transaction.atomic
    def pick_card(player: Player, card_draw_id: uuid.UUID) -> CardDraw:
        player = Player.objects.select_for_update(of=("self",)).select_related("room", "role").get(id=player.id)

        if player.room.status != RoomStatusChoice.IN_GAME or player.room.current_round is not None:
            raise ValidationError("Cards can only be picked before the first round")

        draws = CardDraw.objects.filter(player=player)
        if len(draws) == 0:
            raise ValidationError("Player dont have cards")
        elif draws.filter(is_picked=True).exists():
            raise ValidationError("Card already picked")

        try:
            draw = draws.select_related("card").get(id=card_draw_id)
        except CardDraw.DoesNotExist:
            raise NotFound("Card draw not found")

        draw.is_picked = True
        draw.save(update_fields=["is_picked"])

        broadcast(player.room.id, CARD_PICKED, {"player_id": str(player.id)})
        return draw
