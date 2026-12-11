from rest_framework import serializers

from player.serializers.player import (
    CreatePlayerInputModelSerializer,
    ReadPlayerModelSerializer,
    ReadPlayerWithTokenModelSerializer,
)
from room.models.room import Room


class ReadRoomModelSerializer(serializers.ModelSerializer):
    players = ReadPlayerModelSerializer(read_only=True, many=True)
    host = ReadPlayerModelSerializer(read_only=True)

    class Meta:
        model = Room
        fields = (
            "id",
            "name",
            "code",
            "max_players",
            "status",
            "host",
            "players",
        )
        read_only_fields = fields


class RoomShortReadModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = Room
        fields = ("id", "name", "code", "max_players", "status")
        read_only_fields = fields


class CreateRoomInputModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = Room
        fields = ("name", "max_players")


class JoinRoomSerializer(serializers.Serializer):
    player = CreatePlayerInputModelSerializer()
    room_code = serializers.CharField(max_length=5)


class CreateRoomModelSerializer(serializers.Serializer):
    room = CreateRoomInputModelSerializer()
    player = CreatePlayerInputModelSerializer()


class RoomResponseSerializer(serializers.Serializer):
    room = ReadRoomModelSerializer(read_only=True)
    player = ReadPlayerWithTokenModelSerializer(read_only=True)
