from typing import TYPE_CHECKING

from django.db import models

from common.models import UUIDModel

if TYPE_CHECKING:
    from game.models.round import GameRound
    from player.models.player import Player


class PlayerActionTypeChoices(models.TextChoices):
    SPEECH = "speech", "Speech"
    QUESTION = "question", "Question"
    VOTE = "vote", "Vote"


class PlayerAction(UUIDModel):
    player: "models.ForeignKey[Player]" = models.ForeignKey(
        "player.Player",
        on_delete=models.CASCADE,
        related_name="actions",
    )

    round: "models.ForeignKey[GameRound]" = models.ForeignKey(
        "game.GameRound",
        on_delete=models.CASCADE,
        related_name="actions",
    )

    action_type = models.CharField(max_length=255, choices=PlayerActionTypeChoices.choices)
    payload = models.JSONField()

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self) -> str:
        return f"{self.player.nickname} - round {self.round.number}"
