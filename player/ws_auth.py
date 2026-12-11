from urllib.parse import parse_qs

from channels.db import database_sync_to_async
from channels.middleware import BaseMiddleware

from player.models import Player


@database_sync_to_async
def get_player_by_token(token: str) -> Player | None:
    return Player.objects.filter(session_token=token).first()


class PlayerTokenAuthMiddleware(BaseMiddleware):
    """
    WebSocket version of PlayerTokenAuthentication.

    Browsers can't set headers on a WebSocket, so the token comes in the query string:
    ws://host/ws/room/?token=<session_token>. Puts the player (or None) into scope["player"].
    """

    async def __call__(self, scope, receive, send):
        query = parse_qs(scope.get("query_string", b"").decode())
        token = query.get("token", [None])[0]

        scope["player"] = await get_player_by_token(token) if token else None
        return await super().__call__(scope, receive, send)
