from django.db import models


class KiForbruk(models.Model):
    """Antall KI-kall per kalenderdøgn (Europe/Oslo), for døgngrensen (NFR-8)."""

    dato = models.DateField("dato", unique=True)
    antall = models.PositiveIntegerField("antall", default=0, db_default=0)

    class Meta:
        verbose_name = "KI-forbruk"
        verbose_name_plural = "KI-forbruk"

    def __str__(self) -> str:
        return f"{self.dato}: {self.antall}"


class Vaerbuffer(models.Model):
    """MET-svar per avrundet koordinat og høyde, med Expires og Last-Modified (AD-9, FR-10).

    En rad uten tidsserie (`timeverdier` er tom) betyr bare at et kall feilet: den brukes
    til ventetiden, aldri til tips.
    """

    lat = models.DecimalField("breddegrad", max_digits=8, decimal_places=4)
    lon = models.DecimalField("lengdegrad", max_digits=8, decimal_places=4)
    hoyde_m = models.IntegerField("høyde (m)")
    timeverdier = models.JSONField("timeverdier", default=list, blank=True)
    expires = models.DateTimeField("utløper", null=True, blank=True)
    last_modified = models.CharField("sist endret (fra MET)", max_length=64, blank=True, default="")
    siste_feil = models.DateTimeField("siste feil", null=True, blank=True)

    class Meta:
        verbose_name = "værbuffer"
        verbose_name_plural = "værbuffer"
        constraints = [
            models.UniqueConstraint(fields=["lat", "lon", "hoyde_m"], name="unik_vaerbuffer_sted")
        ]

    def __str__(self) -> str:
        return f"{self.lat}, {self.lon}, {self.hoyde_m} m"
