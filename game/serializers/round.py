from rest_framework import serializers

from game.models.round import GameRound
from player.serializers.player import ReadPlayerModelSerializer
from room.serializers.room import RoomShortReadModelSerializer


class ReadRoundModelSerializer(serializers.ModelSerializer):
    room = RoomShortReadModelSerializer(read_only=True)
    candidate = ReadPlayerModelSerializer(read_only=True)

    class Meta:
        model = GameRound
        fields = (
            "id",
            "number",
            "kind",
            "duration_sec",
            "started_at",
            "ends_at",
            "is_over",
            "seconds_left",
            "room",
            "candidate",
        )
        read_only_fields = fields
