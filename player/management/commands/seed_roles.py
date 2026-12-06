from django.core.management.base import BaseCommand

from player.models import PlayerRole

ROLES = [
    {
        "slug": "kandydat",
        "name": "Kandydat",
        "description": "Walcz o głosy wyborców, bierz udział w debatach i zdobywaj poparcie w sondażach!",
        "action_text": "Wygłoś przemówienie programowe",
        "start_balance": 1_500_000,
    },
    {
        "slug": "telewizja",
        "name": "Telewizja",
        "description": "Prowadź transmisję na żywo, zadawaj podchwytliwe pytania i kontroluj czas antenowy!",
        "action_text": "Zadaj podchwytliwe pytanie na żywo",
        "start_balance": 3_800_000,
    },
    {
        "slug": "wyborca",
        "name": "Wyborca",
        "description": "Oceniaj odpowiedzi kandydatów, bierz udział w sondażach i zadecyduj o wyniku wyborów!",
        "action_text": "Oddaj decydujący głos w sondażu",
        "start_balance": 85_000,
    },
]


class Command(BaseCommand):
    help = "Create default player roles if they do not exist. Existing roles are left untouched."

    def handle(self, *args, **options) -> None:
        for data in ROLES:
            defaults = {key: value for key, value in data.items() if key != "slug"}
            _, created = PlayerRole.objects.get_or_create(slug=data["slug"], defaults=defaults)
            status = "created" if created else "already exists"
            self.stdout.write(f"Role '{data['slug']}' {status}")
