"""
Command and message handlers for the Telegram bot.

Each handler receives parsed data from the webhook view and uses
`telegram_api` to send responses back to the user.
"""

import logging

from bot import telegram_api
from bot.models import TelegramUser

logger = logging.getLogger(__name__)


def get_or_create_user(user_data: dict) -> TelegramUser:
    """
    Get or create a TelegramUser from the incoming update's user payload.

    Updates profile fields on every message so they stay current.
    """
    chat_id = user_data.get("id")
    user, created = TelegramUser.objects.update_or_create(
        chat_id=chat_id,
        defaults={
            "username": user_data.get("username", ""),
            "first_name": user_data.get("first_name", ""),
            "last_name": user_data.get("last_name", ""),
            "is_active": True,
        },
    )
    if created:
        logger.info("New user registered: %s (chat_id=%s)", user, chat_id)
    return user


# ── Command Handlers ─────────────────────────────────────────────────────────


def handle_start(chat_id: int, user_data: dict) -> None:
    """Handle the /start command — welcome the user and save their profile."""
    user = get_or_create_user(user_data)
    name = user.first_name or user.username or "there"
    text = (
        f"👋 Hello, {name}!\n\n"
        "I'm your Telegram bot powered by Django.\n\n"
        "Use /help to see what I can do."
    )
    telegram_api.send_message(chat_id, text)


def handle_help(chat_id: int) -> None:
    """Handle the /help command — list available commands."""
    text = (
        "🤖 *Available Commands*\n\n"
        "/start — Start the bot and register\n"
        "/help — Show this help message\n\n"
        "Send me any text and I'll echo it back!"
    )
    telegram_api.send_message(chat_id, text, parse_mode="Markdown")


def handle_text(chat_id: int, text: str) -> None:
    """Handle plain text messages — echo them back to the user."""
    reply = f"📨 You said:\n\n{text}"
    telegram_api.send_message(chat_id, reply)


# ── Router ───────────────────────────────────────────────────────────────────


def route_update(update: dict) -> None:
    """
    Parse a Telegram Update and dispatch to the appropriate handler.

    Supports:
    - Bot commands (/start, /help)
    - Plain text messages (echo)

    Reference: https://core.telegram.org/bots/api#update
    """
    message = update.get("message")
    if not message:
        logger.debug("Update has no 'message' field, skipping: %s", update)
        return

    chat_id = message["chat"]["id"]
    user_data = message.get("from", {})
    text = message.get("text", "")

    # Ensure the user exists in the database
    get_or_create_user(user_data)

    # Route commands
    if text.startswith("/start"):
        handle_start(chat_id, user_data)
    elif text.startswith("/help"):
        handle_help(chat_id)
    elif text:
        handle_text(chat_id, text)
    else:
        logger.debug("Non-text message received from chat_id=%s", chat_id)
