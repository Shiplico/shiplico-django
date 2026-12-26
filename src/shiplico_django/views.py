from __future__ import annotations

from django.conf import settings
from django.core.cache import caches
from django.http import HttpRequest, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from shiplico import SignatureVerificationError, WebhookEvent, construct_event

from ._delivery_modes import refresh_delivery_modes
from .signals import BY_TYPE, webhook_received

DAY = 86400
"""Shiplico sends a message again for almost six hours."""


@csrf_exempt
@require_POST
def webhook(request: HttpRequest) -> HttpResponse:
    """Checks a message of Shiplico, then gives it to the receivers once."""
    secret = getattr(settings, "SHIPLICO_WEBHOOK_SECRET", None) or ""
    try:
        event = construct_event(request.body, request.headers, secret)
    except SignatureVerificationError as error:
        return HttpResponse(str(error), status=401, content_type="text/plain")

    cache = caches[getattr(settings, "SHIPLICO_WEBHOOK_CACHE", "default")]
    key = f"shiplico:webhook:{event.id}"
    if cache.get(key) is None:
        # Before the receivers, so they find the new modes.
        if event.type == "delivery_modes.updated":
            refresh_delivery_modes()
        webhook_received.send(WebhookEvent, event=event)
        if signal := BY_TYPE.get(event.type):
            signal.send(WebhookEvent, event=event)
        # After the receivers: when one of them fails, the next attempt must reach it.
        cache.set(key, True, DAY)

    return HttpResponse(status=204)
