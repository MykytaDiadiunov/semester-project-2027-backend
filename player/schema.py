from drf_spectacular.extensions import OpenApiAuthenticationExtension


class PlayerTokenAuthenticationScheme(OpenApiAuthenticationExtension):
    target_class = "player.authentication.PlayerTokenAuthentication"
    name = "PlayerToken"

    def get_security_definition(self, auto_schema):
        return {
            "type": "apiKey",
            "in": "header",
            "name": "Authorization",
            "description": "Player session token. Value: `Player <session_token>`",
        }
