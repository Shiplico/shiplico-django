from __future__ import annotations

from typing import Any

from django.conf import settings
from django.core.checks import CheckMessage, Error, Warning, register
from django.urls import NoReverseMatch, reverse


@register("shiplico")
def check_settings(**_: Any) -> list[CheckMessage]:
    messages: list[CheckMessage] = []
    if not getattr(settings, "SHIPLICO_KEY", None):
        messages.append(Error("SHIPLICO_KEY is empty.", hint="Create a key in Shiplico.", id="shiplico.E001"))
    if not getattr(settings, "SHIPLICO_WEBHOOK_SECRET", None) and _receives_webhooks():
        messages.append(
            Warning(
                "SHIPLICO_WEBHOOK_SECRET is empty, so every message is refused.",
                hint="Shiplico gives the secret with the webhook address.",
                id="shiplico.W001",
            )
        )
    return messages


def _receives_webhooks() -> bool:
    try:
        reverse("shiplico:webhook")
    except NoReverseMatch:
        return False
    return True
