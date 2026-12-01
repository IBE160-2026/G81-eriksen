"""Utvalget: hvilke turer som passer et søk, i hvilken rekkefølge, og med hvilken status.

`velg_turer` filtrerer på tid, nivåtak, turtype og startpunkt (FR-5) og rangerer med én
sorteringsnøkkel (FR-5 punkt 5 og 6), så senere ledd (gåtte turer, nivåheving, foretrukne
turtyper) kan legges foran uten omskriving. Er topptur valgt og ingen topptur passer,
erstattes den med utsiktsturer (FR-8). Gjester og brukere uten historikk har grønt
nivåtak (FR-18). Ingen tur over nivåtaket er noen gang med (SM-C1).
Når ingen tur passer (eller alle er vist), gir `foresla_endringer` høyst tre endringsforslag
som hver gir treff (FR-8, UX-DR17).
"""

from collections.abc import Iterable
from dataclasses import dataclass, replace
from enum import StrEnum

from domene.niva import Registrering
from domene.sok import MAKS_VARIGHET_MIN, VARIGHET_STEG_MIN, Sok
from domene.tur import NIVAREKKEFOLGE, TURTYPER, Tur, Turniva

# Nivåtaket for gjester og brukere uten historikk (FR-18).
NIVATAK_UTEN_HISTORIKK = Turniva.GRONN

TOPPTUR = "topptur"
ERSTATNING_FOR_TOPPTUR = "utsikt"  # FR-8


class Status(StrEnum):  # FR-5, FR-8
    TREFF = "treff"
    TOPPTUR_ERSTATTET = "topptur_erstattet"
    BARE_OVER_NIVATAK = "bare_over_nivatak"
    INGEN_TREFF = "ingen_treff"


@dataclass(frozen=True)
class Utvalg:  # FR-5
    """Resultatet av et søk. `rangerte_tur_ider` er tom ved `BARE_OVER_NIVATAK` og
    `INGEN_TREFF`, og har utsiktsturene ved `TOPPTUR_ERSTATTET`."""

    status: Status
    rangerte_tur_ider: tuple[str, ...]


def _nivaplass(niva: Turniva) -> int:  # FR-5
    """Plassen i `NIVAREKKEFOLGE`. `Turniva` sammenlignes aldri med `<` (alfabetisk)."""
    return NIVAREKKEFOLGE.index(niva)


def er_over_nivatak(tur: Tur, nivatak: Turniva = NIVATAK_UTEN_HISTORIKK) -> bool:  # FR-17, FR-18
    """Om turen er over nivåtaket (standard grønt, for gjester og brukere uten historikk)."""
    return _nivaplass(tur.turniva) > _nivaplass(Turniva(nivatak))


def _passer(tur: Tur, sok: Sok, nivatak: Turniva | None) -> bool:  # FR-5
    """Om turen passer søket. Med `nivatak=None` sjekkes ikke nivået."""
    if tur.estimert_tid_min > sok.varighet_min:
        return False
    if nivatak is not None and _nivaplass(tur.turniva) > _nivaplass(nivatak):
        return False
    if sok.turtype is not None and sok.turtype not in tur.turtyper:
        return False
    return sok.startpunkt_id is None or tur.startpunkt_id == sok.startpunkt_id


def innenfor_tid_og_nivatak(tur: Tur, sok: Sok, nivatak: Turniva) -> bool:  # FR-5, SM-C1
    """Om turen fortsatt passer varigheten og nivåtaket. Brukes før en lagret tur vises,
    fordi turdatabasen kan ha endret seg etter søket. Turtype og startpunkt sjekkes ikke,
    fordi en utsiktstur kan ha erstattet en topptur (FR-8)."""
    return tur.estimert_tid_min <= sok.varighet_min and _nivaplass(tur.turniva) <= _nivaplass(
        Turniva(nivatak)
    )


LAV_FORNOYDHET = 2  # Fornøydhet 1-2 rangeres sist blant gåtte turer (FR-5)


def _fornoydhet_per_tur(registreringer: Iterable[Registrering]) -> dict[str, int]:  # FR-5
    """Fornøydheten i siste registrering for hver gåtte tur (dato, deretter id)."""
    siste: dict[str, Registrering] = {}
    for r in sorted(registreringer, key=lambda r: (r.dato, r.id)):
        siste[r.tur_id] = r
    return {tur_id: r.fornoydhet for tur_id, r in siste.items()}


def _rangerte_ider(
    turer: Iterable[Tur],
    sok: Sok,
    nivatak: Turniva,
    fornoydhet: dict[str, int] | None = None,
    nivaheving: bool = False,
    foretrukne_turtyper: frozenset[str] = frozenset(),
    onsket_tur_ider: frozenset[str] = frozenset(),
) -> tuple[str, ...]:  # FR-5, FR-20
    """(1) Ikke gåtte først, så gåtte med fornøydhet 3-5, så 1-2. (2) Turer som passer
    fritekstønsket (KI-tolkingen, FR-11). (3) Ved nivåheving kommer
    turer på nivåtaket foran lavere. (4) Turer med en foretrukket turtype foran andre. Så
    lengst tid først (nærmest varigheten), så tur-ID."""
    fornoydhet = fornoydhet or {}

    def nokkel(tur: Tur) -> tuple[int, int, int, int, int, str]:
        if tur.id not in fornoydhet:
            gruppe = 0
        else:
            gruppe = 2 if fornoydhet[tur.id] <= LAV_FORNOYDHET else 1
        paa_taket = nivaheving and tur.turniva == nivatak
        foretrukket = not foretrukne_turtyper.isdisjoint(tur.turtyper)
        return (
            gruppe,
            0 if tur.id in onsket_tur_ider else 1,
            0 if paa_taket else 1,
            0 if foretrukket else 1,
            -tur.estimert_tid_min,
            str(tur.id),
        )

    passende = [tur for tur in turer if _passer(tur, sok, nivatak)]
    return tuple(tur.id for tur in sorted(passende, key=nokkel))


def velg_turer(
    sok: Sok,
    turer: Iterable[Tur],
    nivatak: Turniva,
    *,
    registreringer: Iterable[Registrering] = (),
    nivaheving: bool = False,
    foretrukne_turtyper: frozenset[str] = frozenset(),
    onsket_tur_ider: Iterable[str] = (),
) -> Utvalg:  # FR-5, FR-8, FR-18, FR-19
    """Velger og rangerer turene som passer søket innenfor nivåtaket.

    1. Passer noen tur innenfor taket: `TREFF`.
    2. Er topptur valgt: utsiktsturer som passer de samme filtrene innenfor taket gir
       `TOPPTUR_ERSTATTET`, også når en topptur over taket passer (beslutning 1 og 2).
    3. Passer turer alle de andre filtrene i søket, men bare over taket:
       `BARE_OVER_NIVATAK`, uten turer. Utsiktsturer over taket teller ikke ved topptur
       (beslutning 3).
    4. Ellers `INGEN_TREFF`.

    `registreringer` (brukerens egne) gjør at turer som ikke er gått, rangeres først, og
    `nivaheving` setter turer på nivåtaket foran lavere turer (FR-5 punkt 1 og 3), og
    `foretrukne_turtyper` setter turer med en slik turtype foran andre (FR-5 punkt 4, FR-20).
    `onsket_tur_ider` (fra KI-tolkingen av fritekstønsket) setter turene som passer ønsket,
    etter punkt 1 og før punkt 3 til 6 (FR-5 punkt 2, FR-11). Ukjente ID-er har ingen virkning.
    """
    turer = tuple(turer)
    nivatak = Turniva(nivatak)
    fornoydhet = _fornoydhet_per_tur(registreringer)

    foretrukne = frozenset(foretrukne_turtyper)
    onsket = frozenset(onsket_tur_ider)
    treff = _rangerte_ider(turer, sok, nivatak, fornoydhet, nivaheving, foretrukne, onsket)
    if treff:
        return Utvalg(Status.TREFF, treff)

    if sok.turtype == TOPPTUR:  # FR-8
        utsikt = _rangerte_ider(
            turer,
            replace(sok, turtype=ERSTATNING_FOR_TOPPTUR),
            nivatak,
            fornoydhet,
            nivaheving,
            foretrukne,
            onsket,
        )
        if utsikt:
            return Utvalg(Status.TOPPTUR_ERSTATTET, utsikt)

    if any(_passer(tur, sok, None) for tur in turer):
        return Utvalg(Status.BARE_OVER_NIVATAK, ())
    return Utvalg(Status.INGEN_TREFF, ())


# Feltene et endringsforslag kan gjelde, i fast rekkefølge (FR-8).
FELT_VARIGHET = "varighet"
FELT_STARTPUNKT = "startpunkt"
FELT_TURTYPE = "turtype"


@dataclass(frozen=True)
class Endringsforslag:  # FR-8, UX-DR17
    """Ett forslag til endring av søket. `verdi` er den nye verdien som tekst: minutter for
    varighet, startpunkt-id for startpunkt (tom betyr «alle startpunkt»), turtypen for turtype
    (tom betyr «alle turtyper»). Alle forslag kjøres direkte som POST."""

    felt: str
    verdi: str
    etikett: str


def _gir_treff(
    sok: Sok, turer: tuple[Tur, ...], nivatak: Turniva, tidligere_treff: frozenset[str]
) -> bool:  # FR-8
    """Om søket gir `TREFF`, og (ved «alle vist») minst én tur utenom `tidligere_treff`."""
    utvalg = velg_turer(sok, turer, nivatak)
    if utvalg.status != Status.TREFF:
        return False
    return any(tur_id not in tidligere_treff for tur_id in utvalg.rangerte_tur_ider)


def foresla_endringer(
    sok: Sok,
    turer: Iterable[Tur],
    nivatak: Turniva,
    tidligere_treff: Iterable[str] = (),
) -> tuple[Endringsforslag, ...]:  # FR-8, UX-DR17, UX-DR22
    """Høyst tre endringer av søket i fast rekkefølge, med de andre valgene uendret.

    1. Varighet: korteste lengre varighet i halvtimessteg som gir treff (ikke ved 12 t).
    2. Startpunkt: bare når et startpunkt er valgt og et annet (eller «alle») gir treff.
    3. Turtype: bare når en turtype er valgt: første av marka, utsikt, topptur som gir treff,
       ellers «alle turtyper».

    Et forslag tas bare med når det endrede søket gir `TREFF`, og ved «alle vist» også minst
    én tur som ikke står i `tidligere_treff`. `velg_turer` er uendret.
    """
    from domene.tekst import formater_brukt_tid, formater_turtype, formater_varighet_timer

    turer = tuple(turer)
    nivatak = Turniva(nivatak)
    tidligere = frozenset(tidligere_treff)

    def gir_treff(endret: Sok) -> bool:
        return _gir_treff(endret, turer, nivatak, tidligere)

    per_id = {tur.id: tur for tur in turer}

    def overste_tur(endret: Sok) -> Tur | None:
        """Øverst rangerte nye tur når det endrede søket gir `TREFF`, ellers `None`."""
        utvalg = velg_turer(endret, turer, nivatak)
        if utvalg.status != Status.TREFF:
            return None
        return next((per_id[i] for i in utvalg.rangerte_tur_ider if i not in tidligere), None)

    forslag: list[Endringsforslag] = []

    for minutter in range(
        sok.varighet_min + VARIGHET_STEG_MIN, MAKS_VARIGHET_MIN + 1, VARIGHET_STEG_MIN
    ):
        if gir_treff(replace(sok, varighet_min=minutter)):
            etikett = f"Prøv {formater_varighet_timer(minutter)}"
            forslag.append(Endringsforslag(FELT_VARIGHET, str(minutter), etikett))
            break

    if sok.startpunkt_id is not None:
        startpunkter = {tur.startpunkt_id for tur in turer} - {sok.startpunkt_id}
        for kandidat in (None, *sorted(startpunkter)):
            toppur = overste_tur(replace(sok, startpunkt_id=kandidat))
            if toppur is None:
                continue
            if kandidat is None and toppur.startpunkt_id == sok.startpunkt_id:
                break  # «alle» gir bare turen på det valgte startpunktet: ingen nytt forslag
            if toppur.startpunkt_navn:
                etikett = f"Prøv fra {toppur.startpunkt_navn}"
                forslag.append(Endringsforslag(FELT_STARTPUNKT, toppur.startpunkt_id, etikett))
            else:
                forslag.append(Endringsforslag(FELT_STARTPUNKT, "", "Prøv uten startpunkt"))
            break

    if sok.turtype is not None:
        for turtype in (t for t in TURTYPER if t != sok.turtype):
            toppur = overste_tur(replace(sok, turtype=turtype))
            if toppur is not None:
                navn = formater_turtype(turtype).lower()
                tid = formater_brukt_tid(toppur.estimert_tid_min)
                forslag.append(Endringsforslag(FELT_TURTYPE, turtype, f"Prøv {navn} ({tid})"))
                break
        else:
            if gir_treff(replace(sok, turtype=None)):
                forslag.append(Endringsforslag(FELT_TURTYPE, "", "Prøv alle turtyper"))

    return tuple(forslag)
