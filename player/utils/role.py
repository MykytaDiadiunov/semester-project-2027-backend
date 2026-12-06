from player.models import Player, PlayerRole


def assign_role(player: Player, role: PlayerRole) -> None:
    player.role = role
    player.balance = role.start_balance
    player.save(update_fields=["role", "balance"])
