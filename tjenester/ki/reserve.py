"""Reservevarianten: gir den ferdige reserveteksten uendret tilbake (FR-13)."""

from collections.abc import Sequence

from domene.ki import KiSok, KiSvar, KiTur


class ReserveKi:
    def begrunnelse(
        self, sok: KiSok, tur: KiTur, reserve: str, *, topptur_erstattet: bool = False
    ) -> KiSvar:
        return KiSvar(tekst=reserve)

    def tolk(self, onske: str, treff: Sequence[KiTur]) -> KiSvar:  # FR-11
        """Ikke utført: ingen tekst og ingen årsak, så viewet vet at ønsket ikke ble tolket."""
        return KiSvar()
