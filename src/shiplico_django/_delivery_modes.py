from __future__ import annotations

import time

from django.conf import settings
from django.core.cache import BaseCache, caches
from shiplico import DeliveryMode, ShiplicoError
from shiplico import __version__ as sdk_version

from ._client import get_client

# Another version of the SDK can have other fields.
KEY = f"shiplico:delivery-modes:{sdk_version}"
MAX_AGE = 86400
RETRY_DELAY = 300


def get_delivery_modes() -> list[DeliveryMode]:
    """The modes that the merchant offers at the checkout.

    The cache keeps a copy, so the checkout does not wait for the API. When the API does not answer,
    the checkout keeps the old modes.
    """
    copy: tuple[list[DeliveryMode], float] | None = _cache().get(KEY)
    if copy and time.time() < copy[1]:
        return copy[0]

    try:
        return refresh_delivery_modes()
    except ShiplicoError:
        if not copy:
            raise
        _save(copy[0], RETRY_DELAY)
        return copy[0]


def refresh_delivery_modes() -> list[DeliveryMode]:
    """Reads the modes now. The webhook "delivery_modes.updated" does it."""
    modes = get_client().delivery_modes.list()
    _save(modes, MAX_AGE)
    return modes


def _save(modes: list[DeliveryMode], age: int) -> None:
    _cache().set(KEY, (modes, time.time() + age), None)


def _cache() -> BaseCache:
    return caches[getattr(settings, "SHIPLICO_WEBHOOK_CACHE", "default")]
