from typing import TYPE_CHECKING

from django.db import models
from django.utils import timezone

from common.models import UUIDModel

if TYPE_CHECKING:
    from django.db.models.fields.related_descriptors import RelatedManager

    from game.models.vote import Vote
    from player.models.player import Player
    from room.models.room import Room


class RoundKindChoices(models.TextChoices):
    SPEECH = "speech", "Speech"
    VOTING = "voting", "Voting"


class GameRound(UUIDModel):
    votes: "RelatedManager[Vote]"

    room: "models.ForeignKey[Room]" = models.ForeignKey(
        "room.Room",
        on_delete=models.CASCADE,
        related_name="rounds",
        editable=False,
    )

    number = models.PositiveSmallIntegerField()
    kind = models.CharField(max_length=30, choices=RoundKindChoices.choices)
    candidate: "models.ForeignKey[Player | None]" = models.ForeignKey(
        "player.Player",
        on_delete=models.SET_NULL,
        related_name="speech_rounds",
        null=True,
        blank=True,
    )

    duration_sec = models.PositiveSmallIntegerField(default=90)

    started_at = models.DateTimeField()
    ends_at = models.DateTimeField()

    @property
    def is_over(self) -> bool:
        return timezone.now() >= self.ends_at

    @property
    def seconds_left(self) -> int:
        remaining = (self.ends_at - timezone.now()).total_seconds()
        return max(int(remaining), 0)

    class Meta:
        ordering = ["number"]
        constraints = [
            models.UniqueConstraint(
                fields=["room", "number"],
                name="unique_round_number_per_room",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.room.code} — round {self.number} ({self.kind})"
