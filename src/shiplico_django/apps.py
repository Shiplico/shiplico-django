from django.apps import AppConfig


class ShiplicoConfig(AppConfig):
    name = "shiplico_django"
    label = "shiplico"
    verbose_name = "Shiplico"

    def ready(self) -> None:
        from . import checks  # noqa: F401
