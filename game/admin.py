from django.contrib import admin

from game.models import Card, CardDraw, DebateTopic, GameRound, PlayerAction


@admin.register(Card)
class CardAdmin(admin.ModelAdmin):
    ordering = ("name",)
    list_display = ("name", "rarity", "perk_type", "perk_value", "perk_label")
    list_filter = ("rarity", "perk_type")
    search_fields = ("name",)


@admin.register(DebateTopic)
class DebateTopicAdmin(admin.ModelAdmin):
    ordering = ("id",)
    list_display = ("id", "text")
    search_fields = ("text",)


class CardDrawInline(admin.TabularInline):
    model = CardDraw
    fields = ("player", "card", "slot_idx", "is_picked")
    autocomplete_fields = ("player", "card")
    extra = 0


class PlayerActionInline(admin.TabularInline):
    model = PlayerAction
    fields = ("player", "action_type", "payload", "created_at")
    readonly_fields = ("created_at",)
    autocomplete_fields = ("player",)
    extra = 0


@admin.register(GameRound)
class GameRoundAdmin(admin.ModelAdmin):
    list_display = ("room", "number", "topic", "started_at", "ends_at", "is_over")
    list_select_related = ("room", "topic")
    search_fields = ("room__code",)
    autocomplete_fields = ("topic",)
    # room is editable=False on the model, so it can only be shown, not changed.
    readonly_fields = ("id", "room")
    inlines = (CardDrawInline, PlayerActionInline)

    @admin.display(boolean=True, description="Over")
    def is_over(self, obj: GameRound) -> bool:
        return obj.is_over


@admin.register(CardDraw)
class CardDrawAdmin(admin.ModelAdmin):
    ordering = ("round", "player", "slot_idx")
    list_display = ("player", "card", "round", "slot_idx", "is_picked")
    list_filter = ("is_picked", "card__rarity")
    list_select_related = ("player", "card", "round", "round__room")
    search_fields = ("player__nickname", "card__name")
    autocomplete_fields = ("player", "card", "round")


@admin.register(PlayerAction)
class PlayerActionAdmin(admin.ModelAdmin):
    ordering = ("-created_at",)
    list_display = ("player", "action_type", "round", "created_at")
    list_filter = ("action_type",)
    list_select_related = ("player", "round", "round__room")
    search_fields = ("player__nickname",)
    autocomplete_fields = ("player", "round")
    readonly_fields = ("id", "created_at")
