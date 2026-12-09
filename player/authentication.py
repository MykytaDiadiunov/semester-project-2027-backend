from rest_framework.authentication import BaseAuthentication
from rest_framework.exceptions import AuthenticationFailed

from player.models import Player


class PlayerTokenAuthentication(BaseAuthentication):
    keyword = "Player"

    def authenticate(self, request):
        header = request.headers.get("Authorization")
        if not header:
            return None

        parts = header.split()
        if len(parts) != 2 or parts[0] != self.keyword:
            return None

        try:
            player = Player.objects.select_related("room", "role").get(session_token=parts[1])
        except Player.DoesNotExist:
            raise AuthenticationFailed("Invalid player token")

        return (player, parts[1])

    def authenticate_header(self, request):
        return self.keyword
