"""
Webhook view for receiving Telegram updates.

Telegram sends a POST request with a JSON body to this endpoint whenever
the bot receives a message.  The URL includes the bot token as a path
segment so that unauthorized requests can be rejected immediately.
"""

import json
import logging

from django.conf import settings
from django.http import HttpRequest, HttpResponseForbidden, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from bot.handlers import route_update

logger = logging.getLogger(__name__)


@csrf_exempt
@require_POST
def webhook_view(request: HttpRequest, bot_token: str) -> JsonResponse:
    """
    Main webhook endpoint: POST /webhook/<bot_token>/

    Security:
        The `bot_token` in the URL is compared against the configured
        TELEGRAM_BOT_TOKEN.  If they don't match the request is rejected
        with HTTP 403.  This prevents third parties from sending fake
        updates to your endpoint.

    Flow:
        1. Validate token
        2. Parse JSON body
        3. Dispatch to handler
        4. Return 200 OK (Telegram requires this to avoid retries)
    """
    # ── Token validation ─────────────────────────────────────────────────
    if bot_token != settings.TELEGRAM_BOT_TOKEN:
        logger.warning("Webhook called with invalid token.")
        return HttpResponseForbidden("Invalid token.")

    # ── Parse the update ─────────────────────────────────────────────────
    try:
        update = json.loads(request.body)
    except json.JSONDecodeError:
        logger.error("Failed to parse webhook JSON body.")
        return JsonResponse({"status": "error", "detail": "Invalid JSON"}, status=400)

    logger.debug("Received update: %s", update)

    # ── Dispatch ─────────────────────────────────────────────────────────
    try:
        route_update(update)
    except Exception:
        # Catch everything so we always return 200 to Telegram.
        # Returning non-200 causes Telegram to retry, which can create loops.
        logger.exception("Error processing update %s", update.get("update_id"))

    return JsonResponse({"status": "ok"})
