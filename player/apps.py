from django.apps import AppConfig


class PlayerConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "player"

    def ready(self) -> None:
        import player.schema  # noqa: F401  registers the Swagger auth scheme
