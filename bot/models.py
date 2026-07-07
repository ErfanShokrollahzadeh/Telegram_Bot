from django.db import models


class TelegramUser(models.Model):
    """
    Stores Telegram user data received from incoming updates.

    Each user is uniquely identified by their Telegram chat_id.
    """

    chat_id = models.BigIntegerField(unique=True, db_index=True)
    username = models.CharField(max_length=255, blank=True, default="")
    first_name = models.CharField(max_length=255, blank=True, default="")
    last_name = models.CharField(max_length=255, blank=True, default="")
    is_active = models.BooleanField(
        default=True,
        help_text="Whether this user is actively using the bot.",
    )
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Telegram User"
        verbose_name_plural = "Telegram Users"

    def __str__(self):
        display = self.username or self.first_name or str(self.chat_id)
        return f"@{display}" if self.username else display
