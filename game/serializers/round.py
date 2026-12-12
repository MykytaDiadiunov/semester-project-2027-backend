from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from game.models.round import GameRound, RoundKindChoices
from game.services.types import VoteProgress
from game.services.vote import VoteService
from player.serializers.player import ReadPlayerModelSerializer
from room.serializers.room import RoomShortReadModelSerializer


class VoteProgressSerializer(serializers.Serializer):
    voted = serializers.IntegerField()
    total = serializers.IntegerField()


class ReadRoundModelSerializer(serializers.ModelSerializer):
    room = RoomShortReadModelSerializer(read_only=True)
    candidate = ReadPlayerModelSerializer(read_only=True)
    vote_progress = serializers.SerializerMethodField()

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
            "vote_progress",
        )
        read_only_fields = fields

    @extend_schema_field(VoteProgressSerializer(allow_null=True))
    def get_vote_progress(self, obj: GameRound) -> VoteProgress | None:
        """How many voters already voted: only for the voting round, so a reloaded page can show it."""
        if obj.kind != RoundKindChoices.VOTING:
            return None
        return VoteService.vote_progress(obj)
