from django.db import transaction
from rest_framework.exceptions import ValidationError

from player.models.player import Player
from room.events import ROOM_UPDATED, broadcast
from room.models.room import Room, RoomStatusChoice
from room.serializers.room import ReadRoomModelSerializer
from room.services.room import RoomService


class PlayerService:
    @staticmethod
    def set_ready_status(player: Player, value: bool) -> Player:
        if player.room.status != RoomStatusChoice.LOBBY:
            raise ValidationError("Game already started")

        player.is_ready = value
        player.save(update_fields=["is_ready"])

        broadcast(player.room.id, ROOM_UPDATED, ReadRoomModelSerializer(player.room).data)
        return player

    @staticmethod
    @transaction.atomic
    def leave_room(player: Player) -> None:
        room = Room.objects.select_for_update().get(id=player.room_id)

        if room.status == RoomStatusChoice.IN_GAME:
            raise ValidationError("Can't leave during the game")

        RoomService.remove_player(room, player)
