from rest_framework import serializers

from game.models.card import Card, CardDraw


class ReadCardModelSerializer(serializers.ModelSerializer):
    class Meta:
        model = Card
        fields = ("id", "name", "description", "rarity")
        read_only_fields = fields


class ReadCardDrawModelSerializer(serializers.ModelSerializer):
    card = ReadCardModelSerializer(read_only=True)

    class Meta:
        model = CardDraw
        fields = ("id", "is_picked", "slot_idx", "card")
        read_only_fields = fields
