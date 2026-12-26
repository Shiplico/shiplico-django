"""Django application for the Shiplico API and its webhooks."""

from ._client import get_client
from ._version import __version__

__all__ = ["__version__", "get_client"]
