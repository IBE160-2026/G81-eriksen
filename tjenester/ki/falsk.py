"""Den falske varianten for tester: testen bestemmer svaret og leser inndata (AR-15)."""

import json
from collections.abc import Sequence

from domene.ki import ARSAK_FEIL, ARSAK_TIDSAVBRUDD, KiSok, KiSvar, KiTur


class FalskKi:
    """`svar` er svaret på kall B. `tolkning` er svaret på kall A: en liste med tur-ID-er
    (gjøres om til JSON), en tekst (brukes som den er) eller et `KiSvar`. Uten `tolkning`
    svarer kall A med en tom liste («ingen tur passer»)."""

    def __init__(
        self, svar: KiSvar | str = "", tolkning: KiSvar | str | Sequence[str] | None = None
    ) -> None:
        self.svar = KiSvar(tekst=svar) if isinstance(svar, str) else svar
        if tolkning is None:
            tolkning = []
        if isinstance(tolkning, KiSvar):
            self.tolkning = tolkning
        elif isinstance(tolkning, str):
            self.tolkning = KiSvar(tekst=tolkning)
        else:
            self.tolkning = KiSvar(tekst=json.dumps(list(tolkning)))
        self.kall: list[tuple[KiSok, KiTur, str]] = []
        self.kall_topptur_erstattet: list[bool] = []
        self.tolk_kall: list[tuple[str, tuple[KiTur, ...]]] = []

    @classmethod
    def tidsavbrudd(cls) -> "FalskKi":
        return cls(KiSvar(arsak=ARSAK_TIDSAVBRUDD))

    @classmethod
    def feil(cls) -> "FalskKi":
        return cls(KiSvar(arsak=ARSAK_FEIL))

    @property
    def antall_kall(self) -> int:
        return len(self.kall)

    def begrunnelse(
        self, sok: KiSok, tur: KiTur, reserve: str, *, topptur_erstattet: bool = False
    ) -> KiSvar:
        self.kall.append((sok, tur, reserve))
        self.kall_topptur_erstattet.append(topptur_erstattet)
        return self.svar

    @property
    def antall_tolk_kall(self) -> int:
        return len(self.tolk_kall)

    def tolk(self, onske: str, treff: Sequence[KiTur]) -> KiSvar:  # FR-11
        self.tolk_kall.append((onske, tuple(treff)))
        return self.tolkning
