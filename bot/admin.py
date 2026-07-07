from django.contrib import admin

from bot.models import TelegramUser


@admin.register(TelegramUser)
class TelegramUserAdmin(admin.ModelAdmin):
    """Admin view for Telegram users."""

    list_display = ("chat_id", "username", "first_name", "last_name", "is_active", "created_at")
    list_filter = ("is_active", "created_at")
    search_fields = ("username", "first_name", "last_name", "chat_id")
    readonly_fields = ("chat_id", "created_at", "updated_at")
    ordering = ("-created_at",)
