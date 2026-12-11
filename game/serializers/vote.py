from rest_framework import serializers

from game.models.vote import Vote
from game.serializers.card import ReadCardModelSerializer
from game.serializers.round import ReadRoundModelSerializer
from player.serializers.player import ReadPlayerModelSerializer


class VoteReadModelSerializer(serializers.ModelSerializer):
    round = ReadRoundModelSerializer(read_only=True)
    voter = ReadPlayerModelSerializer(read_only=True)
    candidate = ReadPlayerModelSerializer(read_only=True)

    class Meta:
        model = Vote
        fields = (
            "id",
            "round",
            "voter",
            "candidate",
            "created_at",
        )
        read_only_fields = fields


class VoteSerializer(serializers.ModelSerializer):
    class Meta:
        model = Vote
        fields = ("candidate",)


class CandidateResultSerializer(serializers.Serializer):
    player = ReadPlayerModelSerializer(read_only=True)
    votes = serializers.IntegerField(read_only=True)
    is_winner = serializers.BooleanField(read_only=True)
    picked_card = ReadCardModelSerializer(read_only=True, allow_null=True)


class GameResultsSerializer(serializers.Serializer):
    candidates = CandidateResultSerializer(many=True, read_only=True)
    voted = serializers.IntegerField(read_only=True)
    total = serializers.IntegerField(read_only=True)
