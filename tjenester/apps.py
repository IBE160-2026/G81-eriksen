from django.apps import AppConfig


class TjenesterConfig(AppConfig):
    """Eksterne tjenester: KI (`tjenester/ki/`) og værvarsel fra MET (`tjenester/met.py`), AR-1."""

    name = "tjenester"
