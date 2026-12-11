from django.db import transaction
from rest_framework.exceptions import NotFound, ValidationError

from player.models.player import Player
from room.events import PLAYER_KICKED, ROOM_UPDATED, broadcast
from room.models.room import Room, RoomStatusChoice
from room.serializers.room import ReadRoomModelSerializer
from room.services.types import PlayerCreateData, RoomCreateData


class RoomService:
    @staticmethod
    def get_room_by_code(code: str) -> Room:
        try:
            return (
                Room.objects.select_related("host", "host__role")
                .prefetch_related("players", "players__role")
                .get(code=code.upper())
            )
        except Room.DoesNotExist:
            raise NotFound("Room not found")

    @staticmethod
    @transaction.atomic
    def create_room(room: RoomCreateData, player: PlayerCreateData) -> tuple[Room, Player]:
        new_room = Room.objects.create(**room)
        host = Player.objects.create(room=new_room, **player)

        new_room.host = host
        new_room.save(update_fields=["host"])

        return (new_room, host)

    @staticmethod
    @transaction.atomic
    def join_room(code: str, player_body: PlayerCreateData) -> tuple[Room, Player]:
        try:
            room = Room.objects.select_for_update().get(code=code.upper())

        except Room.DoesNotExist:
            raise NotFound("Room not found")

        if room.status != RoomStatusChoice.LOBBY:
            raise ValidationError("Game already started")

        if room.is_full:
            raise ValidationError("Room is full")

        player = Player.objects.create(room=room, **player_body)

        room = RoomService.get_room_by_code(room.code)
        broadcast(room.id, ROOM_UPDATED, ReadRoomModelSerializer(room).data)
        return room, player

    @staticmethod
    @transaction.atomic
    def remove_player(room: Room, player: Player) -> None:
        was_host = room.host_id == player.id
        player.delete()

        next_host = room.players.order_by("joined_at").first()
        if next_host is None:
            room.delete()
            return

        if was_host:
            room.host = next_host
            room.save(update_fields=["host"])

        broadcast(room.id, ROOM_UPDATED, ReadRoomModelSerializer(room).data)

    @staticmethod
    @transaction.atomic
    def kick_player(player_id: str, kicked_by: Player) -> None:
        room = Room.objects.select_for_update().get(id=kicked_by.room.id)

        if room.status != RoomStatusChoice.LOBBY:
            raise ValidationError("Can't kick during the game")

        try:
            player = room.players.get(id=player_id)
        except Player.DoesNotExist:
            raise NotFound("Player not in this room")

        if player.id == kicked_by.id:
            raise ValidationError("Can't kick yourself")

        RoomService.remove_player(room, player)

        broadcast(room.id, PLAYER_KICKED, {"player_id": player_id})
