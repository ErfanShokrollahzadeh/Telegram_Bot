"""
Lightweight wrapper around the Telegram Bot API.

Uses the `requests` library directly to keep dependencies minimal.
Only the methods needed by the bot are implemented here — extend as needed.

Telegram Bot API reference: https://core.telegram.org/bots/api
"""

import logging

import requests
from django.conf import settings

logger = logging.getLogger(__name__)

BASE_URL = f"https://api.telegram.org/bot{settings.TELEGRAM_BOT_TOKEN}"


def _post(method: str, payload: dict | None = None) -> dict:
    """Send a POST request to the Telegram Bot API and return the JSON response."""
    url = f"{BASE_URL}/{method}"
    try:
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        data = response.json()
        if not data.get("ok"):
            logger.error("Telegram API error: %s", data.get("description"))
        return data
    except requests.RequestException:
        logger.exception("Failed to call Telegram API method %s", method)
        return {"ok": False, "description": "Request failed"}


# ── Messaging ────────────────────────────────────────────────────────────────


def send_message(
    chat_id: int,
    text: str,
    parse_mode: str | None = None,
) -> dict:
    """
    Send a text message to a Telegram chat.

    https://core.telegram.org/bots/api#sendmessage
    """
    payload: dict = {"chat_id": chat_id, "text": text}
    if parse_mode:
        payload["parse_mode"] = parse_mode
    return _post("sendMessage", payload)


# ── Webhook management ──────────────────────────────────────────────────────


def set_webhook(url: str) -> dict:
    """
    Register a webhook URL with Telegram.

    Telegram will POST JSON updates to this URL whenever the bot receives
    a message.

    https://core.telegram.org/bots/api#setwebhook
    """
    payload = {"url": url}
    result = _post("setWebhook", payload)
    if result.get("ok"):
        logger.info("Webhook set successfully: %s", url)
    return result


def delete_webhook() -> dict:
    """
    Remove the current webhook so Telegram stops sending updates.

    https://core.telegram.org/bots/api#deletewebhook
    """
    result = _post("deleteWebhook")
    if result.get("ok"):
        logger.info("Webhook deleted successfully.")
    return result


def get_webhook_info() -> dict:
    """
    Return current webhook status.

    https://core.telegram.org/bots/api#getwebhookinfo
    """
    url = f"{BASE_URL}/getWebhookInfo"
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.RequestException:
        logger.exception("Failed to get webhook info")
        return {"ok": False}
