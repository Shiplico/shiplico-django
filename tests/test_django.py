from __future__ import annotations

import base64
import hashlib
import hmac
import json
import time
from collections.abc import Iterator
from typing import Any

import pytest
from django.core.cache import cache
from django.core.checks import run_checks
from django.core.exceptions import ImproperlyConfigured
from django.test import Client
from shiplico import DeliveryMode, DeliveryPrice, ShiplicoError, WebhookEvent

from shiplico_django import get_client, get_delivery_modes
from shiplico_django.signals import label_created, webhook_received
from tests.settings import SHIPLICO_WEBHOOK_SECRET


class Receiver:
    def __init__(self) -> None:
        self.calls: list[str] = []
        self.fails = False

    def on_any(self, event: WebhookEvent, **_: Any) -> None:
        self.calls.append(f"any {event.type}")

    def on_label(self, event: WebhookEvent, **_: Any) -> None:
        if self.fails:
            raise RuntimeError("The receiver fails.")
        self.calls.append(f"label {event.data['trackingNumber']}")


@pytest.fixture
def receiver() -> Iterator[Receiver]:
    cache.clear()
    receiver = Receiver()
    webhook_received.connect(receiver.on_any)
    label_created.connect(receiver.on_label)
    yield receiver
    webhook_received.disconnect(receiver.on_any)
    label_created.disconnect(receiver.on_label)


def receive(id: str = "msg_1", type: str = "label.created", secret: str = SHIPLICO_WEBHOOK_SECRET) -> int:
    data = {"trackingNumber": "6A123"}
    body = json.dumps({"type": type, "timestamp": "2026-12-25T09:30:00+00:00", "data": data})
    now = int(time.time())
    key = base64.b64decode(secret.removeprefix("whsec_"))
    signature = base64.b64encode(hmac.new(key, f"{id}.{now}.{body}".encode(), hashlib.sha256).digest())
    client = Client(enforce_csrf_checks=True, raise_request_exception=False)
    response = client.post(
        "/shiplico/webhook",
        body,
        content_type="application/json",
        headers={
            "Webhook-Id": id,
            "Webhook-Timestamp": str(now),
            "Webhook-Signature": f"v1,{signature.decode()}",
        },
    )
    return response.status_code


def test_a_message_reaches_the_receivers_once(receiver: Receiver) -> None:
    assert receive() == 204
    assert receive() == 204
    assert receiver.calls == ["any label.created", "label 6A123"]

    receive("msg_2")
    assert len(receiver.calls) == 4


def test_a_message_comes_back_after_a_failure(receiver: Receiver) -> None:
    receiver.fails = True
    assert receive() == 500

    receiver.fails = False
    assert receive() == 204
    assert "label 6A123" in receiver.calls


def test_an_unknown_type_is_still_announced(receiver: Receiver) -> None:
    assert receive(type="something.new") == 204
    assert receiver.calls == ["any something.new"]


def test_a_bad_signature_is_refused(receiver: Receiver) -> None:
    assert receive(secret="whsec_c2VjcmV0") == 401
    assert receiver.calls == []


@pytest.fixture
def api(monkeypatch: pytest.MonkeyPatch) -> list[str | Exception]:
    """The answers of the API: the name of a mode, or an error."""
    cache.clear()
    answers: list[str | Exception] = []

    def answer(_: Any) -> list[DeliveryMode]:
        match answers.pop(0):
            case str(name):
                prices = (DeliveryPrice("DE", 1000, 990),)
                return [DeliveryMode("1", name, None, "ups", "UPS", "ups_standard", "EUR", None, prices)]
            case error:
                raise error

    monkeypatch.setattr(type(get_client().delivery_modes), "list", answer)
    return answers


def test_a_message_refreshes_the_delivery_modes(api: list[str | Exception]) -> None:
    api += ["Express delivery", "Tracked delivery"]
    assert get_delivery_modes()[0].price_for(country="DE", weight=800) == 990
    assert get_delivery_modes()[0].name == "Express delivery"

    assert receive(type="delivery_modes.updated") == 204
    assert get_delivery_modes()[0].name == "Tracked delivery"
    assert api == []


def test_the_old_modes_stay_when_the_api_fails(
    api: list[str | Exception], monkeypatch: pytest.MonkeyPatch
) -> None:
    api += [ShiplicoError("down"), "Express delivery", ShiplicoError("down")]
    with pytest.raises(ShiplicoError):
        get_delivery_modes()
    get_delivery_modes()

    now = time.time()
    monkeypatch.setattr("shiplico_django._delivery_modes.time.time", lambda: now + 86401)
    assert get_delivery_modes()[0].name == "Express delivery"
    assert get_delivery_modes()[0].name == "Express delivery"
    assert api == []


def test_the_client_is_shared_and_follows_the_settings(settings: Any) -> None:
    client = get_client()
    assert get_client() is client

    settings.SHIPLICO_LOCALE = "fr"
    assert get_client() is not client

    settings.SHIPLICO_KEY = ""
    with pytest.raises(ImproperlyConfigured, match="SHIPLICO_KEY"):
        get_client()


def test_the_checks_name_the_missing_settings(settings: Any) -> None:
    assert run_checks(tags=["shiplico"]) == []

    settings.SHIPLICO_KEY = ""
    settings.SHIPLICO_WEBHOOK_SECRET = ""
    assert [message.id for message in run_checks(tags=["shiplico"])] == ["shiplico.E001", "shiplico.W001"]
