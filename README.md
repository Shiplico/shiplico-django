# Shiplico for Django

[![CI](https://github.com/Shiplico/shiplico-django/actions/workflows/ci.yml/badge.svg)](https://github.com/Shiplico/shiplico-django/actions/workflows/ci.yml)
[![License](https://img.shields.io/github/license/Shiplico/shiplico-django)](LICENSE)

This application gives the client of the [Shiplico Python SDK](https://github.com/Shiplico/shiplico-sdk-python) to a Django project. It also receives the webhooks of Shiplico and turns them into signals.

The API cannot create a label: a person confirms each batch in Shiplico.

## Requirements

- Django 5.2 or later
- Python 3.10 or later
- A Shiplico plan that includes the API: Pro, Business or Scale

## Installation

```bash
pip install shiplico-django
```

Create a key under **API keys** in Shiplico. Keep it on your server: it opens the whole shop. Then change the settings:

```python
INSTALLED_APPS = [
    # ...
    "shiplico_django",
]

SHIPLICO_KEY = os.environ["SHIPLICO_KEY"]
```

## Calls to the API

```python
from shiplico_django import get_client

get_client().orders.send("1001", {"reference": "CMD-1001"})
```

The [SDK](https://github.com/Shiplico/shiplico-sdk-python) describes each call.

### Pickup points

When the buyer chose a service with a pickup point, your page can show the points near their address. The weight is in grams.

```python
from dataclasses import asdict

from django.http import JsonResponse


def pickup_points(request):
    points = get_client().pickup_points.list(
        delivery_mode="Pickup point",
        country="FR",
        postal_code=request.GET["postalCode"],
        weight=1600,
    )
    return JsonResponse({"points": [asdict(point) for point in points]})
```

Save the choice of the buyer, then send its `id` and its `network` in the fields `pickupPoint` and `pickupNetwork` of the order. The delivery mode is the one of your shop. A delivery rule in Shiplico must link it to a service with a pickup point.

## Webhooks

1. Add the route in `urls.py`:

    ```python
    path("shiplico/", include("shiplico_django.urls")),
    ```

2. In Shiplico, open **Webhooks** and add the address `https://<your application>/shiplico/webhook`. Copy the secret into `SHIPLICO_WEBHOOK_SECRET`. Without the secret, every message is refused. Then add the setting:

    ```python
    SHIPLICO_WEBHOOK_SECRET = os.environ["SHIPLICO_WEBHOOK_SECRET"]
    ```

3. Listen to a signal:

    ```python
    from django.dispatch import receiver
    from shiplico_django.signals import label_created

    @receiver(label_created)
    def save_tracking_number(event, **kwargs):
        ...  # event.data["order"]["id"], event.data["trackingNumber"]
    ```

The signals are `label_created`, `label_refused`, `label_cancelled`, `return_created` and `batch_completed`. `webhook_received` comes for every message, also for the test message `ping`.

Shiplico waits 5 seconds for the answer, so put long work in a queue. When a listener fails, the answer is an error and Shiplico sends the message again, for almost six hours. After a success, the cache remembers the message for one day, and a repeat is ignored. Two servers must share this memory.

When `simulated` is `true` in the data, the label is a specimen: do not send its number to the buyer.

## Settings

| Setting | Content |
| --- | --- |
| `SHIPLICO_KEY` | Required. The API key of the shop |
| `SHIPLICO_LOCALE` | The language of the problems of an order: `en` or `fr` |
| `SHIPLICO_WEBHOOK_SECRET` | The secret of the webhook address |
| `SHIPLICO_WEBHOOK_CACHE` | The name of the cache that remembers the messages. The default is `default` |

`python manage.py check` names the missing settings.

## Development

```bash
pip install -e . --group dev
pytest
mypy
ruff check .
```

### Release

The commits follow [Conventional Commits](https://www.conventionalcommits.org/). To publish a version, merge `main` into `stable`:

```bash
git switch stable
git merge main
git push
```

GitHub runs the tests, chooses the number from the commits, writes the changelog and creates the release. It also publishes the package on PyPI.

## License

The application is available under the [MIT License](LICENSE).
