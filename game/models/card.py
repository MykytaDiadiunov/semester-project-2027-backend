from typing import TYPE_CHECKING

from django.db import models

from common.models import UUIDModel

if TYPE_CHECKING:
    from django.db.models.fields.related_descriptors import RelatedManager

    from player.models.player import Player


class CardRarityChoices(models.TextChoices):
    COMMON = "common", "Common"
    EPIC = "epic", "Epic"
    LEGENDARY = "legendary", "Legendary"


class Card(models.Model):
    draws: "RelatedManager[CardDraw]"

    name = models.CharField(max_length=150, unique=True)
    description = models.TextField()
    rarity = models.CharField(
        max_length=30,
        choices=CardRarityChoices.choices,
        default=CardRarityChoices.COMMON,
    )

    def __str__(self) -> str:
        return f"{self.name} ({self.rarity})"


class CardDraw(UUIDModel):
    """A card in a player's hand; dealt once for the whole game."""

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
                fields=["player", "slot_idx"],
                name="unique_card_slot_per_player",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.player.nickname} — slot {self.slot_idx}: {self.card.name}"
