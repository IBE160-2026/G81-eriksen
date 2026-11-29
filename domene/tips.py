"""Bekledningstips fra værvarselet (FR-9, FR-10, AD-9, AR-11, NFR-6).

Ren logikk uten database, nett og klokke: tidspunktene og «nå» kommer inn utenfra. Tipsene
gjelder kl. 10–16 Europe/Oslo på valgt dato. All kontakt med MET ligger i `tjenester/`.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from enum import StrEnum
from zoneinfo import ZoneInfo

OSLO = ZoneInfo("Europe/Oslo")

DAG_START = time(10, 0)
DAG_SLUTT = time(16, 0)  # med
NEDBOR_SLUTT = time(15, 0)  # med: periodene som starter kl. 10–15
MAKS_DAGER_FREM = 10

NEDBOR_GRENSE_MM = 0.5
KALDT_UNDER_C = 5.0
EKSTRA_LAG_TIL_C = 15.0  # med
VARMT_OVER_C = 20.0
VIND_GRENSE_MS = 8.0

TIPS_NEDBOR = "Fare for nedbør – husk regntøy"
TIPS_KALDT = "Kaldt – ta med lue, votter og et varmt mellomlag"
TIPS_EKSTRA_LAG = "Ta med et ekstra lag"
TIPS_VARMT = "Varmt – ta med drikke og solbeskyttelse"
TIPS_VIND = "Mye vind – ta med vindtett jakke"
TIPS_ALLTID = "Gode sko og litt mat og drikke"


def _lokal(tidspunkt: datetime) -> datetime:
    if tidspunkt.tzinfo is None:
        raise ValueError("Tidspunktet må ha tidssone.")
    return tidspunkt.astimezone(OSLO)


class Grunn(StrEnum):  # FR-10, AR-11
    FOR_LANGT_FREM = "for_langt_frem"
    UTILGJENGELIG = "utilgjengelig"


class Varselplan(StrEnum):  # FR-9, FR-10
    HENT = "hent"
    FOR_LANGT_FREM = "for_langt_frem"
    PASSERT = "passert"


@dataclass(frozen=True)
class Timeverdi:  # FR-9, AR-11
    """Verdier fra MET. Tidspunktet er i UTC. Nedbøren gjelder perioden som starter da."""

    tidspunkt: datetime
    temperatur_c: float
    vind_ms: float
    nedbor_mm: float | None = None

    def __post_init__(self) -> None:
        _lokal(self.tidspunkt)


@dataclass(frozen=True)
class Varsel:  # AR-11
    timeverdier: tuple[Timeverdi, ...]

    def __post_init__(self) -> None:
        object.__setattr__(self, "timeverdier", tuple(self.timeverdier))
        if not self.timeverdier:
            raise ValueError("Et varsel må ha minst én timeverdi.")


@dataclass(frozen=True)
class IngenVarsel:  # FR-10, AR-11
    grunn: Grunn


def timeverdier_for_dag(  # FR-9, AR-11
    timeverdier: Iterable[Timeverdi], dato: date
) -> tuple[Timeverdi, ...]:
    """Tidspunktene fra kl. 10.00 til og med kl. 16.00 Europe/Oslo den datoen."""
    uttak = []
    for verdi in timeverdier:
        lokal = _lokal(verdi.tidspunkt)
        if lokal.date() == dato and DAG_START <= lokal.time() <= DAG_SLUTT:
            uttak.append(verdi)
    return tuple(uttak)


def lag_bekledningstips(timeverdier: Iterable[Timeverdi]) -> tuple[str, ...]:  # FR-9
    """Tipsene i tabellens rekkefølge. Timeverdiene er dagens uttak kl. 10–16."""
    verdier = tuple(timeverdier)
    if not verdier:
        raise ValueError("Tips trenger minst én timeverdi.")
    nedbor = sum(
        verdi.nedbor_mm or 0.0
        for verdi in verdier
        if DAG_START <= _lokal(verdi.tidspunkt).time() <= NEDBOR_SLUTT
    )
    laveste = min(verdi.temperatur_c for verdi in verdier)
    hoyeste = max(verdi.temperatur_c for verdi in verdier)
    vind = max(verdi.vind_ms for verdi in verdier)

    tips = []
    if nedbor >= NEDBOR_GRENSE_MM:
        tips.append(TIPS_NEDBOR)
    if laveste < KALDT_UNDER_C:
        tips.append(TIPS_KALDT)
    elif laveste <= EKSTRA_LAG_TIL_C:
        tips.append(TIPS_EKSTRA_LAG)
    if hoyeste > VARMT_OVER_C:
        tips.append(TIPS_VARMT)
    if vind >= VIND_GRENSE_MS:
        tips.append(TIPS_VIND)
    tips.append(TIPS_ALLTID)
    return tuple(tips)


def varselplan(dato: date, na: datetime) -> Varselplan:  # FR-9, FR-10
    """Om varsel skal hentes. «Nå» sendes inn og regnes om til Europe/Oslo."""
    lokal = _lokal(na)
    i_dag = lokal.date()
    if dato < i_dag or (dato == i_dag and lokal.time() >= DAG_SLUTT):
        return Varselplan.PASSERT
    if dato - i_dag > timedelta(days=MAKS_DAGER_FREM):
        return Varselplan.FOR_LANGT_FREM
    return Varselplan.HENT
