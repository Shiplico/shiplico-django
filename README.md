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

