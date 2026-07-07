"""
Django management command to register or remove the Telegram webhook.

Usage:
    python3 manage.py set_webhook              # Register the webhook
    python3 manage.py set_webhook --delete      # Remove the webhook
    python3 manage.py set_webhook --info        # Show current webhook status
"""

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError

from bot import telegram_api


class Command(BaseCommand):
    help = "Register, remove, or inspect the Telegram webhook."

    def add_arguments(self, parser):
        parser.add_argument(
            "--delete",
            action="store_true",
            help="Delete the current webhook instead of setting one.",
        )
        parser.add_argument(
            "--info",
            action="store_true",
            help="Display current webhook information.",
        )

    def handle(self, *args, **options):
        token = settings.TELEGRAM_BOT_TOKEN
        if not token:
            raise CommandError(
                "TELEGRAM_BOT_TOKEN is not set. "
                "Add it to your .env file or environment variables."
            )

        # ── Info ─────────────────────────────────────────────────────────
        if options["info"]:
            result = telegram_api.get_webhook_info()
            if result.get("ok"):
                info = result["result"]
                self.stdout.write(self.style.SUCCESS("Current webhook info:"))
                self.stdout.write(f"  URL:              {info.get('url', '(none)')}")
                self.stdout.write(f"  Pending updates:  {info.get('pending_update_count', 0)}")
                if info.get("last_error_message"):
                    self.stdout.write(
                        self.style.WARNING(f"  Last error:       {info['last_error_message']}")
                    )
            else:
                raise CommandError("Failed to retrieve webhook info.")
            return

        # ── Delete ───────────────────────────────────────────────────────
        if options["delete"]:
            result = telegram_api.delete_webhook()
            if result.get("ok"):
                self.stdout.write(self.style.SUCCESS("✅ Webhook deleted successfully."))
            else:
                raise CommandError(f"Failed to delete webhook: {result.get('description')}")
            return

        # ── Set ──────────────────────────────────────────────────────────
        webhook_base = settings.TELEGRAM_WEBHOOK_URL
        if not webhook_base:
            raise CommandError(
                "TELEGRAM_WEBHOOK_URL is not set. "
                "Add it to your .env file (e.g. https://abc123.ngrok-free.app)."
            )

        # Build the full webhook URL: <base>/webhook/<token>/
        webhook_url = f"{webhook_base.rstrip('/')}/webhook/{token}/"

        result = telegram_api.set_webhook(webhook_url)
        if result.get("ok"):
            self.stdout.write(self.style.SUCCESS(f"✅ Webhook set to: {webhook_url}"))
        else:
            raise CommandError(f"Failed to set webhook: {result.get('description')}")
