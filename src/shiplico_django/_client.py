from __future__ import annotations

from functools import lru_cache
from typing import Any

from django.conf import settings
from django.core.exceptions import ImproperlyConfigured
from django.core.signals import setting_changed
from shiplico import Shiplico


@lru_cache(maxsize=1)
def get_client() -> Shiplico:
    """The client of the shop. The whole process shares it."""
    key = getattr(settings, "SHIPLICO_KEY", None)
    if not key:
        raise ImproperlyConfigured("Set SHIPLICO_KEY in the settings.")

    return Shiplico(key, locale=getattr(settings, "SHIPLICO_LOCALE", None))


def _forget(*, setting: str, **_: Any) -> None:
    if setting.startswith("SHIPLICO_"):
        get_client.cache_clear()


# Django sends this signal in the tests, when they override a setting.
setting_changed.connect(_forget)
