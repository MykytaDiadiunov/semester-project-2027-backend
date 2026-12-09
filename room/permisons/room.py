from rest_framework.permissions import BasePermission

from player.models import Player


class IsPlayer(BasePermission):
    def has_permission(self, request, view) -> bool:
        return isinstance(request.user, Player)


class IsRoomHost(BasePermission):
    def has_permission(self, request, view) -> bool:
        player = request.user
        return isinstance(player, Player) and player.is_host
