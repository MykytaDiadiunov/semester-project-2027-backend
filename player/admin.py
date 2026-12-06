from django.contrib import admin

from player.models import Player, PlayerRole


@admin.register(PlayerRole)
class PlayerRoleAdmin(admin.ModelAdmin):
    ordering = ("name",)
    list_display = ("name", "slug", "start_balance", "action_text")
    list_editable = ("start_balance",)
    search_fields = ("name", "slug")
    prepopulated_fields = {"slug": ("name",)}


@admin.register(Player)
class PlayerAdmin(admin.ModelAdmin):
    ordering = ("-joined_at",)
    list_display = ("nickname", "room", "role", "balance", "is_ready", "is_host", "joined_at")
    list_filter = ("role", "is_ready")
    list_select_related = ("room", "role")
    search_fields = ("nickname", "room__code")
    autocomplete_fields = ("room", "role")
    readonly_fields = ("id", "session_token", "joined_at")

    @admin.display(boolean=True, description="Host")
    def is_host(self, obj: Player) -> bool:
        return obj.is_host
