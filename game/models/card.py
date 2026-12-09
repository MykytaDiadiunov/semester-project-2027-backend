from typing import TYPE_CHECKING

from django.db import models

from common.models import UUIDModel

if TYPE_CHECKING:
    from django.db.models.fields.related_descriptors import RelatedManager

    from game.models.round import GameRound
    from player.models.player import Player


class CardRarityChoices(models.TextChoices):
    COMMON = "common", "Common"
    EPIC = "epic", "Epic"
    LEGENDARY = "legendary", "Legendary"


class CardPerkChoices(models.TextChoices):
    ADD_BALANCE = "add_balance", "Add balance"
    STEAL_BALANCE = "steal_balance", "Steal balance"


class Card(models.Model):
    draws: "RelatedManager[CardDraw]"

    name = models.CharField(max_length=150, unique=True)
    description = models.TextField()
    rarity = models.CharField(
        max_length=30,
        choices=CardRarityChoices.choices,
        default=CardRarityChoices.COMMON,
    )
    perk_label = models.CharField(max_length=100)
    perk_type = models.CharField(max_length=50, choices=CardPerkChoices.choices)
    perk_value = models.PositiveIntegerField()

    def __str__(self) -> str:
        return f"{self.name} ({self.rarity})"


class CardDraw(UUIDModel):
    round: "models.ForeignKey[GameRound]" = models.ForeignKey(
        "game.GameRound",
        on_delete=models.CASCADE,
        related_name="draws",
    )
    player: "models.ForeignKey[Player]" = models.ForeignKey(
        "player.Player",
        on_delete=models.CASCADE,
        related_name="draws",
    )
    card = models.ForeignKey(Card, on_delete=models.PROTECT, related_name="draws")

    slot_idx = models.PositiveSmallIntegerField()
    is_picked = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["round", "player", "slot_idx"],
                name="unique_card_slot_per_player_round",
            ),
        ]
