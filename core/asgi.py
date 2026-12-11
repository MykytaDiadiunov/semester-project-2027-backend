"""
ASGI config for core project.

HTTP goes to the regular Django app, WebSockets go to Channels consumers.
"""

import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "core.settings")

# Django must be set up before importing anything that touches models.
django_asgi_app = get_asgi_application()

from channels.routing import ProtocolTypeRouter, URLRouter  # noqa: E402

from player.ws_auth import PlayerTokenAuthMiddleware  # noqa: E402
from room.routing import websocket_urlpatterns  # noqa: E402

# No origin check: sockets are authenticated by the player token, not cookies,
# so another site can't open a socket on behalf of a player (same as CORS_ALLOW_ALL_ORIGINS for REST).
application = ProtocolTypeRouter(
    {
        "http": django_asgi_app,
        "websocket": PlayerTokenAuthMiddleware(URLRouter(websocket_urlpatterns)),
    }
)
