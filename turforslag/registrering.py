"""Kobler views til `domene/` og databasen: registrering og Historikk (AR-2, FR-16, FR-17).

Alt hentes filtrert på brukeren (NFR-8). Formateringen gjøres i `domene/tekst.py`.
"""

from datetime import date

from django.core.paginator import Page, Paginator

from domene import tekst
from domene.begrunnelse import historikkbegrunnelse
from domene.niva import NivaStatus, fremgang, nivaheving, vurder_historikk
from domene.niva import Registrering as DomeneRegistrering
from domene.tur import Turniva
from domene.utvalg import NIVATAK_UTEN_HISTORIKK, er_over_nivatak
from turforslag import turdata
from turforslag.models import Bruker, Registrering, Tur

HISTORIKK_RADER_PER_SIDE = 20


def oppsummering(tur_id: str) -> tekst.Turoppsummering | None:  # FR-16
    """Turoppsummeringen for turen, eller `None` når turen ikke finnes."""
    tur = turdata.hent_tur(tur_id)
    return tekst.turoppsummering(tur) if tur else None


def lagre(bruker, tur_id: str, dato: date, brukt_tid_min: int, vanskelighet: str, fornoydhet: str):
    """Lagrer registreringen for brukeren og turen. Turen må finnes."""
    return Registrering.objects.create(
        bruker=bruker,
        tur=Tur.objects.get(id=tur_id),
        dato=dato,
        brukt_tid_min=brukt_tid_min,
        vanskelighet=vanskelighet,
        fornoydhet=int(fornoydhet),
    )


def domeneregistreringer(bruker) -> tuple[DomeneRegistrering, ...]:  # FR-19, NFR-8
    """Brukerens egne registreringer som domeneobjekter. Gjester har ingen."""
    if not getattr(bruker, "is_authenticated", False):
        return ()
    return tuple(
        DomeneRegistrering(
            id=r.id,
            dato=r.dato,
            tur_id=r.tur_id,
            turniva=Turniva(r.tur.turniva),
            vanskelighet=r.vanskelighet,
            fornoydhet=r.fornoydhet,
            turtyper=tuple(r.tur.turtyper),
        )
        for r in Registrering.objects.filter(bruker=bruker).select_related("tur")
    )


def vurder_bruker(bruker) -> tuple[tuple[DomeneRegistrering, ...], NivaStatus | None]:  # FR-19
    """Registreringene og nivåstatusen til en innlogget bruker. Gjester gir `((), None)`."""
    if not getattr(bruker, "is_authenticated", False):
        return (), None
    registreringer = domeneregistreringer(bruker)
    return registreringer, vurder_historikk(registreringer)


def avgjor_nivaheving(bruker, status: NivaStatus) -> bool:  # FR-19, AD-11
    """Om søket er første etter en heving. Lagrer `brukt_heving` som `antall_hevinger`.

    Lagringen er en betinget UPDATE på verdien som ble lest, så når to søk fra samme bruker
    kommer samtidig, får bare ett av dem hevingen.
    """
    heving = nivaheving(status, bruker.brukt_heving)
    if bruker.brukt_heving != status.antall_hevinger:
        endret = Bruker.objects.filter(pk=bruker.pk, brukt_heving=bruker.brukt_heving).update(
            brukt_heving=status.antall_hevinger
        )
        if endret == 0:  # en annen forespørsel lagret først og tok hevingen
            heving = False
        bruker.brukt_heving = status.antall_hevinger
    return heving


def fremgangstekst(bruker) -> tekst.Fremgangstekst | None:  # FR-17.1, FR-19
    """Fremgangslinjen for Historikk, regnet ut fra registreringene ved hver lasting. Lagrer
    ingenting."""
    _, status = vurder_bruker(bruker)
    if status is None:
        return None
    return tekst.fremgangstekst(fremgang(status, bruker.brukt_heving))


def _sidenummer(verdi) -> int:
    """Sidenummeret fra adressen som et heltall på minst 1. Lange verdier kuttes først."""
    try:
        return max(int(str(verdi).strip()[:6]), 1)
    except ValueError:
        return 1


def historikk(bruker, side=1) -> tuple[tuple[tekst.Historikkrad, ...], Page]:  # FR-17, NFR-8
    """Én side av brukerens egne registreringer, nyeste først, én rad per registrering.

    Et sidenummer som ikke er et tall, 0 eller negativt gir første side, og et nummer etter
    siste side gir siste side, i stedet for en feil.
    """
    registreringer = (
        Registrering.objects.filter(bruker=bruker)
        .select_related("tur__startpunkt")
        .order_by("-dato", "-id")
    )
    sidevisning = Paginator(registreringer, HISTORIKK_RADER_PER_SIDE).get_page(_sidenummer(side))
    rader = tuple(
        tekst.historikkrad(
            r.id,
            turdata.tur_fra_modell(r.tur),
            r.dato,
            r.brukt_tid_min,
            r.vanskelighet,
            r.fornoydhet,
        )
        for r in sidevisning
    )
    return rader, sidevisning


def historikkvisning(bruker, registrering_id: int) -> tekst.Forslagsvisning | None:  # FR-17
    """Turforslaget fra brukerens egen registrering. `None` når registreringen ikke er
    brukerens eller ikke finnes, eller når turen ikke finnes i turdatabasen. Rører ikke
    søketilstanden."""
    r = (
        Registrering.objects.filter(bruker=bruker, id=registrering_id)
        .select_related("tur__startpunkt")
        .first()
    )
    tur = turdata.hent_tur(r.tur_id) if r else None
    if r is None or tur is None:
        return None
    _, status = vurder_bruker(bruker)
    nivatak = status.nivatak if status else NIVATAK_UTEN_HISTORIKK
    return tekst.historikkvisning(
        tur, historikkbegrunnelse(r.dato, r.fornoydhet), er_over_nivatak(tur, nivatak)
    )
