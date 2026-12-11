from typing import TYPE_CHECKING

from django.db import models

from common.models import UUIDModel
from room.models.status import RoomStatusChoice
from room.utils.room import ROOM_CODE_LENGTH, generate_room_code

if TYPE_CHECKING:
    import uuid

    from django.db.models.fields.related_descriptors import RelatedManager

    from game.models.round import GameRound
    from player.models import Player


class Room(UUIDModel):
    players: "RelatedManager[Player]"
    rounds: "RelatedManager[GameRound]"
    host_id: "uuid.UUID | None"

    code = models.CharField(
        max_length=ROOM_CODE_LENGTH,
        unique=True,
        editable=False,
        default=generate_room_code,
    )
    name = models.CharField(max_length=100)
    host = models.OneToOneField(
        "player.Player",
        related_name="hosted_room",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    max_players = models.PositiveSmallIntegerField(default=20)

    status = models.CharField(
        max_length=100,
        choices=RoomStatusChoice.choices,
        default=RoomStatusChoice.LOBBY,
    )

    created_at = models.DateTimeField(auto_now_add=True)

    @property
    def players_count(self) -> int:
        count = getattr(self, "_players_count", None)
        return count if count is not None else self.players.count()

    @property
    def is_full(self) -> bool:
        return self.players_count >= self.max_players

    @property
    def free_slots(self) -> int:
        return max(self.max_players - self.players_count, 0)

    @property
    def current_round(self) -> "GameRound | None":
        return self.rounds.order_by("-number").first()

    def __str__(self) -> str:
        return f"{self.name} ({self.code})"
