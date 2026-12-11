from rest_framework import serializers

from player.models.player import Player, PlayerRole


class ReadPlayerRoleModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = PlayerRole
        fields = "__all__"


class ReadPlayerModelSerializer(serializers.ModelSerializer):
    role = ReadPlayerRoleModelSerializer(read_only=True)

    class Meta:
        model = Player
        fields = (
            "id",
            "nickname",
            "avatar",
            "is_ready",
            "balance",
            "role",
            "is_host",
        )
        read_only_fields = fields


class ReadPlayerWithTokenModelSerializer(ReadPlayerModelSerializer):
    class Meta(ReadPlayerModelSerializer.Meta):
        fields = (*ReadPlayerModelSerializer.Meta.fields, "session_token")
        read_only_fields = fields


class CreatePlayerInputModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = Player
        fields = ("nickname", "avatar")


class ChangePlayerReadyStatusModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = Player
        fields = ("is_ready",)
        extra_kwargs = {"is_ready": {"required": True}}
