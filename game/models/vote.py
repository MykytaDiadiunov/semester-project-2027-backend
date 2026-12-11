from typing import TYPE_CHECKING

from django.db import models

from common.models import UUIDModel

if TYPE_CHECKING:
    from game.models.round import GameRound
    from player.models.player import Player


class Vote(UUIDModel):
    round: "models.ForeignKey[GameRound]" = models.ForeignKey(
        "game.GameRound",
        on_delete=models.CASCADE,
        related_name="votes",
    )
    voter: "models.ForeignKey[Player]" = models.ForeignKey(
        "player.Player",
        on_delete=models.CASCADE,
        related_name="votes_cast",
    )
    candidate: "models.ForeignKey[Player]" = models.ForeignKey(
        "player.Player",
        on_delete=models.CASCADE,
        related_name="votes_received",
    )

    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["round", "voter"],
                name="one_vote_per_voter_per_round",
            ),
            models.CheckConstraint(
                condition=~models.Q(voter=models.F("candidate")),
                name="vote_not_for_self",
            ),
        ]

    def __str__(self) -> str:
        return f"{self.voter.nickname} → {self.candidate.nickname} (round {self.round.number})"
