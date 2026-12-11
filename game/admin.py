from django.contrib import admin

from game.models import Card, CardDraw, GameRound, Vote


@admin.register(Card)
class CardAdmin(admin.ModelAdmin):
    ordering = ("name",)
    list_display = ("name", "rarity")
    list_filter = ("rarity",)
    search_fields = ("name",)


class VoteInline(admin.TabularInline):
    model = Vote
    fields = ("voter", "candidate", "created_at")
    readonly_fields = ("created_at",)
    autocomplete_fields = ("voter", "candidate")
    extra = 0


@admin.register(GameRound)
class GameRoundAdmin(admin.ModelAdmin):
    ordering = ("room", "number")
    list_display = ("room", "number", "kind", "candidate", "started_at", "ends_at", "is_over")
    list_filter = ("kind",)
    list_select_related = ("room", "candidate")
    search_fields = ("room__code",)
    autocomplete_fields = ("candidate",)
    # room is editable=False on the model, so it can only be shown, not changed.
    readonly_fields = ("id", "room")
    inlines = (VoteInline,)

    @admin.display(boolean=True, description="Over")
    def is_over(self, obj: GameRound) -> bool:
        return obj.is_over


@admin.register(CardDraw)
class CardDrawAdmin(admin.ModelAdmin):
    ordering = ("player", "slot_idx")
    list_display = ("player", "card", "slot_idx", "is_picked")
    list_filter = ("is_picked", "card__rarity")
    list_select_related = ("player", "card")
    search_fields = ("player__nickname", "card__name")
    autocomplete_fields = ("player", "card")


@admin.register(Vote)
class VoteAdmin(admin.ModelAdmin):
    ordering = ("-created_at",)
    list_display = ("voter", "candidate", "round", "created_at")
    list_select_related = ("voter", "candidate", "round", "round__room")
    search_fields = ("voter__nickname", "candidate__nickname")
    autocomplete_fields = ("voter", "candidate", "round")
    readonly_fields = ("id", "created_at")
