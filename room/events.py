import json
import logging
import uuid
from typing import Any

from asgiref.sync import async_to_sync
from channels.layers import get_channel_layer
from django.core.serializers.json import DjangoJSONEncoder
from django.db import transaction

logger = logging.getLogger(__name__)

# Event names sent to the client as "type"
ROOM_UPDATED = "room_updated"
PLAYER_KICKED = "player_kicked"
GAME_STARTED = "game_started"
CARD_PICKED = "card_picked"
ROUND_STARTED = "round_started"
VOTE_CAST = "vote_cast"
GAME_FINISHED = "game_finished"


def room_group_name(room_id: uuid.UUID | str) -> str:
    return f"room_{room_id}"


def broadcast(room_id: uuid.UUID | str, event: str, data: Any = None) -> None:
    """
    Send an event to every socket of the room.

    Sent only after the current transaction commits: clients never see data that
    is about to be rolled back, and a REST refetch right after the event sees the new state.
    Outside a transaction it is sent right away.
    """
    # serializer.data may hold UUID / datetime / Decimal; the channel layer needs plain types
    payload = json.loads(json.dumps(data, cls=DjangoJSONEncoder))
    group = room_group_name(room_id)

    def send() -> None:
        channel_layer = get_channel_layer()
        if channel_layer is None:
            return
        try:
            async_to_sync(channel_layer.group_send)(group, {"type": "room.event", "event": event, "data": payload})
        except Exception:
            # A dead Redis must not break the REST request that already succeeded
            logger.exception("Failed to broadcast %s to %s", event, group)

    transaction.on_commit(send)
