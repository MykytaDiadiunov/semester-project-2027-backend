from typing import TYPE_CHECKING

from django.db import models

if TYPE_CHECKING:
    from django.db.models.fields.related_descriptors import RelatedManager

    from game.models.round import GameRound


class DebateTopic(models.Model):
    id: "int"
    rounds: "RelatedManager[GameRound]"

    text = models.CharField(max_length=255)

    def __str__(self) -> str:
        return f"#{self.id} {self.text}"
