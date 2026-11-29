"""Bekledningstips på Turforslag (FR-9, FR-10, FR-17, AR-2, AR-11).

Samler `varselplan`, `hent_varsel` og `lag_bekledningstips` til én ferdig visning, slik at
viewene ikke regner eller formaterer noe selv. Været lagres ikke i søketilstanden.
"""

from datetime import date, datetime

from django.utils import timezone

from domene import tekst, tips
from tjenester.met import hent_varsel
from turforslag import turdata


def for_visning(
    visning: tekst.Forslagsvisning, dato: date, na: datetime | None = None
) -> tekst.BekledningsVisning | None:
    """Seksjonen for turen i visningen, eller `None` når den ikke skal vises.

    `None` når visningen er et Tilstandspanel (ingen tur), når turen ikke finnes, eller når
    datoen er passert (`PASSERT`): da kalles ikke MET.
    """
    if visning.tur is None:
        return None
    tur = turdata.hent_tur(visning.tur.id)
    if tur is None:
        return None
    na = na or timezone.now()
    plan = tips.varselplan(dato, na)
    if plan == tips.Varselplan.PASSERT:
        return None
    if plan == tips.Varselplan.FOR_LANGT_FREM:
        return tekst.bekledningsvisning(dato, grunn=tips.Grunn.FOR_LANGT_FREM)
    varsel = hent_varsel(tur.startpunkt_lat, tur.startpunkt_lon, tur.startpunkt_hoyde_m, dato)
    if isinstance(varsel, tips.Varsel):
        return tekst.bekledningsvisning(dato, tips.lag_bekledningstips(varsel.timeverdier))
    return tekst.bekledningsvisning(dato, grunn=varsel.grunn)
