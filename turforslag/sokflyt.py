"""Kobler views til `domene/` og databasen: søk, turforslag og startpunktvalg (AR-2, FR-5).

Views kaller bare funksjonene her og regner, filtrerer og formaterer ingenting selv. Her
hentes turene fra databasen, og så gjør `domene/` utvalget, begrunnelsen og formateringen.
"""

import json
import logging
from collections.abc import Callable
from dataclasses import replace
from datetime import date
from pathlib import Path
from typing import Any

from django.conf import settings

from domene import illustrasjon, tekst
from domene.begrunnelse import personaliseringssetning, preferansesetning, reservebegrunnelse
from domene.ki import KALLTYPE_BEGRUNNELSE, KALLTYPE_TOLKING, KiSok, KiTur
from domene.ki_validering import valider_begrunnelse, valider_tolking
from domene.okt import (
    Soketilstand,
    alle_vist,
    lagret_begrunnelse,
    med_begrunnelse,
    neste_forslag,
    ny_soketilstand,
    start_pa_nytt,
)
from domene.sok import Sok
from domene.tur import Tur, Turniva
from domene.utvalg import (
    FELT_STARTPUNKT,
    FELT_TURTYPE,
    FELT_VARIGHET,
    NIVATAK_UTEN_HISTORIKK,
    Endringsforslag,
    Status,
    foresla_endringer,
    innenfor_tid_og_nivatak,
    velg_turer,
)
from tjenester.ki import hent_ki, logg_forkastet
from tjenester.ki.prompt_tolking import rens_onske_for_prompt
from turforslag import turdata
from turforslag.registrering import avgjor_nivaheving, vurder_bruker

logger = logging.getLogger(__name__)


KARTFIL = Path(__file__).resolve().parents[1] / "data" / "sokkart.json"


_kart_cache: list[Any] = []


def _kartdata() -> Any:  # FR-4, FR-6
    """Den forhåndsbygde kartfila, eller `None` når den mangler eller ikke er gyldig JSON.

    Bare en vellykket innlesing lagres i prosessen, så en forbigående lesefeil ikke fjerner
    kartet resten av levetiden. Feilen logges som advarsel og kastes ikke.
    """
    if _kart_cache:
        return _kart_cache[0]
    try:
        kart = json.loads(KARTFIL.read_text(encoding="utf-8"))
    except (OSError, ValueError) as feil:
        logger.warning("Kartfila %s kunne ikke leses: %s", KARTFIL.name, feil)
        return None
    _kart_cache.append(kart)
    return kart


def _tom_kartcache() -> None:
    _kart_cache.clear()


def sokkart() -> illustrasjon.Sokkart | None:  # FR-4, FR-6
    """Kartet på Søk med startpunktene som prikker, eller `None` uten gyldig kartfil."""
    kart = _kartdata()
    if kart is None:
        return None
    return illustrasjon.lag_sokkart(kart, turdata.startpunkter_med_posisjon())


def startpunktvalg() -> tuple[tuple[str, str], ...]:  # FR-4
    """Startpunktene som har turer, som (id, navn) sortert på navn etter norsk alfabet."""
    return tekst.sorter_startpunkter(turdata.startpunkter_med_turer())


def _ki_tur(tur: Tur) -> KiTur:  # NFR-5
    return KiTur(tur.id, tur.navn, tur.turtyper, tur.form.value)


def _tolk_onske(onske: str, treff: list[Tur], okt) -> tuple[str, ...] | None:  # FR-11, FR-13
    """Kall A: tur-ID-ene som passer ønsket (kan være tom), eller `None` når ønsket skal
    ignoreres (uten nøkkel, over grensen, tidsavbrudd, feil eller forkastet svar). Kaster aldri."""
    try:
        svar = hent_ki(okt=okt).tolk(onske, tuple(_ki_tur(t) for t in treff))
        if svar.ok and not svar.tekst:  # reserve: uten nøkkel eller stoppet av grensen
            return None
        if not svar.ok:
            _logg(KALLTYPE_TOLKING, svar.arsak, None)
            return None
        resultat = valider_tolking(svar.tekst, [t.id for t in treff])
        if resultat.ok:
            return resultat.tur_ider
        # Bare årsaken: svaret kan gjengi ønsket, og ønsket skal aldri i loggen (NFR-5).
        _logg(KALLTYPE_TOLKING, str(resultat.forkastelse), None)
    except Exception as feil:  # noqa: BLE001 - KI-feil når aldri viewet
        logger.warning("Tolkingen av ønsket falt bort: %s", type(feil).__name__)
    return None


def utfor_sok(
    sok: Sok, bruker=None, onske: str = "", okt=None
) -> Soketilstand:  # FR-5, FR-8, FR-11, FR-18, FR-19
    """Velger og rangerer turene og fryser rangeringen og nivåtaket. Gjester og brukere uten
    historikk har grønt tak. For en innlogget bruker styrer historikken taket og rangeringen,
    og `brukt_heving` lagres (AD-11).

    Med `FRITEKST_AKTIV`, et `onske` og minst ett treff sendes kall A én gang (via `okt`, så
    kallet teller mot grensen). Tolkingen fryses i tilstanden og gir punkt 2 i rangeringen.
    Svikter kall A, ignoreres ønsket for hele søket (`onske_ignorert`)."""
    registreringer, status = vurder_bruker(bruker)
    nivatak = status.nivatak if status else NIVATAK_UTEN_HISTORIKK
    heving = avgjor_nivaheving(bruker, status) if status else False
    foretrukne = status.foretrukne_turtyper if status else frozenset()
    turer = turdata.alle_turer()

    def rangering(onsket=()):
        return velg_turer(
            sok,
            turer,
            nivatak,
            registreringer=registreringer,
            nivaheving=heving,
            foretrukne_turtyper=foretrukne,
            onsket_tur_ider=onsket,
        )

    utvalg = rangering()
    onske = onske if settings.FRITEKST_AKTIV else ""
    tolkning, ignorert = None, False
    if onske and rens_onske_for_prompt(onske) and utvalg.rangerte_tur_ider:
        ider = set(utvalg.rangerte_tur_ider)
        tolkning = _tolk_onske(onske, [t for t in turer if t.id in ider], okt)
        ignorert = tolkning is None
        if tolkning:
            utvalg = rangering(tolkning)
    return ny_soketilstand(
        sok,
        utvalg,
        heving,
        nivatak,
        grunnniva=status.grunnniva if status else NIVATAK_UTEN_HISTORIKK,
        sperre=status.sperre if status else None,
        har_historikk=bool(registreringer),
        foretrukne_turtyper=foretrukne,
        onske=onske,
        tolkning=tolkning,
        onske_ignorert=ignorert,
    )


def _endringsforslag(tilstand: Soketilstand) -> tuple[Endringsforslag, ...]:  # FR-8, UX-DR17
    """Endringsforslagene for «ingen treff» og «alle vist». Ved «alle vist» er treffene i
    søket `tidligere_treff`, så bare endringer som gir en ny tur tas med."""
    vist = alle_vist(tilstand)
    if tilstand.status != Status.INGEN_TREFF and not vist:
        return ()
    return foresla_endringer(
        tilstand.sok,
        turdata.alle_turer(),
        tilstand.nivatak,
        tilstand.rangerte_tur_ider if vist else (),
    )


def endre_sok(
    tilstand: Soketilstand, felt: str, verdi: str, bruker=None, okt=None, i_dag: date | None = None
) -> Soketilstand | None:  # FR-8, FR-11, FR-4
    """Kjører søket på nytt med én endring. Feltet og verdien må være et av forslagene som
    gjelder tilstanden akkurat nå, ellers gis `None`. Ønsket beholdes og gir et nytt kall A
    (FR-11). Er datoen i søket passert (en fane som sto åpen over midnatt), brukes `i_dag`."""
    for forslag in _endringsforslag(tilstand):
        if (forslag.felt, forslag.verdi) != (felt, verdi):
            continue
        if felt == FELT_VARIGHET:
            sok = replace(tilstand.sok, varighet_min=int(verdi))
        elif felt == FELT_STARTPUNKT:
            sok = replace(tilstand.sok, startpunkt_id=verdi or None)
        elif felt == FELT_TURTYPE:
            sok = replace(tilstand.sok, turtype=verdi or None)
        else:  # pragma: no cover - ukjent felt gir aldri et forslag
            continue
        if i_dag is not None and sok.dato < i_dag:
            sok = replace(sok, dato=i_dag)
        return utfor_sok(sok, bruker, tilstand.onske, okt)
    return None


def _passer(tur: Tur, sok: Sok, nivatak: Turniva) -> bool:  # SM-C1
    # Etter en ny `lastinn` kan turen ha fått høyere nivå eller lengre tid.
    return innenfor_tid_og_nivatak(tur, sok, nivatak)


def _gyldig(sok: Sok, nivatak: Turniva) -> Callable[[str], bool]:  # FR-7, SM-C1
    """Om turen finnes og fortsatt passer søket. Turer som ikke gjør det, hoppes over."""

    def gyldig(tur_id: str) -> bool:
        tur = turdata.hent_tur(tur_id)
        return tur is not None and _passer(tur, sok, nivatak)

    return gyldig


def nytt_forslag(tilstand: Soketilstand, fra_tur_id: str | None) -> Soketilstand:  # FR-7
    """«Nytt forslag»: neste gyldige tur i den frosne rangeringen, uten ny rangering.

    Går bare videre når `fra_tur_id` er gjeldende tur (dobbeltklikk og gamle POST-er).
    """
    return neste_forslag(tilstand, fra_tur_id, _gyldig(tilstand.sok, tilstand.nivatak))


def forfra(tilstand: Soketilstand) -> Soketilstand:  # FR-7
    """«Start fra første forslag igjen»: første gyldige tur, med listen over viste på nytt.

    Gjelder bare ved «alle vist». Ellers gis samme tilstand.
    """
    ny = start_pa_nytt(tilstand)
    gyldig = _gyldig(tilstand.sok, tilstand.nivatak)
    if ny != tilstand and ny.gjeldende_tur_id is not None and not gyldig(ny.gjeldende_tur_id):
        ny = neste_forslag(ny, ny.gjeldende_tur_id, gyldig)
    return ny


def forslagsvisning(tilstand: Soketilstand) -> tekst.Forslagsvisning | None:  # FR-6, FR-7, FR-13
    """Visningen med meldingen om ignorert ønske på hver tur i søket (FR-13), bare med
    `FRITEKST_AKTIV`. Resten er `_visning`."""
    visning = _visning(tilstand)
    if (
        visning is not None
        and visning.tur is not None
        and tilstand.onske_ignorert
        and settings.FRITEKST_AKTIV
    ):
        visning = replace(visning, onske_ignorert=True)
    return visning


def _visning(tilstand: Soketilstand) -> tekst.Forslagsvisning | None:  # FR-6, FR-7
    """Visningen av gjeldende tur uten ny rangering, eller Tilstandspanelet.

    Ved «alle vist» gis Tilstandspanelet med antallet turer som fortsatt passer (er det
    ingen, gis `None`). Ellers gis `None` når
    tilstanden ikke peker på en tur som finnes, eller når turen ikke lenger passer varigheten
    eller nivåtaket (SM-C1). Da behandles søke-ID-en som ukjent.
    """
    startpunkt_navn = None
    if tilstand.sok.startpunkt_id is not None:
        startpunkt_navn = dict(turdata.startpunkter_med_turer()).get(tilstand.sok.startpunkt_id)
    if tilstand.status in (Status.INGEN_TREFF, Status.BARE_OVER_NIVATAK):  # FR-8
        return tekst.forslagsvisning(
            tilstand,
            None,
            startpunkt_navn=startpunkt_navn,
            endringsforslag=_endringsforslag(tilstand),
        )
    if tilstand.gjeldende_tur_id is None:
        if not alle_vist(tilstand):
            return None
        # FR-7: ingressen teller bare turene som fortsatt finnes og passer (SM-C1). Er ingen
        # igjen, behandles søke-ID-en som ukjent.
        gyldig = _gyldig(tilstand.sok, tilstand.nivatak)
        antall = sum(1 for tur_id in tilstand.rangerte_tur_ider if gyldig(tur_id))
        if antall == 0:
            return None
        return tekst.forslagsvisning(
            tilstand,
            None,
            startpunkt_navn=startpunkt_navn,
            antall=antall,
            endringsforslag=_endringsforslag(tilstand),
        )
    tur = turdata.hent_tur(tilstand.gjeldende_tur_id)
    if tur is None or not _passer(tur, tilstand.sok, tilstand.nivatak):
        return None
    lagret = lagret_begrunnelse(tilstand, tur.id)
    if lagret is not None:  # FR-12: lagret tekst og merke, aldri nytt kall
        return tekst.forslagsvisning(
            tilstand, tur, lagret.tekst, startpunkt_navn, skrevet_med_ki=lagret.ki
        )
    reserve, tillegg = _reserve_og_tillegg(tilstand, tur)
    return tekst.forslagsvisning(tilstand, tur, " ".join([reserve, *tillegg]), startpunkt_navn)


def _reserve_og_tillegg(tilstand: Soketilstand, tur: Tur) -> tuple[str, list[str]]:  # FR-12
    """Reserveteksten og tilleggssetningene (personalisering, preferanse)."""
    reserve = reservebegrunnelse(tilstand.sok, tur)
    tillegg = []
    setning = personaliseringssetning(
        tur.turniva, tilstand.nivatak, tilstand.nivaheving, tilstand.sperre
    )
    if setning:
        tillegg.append(setning)
    if tilstand.foretrukne_turtyper:
        treff = [t for t in map(turdata.hent_tur, tilstand.rangerte_tur_ider) if t is not None]
        preferanse = preferansesetning(tur, tilstand.foretrukne_turtyper, treff)
        if preferanse:
            tillegg.append(preferanse)
    return reserve, tillegg


def sikre_begrunnelse(tilstand: Soketilstand, okt) -> Soketilstand:  # FR-12, FR-13, AD-10
    """Lager og lagrer begrunnelsen for gjeldende tur første gang den vises i søket.

    Gjør ingenting uten tur, for en tur som ikke passer, eller for en som alt har en lagret
    begrunnelse. Ellers kalles KI én gang, svaret valideres, og resultatet (KI-tekst eller
    reservemal) lagres. Feil gir reservemalen og når aldri viewet.
    """
    if tilstand.status not in (Status.TREFF, Status.TOPPTUR_ERSTATTET):
        return tilstand
    if tilstand.gjeldende_tur_id is None:
        return tilstand
    tur = turdata.hent_tur(tilstand.gjeldende_tur_id)
    if tur is None or not _passer(tur, tilstand.sok, tilstand.nivatak):
        return tilstand
    if lagret_begrunnelse(tilstand, tur.id) is not None:
        return tilstand
    reserve, tillegg = _reserve_og_tillegg(tilstand, tur)
    if tilstand.onske_ignorert and settings.FRITEKST_AKTIV:  # FR-13: ingen kall B, reservemal
        return med_begrunnelse(tilstand, tur.id, " ".join([reserve, *tillegg]), False)
    try:
        ferdig, ki = _kall_ki(tilstand, tur, okt, reserve, tillegg)
    except Exception as feil:  # noqa: BLE001 - KI-feil når aldri viewet
        logger.warning("Begrunnelsen falt tilbake til reserve: %s", type(feil).__name__)
        ferdig, ki = " ".join([reserve, *tillegg]), False
    return med_begrunnelse(tilstand, tur.id, ferdig, ki)


def flett_begrunnelse(fersk: Soketilstand, ny: Soketilstand) -> Soketilstand:  # FR-12
    """Skriver bare begrunnelsen for turen `ny` viser, inn i den ferske tilstanden.

    Tilstanden kan ha endret seg mens KI-kallet pågikk. Da skal viste turer og gjeldende tur
    ikke rulles tilbake. En begrunnelse som alt finnes i den ferske tilstanden beholdes.
    """
    if ny.gjeldende_tur_id is None:
        return fersk
    b = lagret_begrunnelse(ny, ny.gjeldende_tur_id)
    if b is None or lagret_begrunnelse(fersk, b.tur_id) is not None:
        return fersk
    return med_begrunnelse(fersk, b.tur_id, b.tekst, b.ki)


def _kall_ki(
    tilstand: Soketilstand, tur: Tur, okt, reserve: str, tillegg: list[str]
) -> tuple[str, bool]:  # FR-12, FR-13
    sok = tilstand.sok
    ferdig_reserve = " ".join([reserve, *tillegg])
    # FR-11: ønsket og «ønsket» følger med bare når kall A ble godkjent (også med tom liste)
    bruk_onske = settings.FRITEKST_AKTIV and bool(tilstand.onske) and tilstand.tolkning is not None
    onske = tilstand.onske if bruk_onske else ""
    onsket = bruk_onske and tur.id in (tilstand.tolkning or ())
    svar = hent_ki(okt=okt).begrunnelse(
        KiSok(sok.varighet_min, sok.dato, sok.turtype, sok.startpunkt_id, onske),
        replace(_ki_tur(tur), onsket=onsket),
        reserve,
        topptur_erstattet=tilstand.status == Status.TOPPTUR_ERSTATTET,
    )
    if svar.ok and svar.tekst == reserve:  # uten nøkkel, nådd grense: ingen validering
        return ferdig_reserve, False
    if not svar.ok:
        _logg(KALLTYPE_BEGRUNNELSE, svar.arsak, None)
        return ferdig_reserve, False
    resultat = valider_begrunnelse(svar.tekst, sok, tur, tilstand.status, tillegg)
    if resultat.ok:
        return resultat.tekst, True
    # NFR-5: svaret kan sitere ønsket, så med et ønske i meldingen logges bare årsaken.
    _logg(KALLTYPE_BEGRUNNELSE, str(resultat.forkastelse), None if bruk_onske else svar.tekst)
    return ferdig_reserve, False


def _logg(kalltype: str, arsak: str, svar: str | None) -> None:  # FR-13
    try:
        logg_forkastet(kalltype, arsak, svar)
    except Exception:  # noqa: BLE001 - loggfeil når aldri viewet
        pass
