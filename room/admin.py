from django.contrib import admin
from django.db.models import Count, QuerySet
from django.http import HttpRequest

from player.models import Player
from room.models import Room


class PlayerInline(admin.TabularInline):
    model = Player
    fields = ("nickname", "avatar", "role", "balance", "is_ready", "joined_at")
    readonly_fields = ("joined_at",)
    autocomplete_fields = ("role",)
    extra = 0
    show_change_link = True


@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    ordering = ("-created_at",)
    list_display = ("code", "name", "status", "host", "players_count", "max_players", "created_at")
    list_filter = ("status",)
    list_select_related = ("host",)
    search_fields = ("code", "name")
    autocomplete_fields = ("host",)
    readonly_fields = ("id", "code", "created_at")
    inlines = (PlayerInline,)

    def get_queryset(self, request: HttpRequest) -> QuerySet[Room]:
        # Room.players_count reads _players_count, so the list page needs one query instead of one per room.
        return super().get_queryset(request).annotate(_players_count=Count("players"))

    @admin.display(description="Players", ordering="_players_count")
    def players_count(self, obj: Room) -> int:
        return obj.players_count
