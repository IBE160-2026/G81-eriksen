"""Nivåtak, grunnnivå og sperre utledet fra vurderingene til brukeren (FR-18, FR-19, AD-11, AR-13).

Statusen lagres aldri. Den regnes alltid ut fra hele historikken, så en registrering med
tidligere dato kan endre nivåtaket. Nivåer sammenlignes med posisjonen i `NIVAREKKEFOLGE`.
"""

from collections.abc import Iterable
from dataclasses import dataclass
from datetime import date
from enum import StrEnum

from domene.tur import NIVAREKKEFOLGE, Turniva

VANSKELIGHETER = ("lett", "moderat", "vanskelig")
MIN_FORNOYDHET = 1
MAKS_FORNOYDHET = 5
TURER_PER_HEVING = 3
FORNOYD_FRA = 4  # Fornøydhet 4-5 gir preferanse for turtypene (FR-20)


@dataclass(frozen=True)
class Registrering:  # FR-16
    id: int
    dato: date
    tur_id: str
    turniva: Turniva
    vanskelighet: str
    fornoydhet: int
    turtyper: tuple[str, ...] = ()  # FR-20: turtypene til turen


@dataclass(frozen=True)
class Sperre:  # FR-19
    niva: Turniva  # sperrenivået
    turniva: Turniva  # turnivået som ga sperren


@dataclass(frozen=True)
class NivaStatus:  # FR-18, FR-19
    nivatak: Turniva
    grunnniva: Turniva
    sperre: Sperre | None
    antall_hevinger: int
    teller: int
    # FR-20: turtypene til turer med minst én registrering med fornøydhet 4-5
    foretrukne_turtyper: frozenset[str] = frozenset()


def _pos(niva: Turniva) -> int:
    return NIVAREKKEFOLGE.index(niva)


def _valider(registrering: Registrering) -> None:
    if registrering.turniva not in NIVAREKKEFOLGE:
        raise ValueError(f"Ukjent turnivå: {registrering.turniva!r}.")
    if registrering.vanskelighet not in VANSKELIGHETER:
        raise ValueError(f"Ukjent vanskelighet: {registrering.vanskelighet!r}.")
    f = registrering.fornoydhet
    if isinstance(f, bool) or not isinstance(f, int) or not MIN_FORNOYDHET <= f <= MAKS_FORNOYDHET:
        raise ValueError(
            f"Fornøydhet må være et helt tall fra {MIN_FORNOYDHET} til {MAKS_FORNOYDHET}: {f!r}."
        )


def vurder_historikk(registreringer: Iterable[Registrering]) -> NivaStatus:
    """Regner ut nivåstatus fra registreringene, sortert på (dato, id) (FR-19)."""
    alle = list(registreringer)
    for registrering in alle:
        _valider(registrering)

    grunnniva = NIVAREKKEFOLGE[0]
    sperre: Sperre | None = None
    hevinger = 0
    teller = 0
    foretrukne: set[str] = set()

    for r in sorted(alle, key=lambda r: (r.dato, r.id)):
        if r.fornoydhet >= FORNOYD_FRA:
            foretrukne.update(r.turtyper)  # En senere lav fornøydhet fjerner den ikke
        if r.vanskelighet == "vanskelig":
            teller = 0
            kandidat = NIVAREKKEFOLGE[max(_pos(r.turniva) - 1, 0)]
            nivatak = sperre.niva if sperre else grunnniva
            if _pos(kandidat) < _pos(nivatak):
                sperre = Sperre(kandidat, r.turniva)
        elif sperre is not None:
            sperre = None
        elif (
            r.vanskelighet == "lett" and r.turniva == grunnniva and grunnniva != NIVAREKKEFOLGE[-1]
        ):
            teller += 1
            if teller == TURER_PER_HEVING:
                grunnniva = NIVAREKKEFOLGE[_pos(grunnniva) + 1]
                hevinger += 1
                teller = 0

    return NivaStatus(
        nivatak=sperre.niva if sperre else grunnniva,
        grunnniva=grunnniva,
        sperre=sperre,
        antall_hevinger=hevinger,
        teller=teller,
        foretrukne_turtyper=frozenset(foretrukne),
    )


def nivaheving(status: NivaStatus, brukt_heving: int) -> bool:  # FR-19, AD-11
    """Om dette søket er det første etter en ny heving: flere hevinger enn de som er brukt,
    og ingen aktiv sperre. Med sperre regnes hevingen som brukt, uten å gi `True`."""
    return status.sperre is None and status.antall_hevinger > brukt_heving


class Fremgangsvariant(StrEnum):  # FR-17.1
    INGEN = "ingen"
    UNDERVEIS = "underveis"
    MALET_NADD = "malet_nadd"


@dataclass(frozen=True)
class Fremgang:  # FR-17.1
    """Utfallet for fremgangslinjen i Historikk. `teller` er antall lette turer (bare for
    underveis), `niva` er nivået turene ble gått på og `neste_niva` nivået som foreslås først."""

    variant: Fremgangsvariant
    teller: int = 0
    niva: Turniva | None = None
    neste_niva: Turniva | None = None


INGEN_FREMGANG = Fremgang(Fremgangsvariant.INGEN)


def fremgang(status: NivaStatus, brukt_heving: int) -> Fremgang:  # FR-17.1, FR-19, AD-11
    """Fremgangen mot neste nivå fra status og brukerens `brukt_heving`. Ingen linje med
    aktiv sperre, ved grunnnivå svart uten ubrukt heving, uten teller og uten ubrukt heving,
    og når flere hevinger er brukt enn registrert."""
    if status.sperre is not None or status.antall_hevinger < brukt_heving:
        return INGEN_FREMGANG
    if nivaheving(status, brukt_heving):
        under = NIVAREKKEFOLGE[max(_pos(status.grunnniva) - 1, 0)]
        return Fremgang(Fremgangsvariant.MALET_NADD, 0, under, status.grunnniva)
    if 0 < status.teller < TURER_PER_HEVING and status.grunnniva != NIVAREKKEFOLGE[-1]:
        neste = NIVAREKKEFOLGE[_pos(status.grunnniva) + 1]
        return Fremgang(Fremgangsvariant.UNDERVEIS, status.teller, status.grunnniva, neste)
    return INGEN_FREMGANG
