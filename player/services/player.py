from django.db import transaction
from rest_framework.exceptions import ValidationError

from player.models.player import Player
from room.models.room import Room, RoomStatusChoice
from room.services.room import RoomService


class PlayerService:
    @staticmethod
    def set_ready_status(player: Player, value: bool) -> Player:
        if player.room.status != RoomStatusChoice.LOBBY:
            raise ValidationError("Game already started")

        player.is_ready = value
        player.save(update_fields=["is_ready"])

        return player

    @staticmethod
    @transaction.atomic
    def leave_room(player: Player) -> None:
        room = Room.objects.select_for_update().get(id=player.room_id)
        RoomService.remove_player(room, player)
