import uuid
from typing import TYPE_CHECKING

from django.db import models

from common.models import UUIDModel
from player.utils.player import generate_session_token

if TYPE_CHECKING:
    from django.db.models.fields.related_descriptors import RelatedManager

    from game.models.card import CardDraw
    from game.models.round import GameRound
    from game.models.vote import Vote
    from room.models import Room

PLAYER_CANDIDATE_SLUG = "kandydat"


class PlayerRole(models.Model):
    players: "RelatedManager[Player]"

    name = models.CharField(max_length=150, unique=True)
    slug = models.SlugField(unique=True)
    description = models.TextField()
    action_text = models.CharField(max_length=150)
    start_balance = models.BigIntegerField(default=100)

    def __str__(self) -> str:
        return f"{self.name} ({self.action_text})"


class Player(UUIDModel):
    draws: "RelatedManager[CardDraw]"
    speech_rounds: "RelatedManager[GameRound]"
    votes_cast: "RelatedManager[Vote]"
    votes_received: "RelatedManager[Vote]"
    room_id: "uuid.UUID"

    session_token = models.CharField(unique=True, max_length=64, editable=False, default=generate_session_token)
    nickname = models.CharField(max_length=50)
    avatar = models.CharField(max_length=200)

    is_ready = models.BooleanField(default=False)

    balance = models.BigIntegerField(default=0)

    room: "models.ForeignKey[Room]" = models.ForeignKey("room.Room", on_delete=models.CASCADE, related_name="players")
    role = models.ForeignKey(
        PlayerRole,
        on_delete=models.SET_NULL,
        related_name="players",
        blank=True,
        null=True,
    )

    joined_at = models.DateTimeField(auto_now_add=True)

    @property
    def is_host(self) -> bool:
        return self.room.host_id == self.id

    @property
    def is_authenticated(self) -> bool:
        return True

    def __str__(self) -> str:
        return self.nickname
