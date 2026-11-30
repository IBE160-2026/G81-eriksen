"""Norsk formatering for grensesnittet (UX-DR31, AR-16, FR-4, FR-6).

Faste formater: «ca. 1 t 35 min», «3,5 km totalt», «Grønn – lett», «2,5 t» og «2,5 timer»,
«Lørdag 7. november» og søkeoppsummeringen «Lørdag 7. nov. · 2 t · Utsikt». Views og maler
formaterer ingenting selv (AR-2).
"""

from collections.abc import Iterable
from dataclasses import dataclass, field
from datetime import date, timedelta
from decimal import ROUND_HALF_UP, Decimal
from typing import Any

from domene.illustrasjon import Illustrasjon, lag_illustrasjon
from domene.niva import TURER_PER_HEVING, Fremgang, Fremgangsvariant
from domene.okt import Soketilstand
from domene.okt import alle_vist as er_alle_vist
from domene.sok import (
    DATO_DAGER_FREM,
    MAKS_VARIGHET_MIN,
    MIN_VARIGHET_MIN,
    VARIGHET_STEG_MIN,
    Sok,
)
from domene.tips import Grunn
from domene.tur import TURTYPER, Form, Tur, Turniva, total_hoydemeter_m, total_lengde_m
from domene.utvalg import Endringsforslag, Status

_NIVATEKST = {
    Turniva.GRONN: "Grønn – lett",
    Turniva.BLA: "Blå – moderat",
    Turniva.ROD: "Rød – moderat",
    Turniva.SVART: "Svart – vanskelig",
}

# Nivåord bøyd som (hankjønn, bestemt/flertall, intetkjønn): «en blå tur», «de blå turene»,
# «blått nivå» (FR-12).
_NIVAORD = {
    Turniva.GRONN: ("grønn", "grønne", "grønt"),
    Turniva.BLA: ("blå", "blå", "blått"),
    Turniva.ROD: ("rød", "røde", "rødt"),
    Turniva.SVART: ("svart", "svarte", "svart"),
}

# Turtypevalgene fra Mikrotekst. Rekkefølgen følger `TURTYPER`.
_TURTYPENAVN = {"marka": "Marka", "utsikt": "Utsikt", "topptur": "Topptur"}

_FORMNAVN = {Form.RUNDTUR: "Rundtur", Form.TUR_RETUR: "Tur-retur"}

_UKEDAGER = ("mandag", "tirsdag", "onsdag", "torsdag", "fredag", "lørdag", "søndag")
_MANEDER = (
    "januar",
    "februar",
    "mars",
    "april",
    "mai",
    "juni",
    "juli",
    "august",
    "september",
    "oktober",
    "november",
    "desember",
)
# Forkortelsene etter Språkrådet. «mai» er hele ordet og har ikke punktum.
_MANEDER_KORT = (
    "jan.",
    "feb.",
    "mar.",
    "apr.",
    "mai",
    "jun.",
    "jul.",
    "aug.",
    "sep.",
    "okt.",
    "nov.",
    "des.",
)

# Æ, Ø og Å sorteres etter Z, i den rekkefølgen: «{», «|» og «}» kommer rett etter «z».
_NORSK_SORTERING = str.maketrans({"æ": "{", "ø": "|", "å": "}"})


def formater_tid(minutter: int) -> str:  # FR-3, UX-DR31
    """«ca. 45 min», «ca. 2 t» eller «ca. 1 t 35 min»."""
    timer, rest = divmod(minutter, 60)
    if timer == 0:
        return f"ca. {rest} min"
    if rest == 0:
        return f"ca. {timer} t"
    return f"ca. {timer} t {rest} min"


def formater_lengde(lengde_m: int) -> str:  # UX-DR31, AR-16
    """«3,5 km»: én desimal med desimalkomma, avrundet halv opp, uten «,0»."""
    km = (Decimal(lengde_m) / 1000).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP)
    if km == km.to_integral_value():
        return f"{int(km)} km"
    return f"{km:f}".replace(".", ",") + " km"


def formater_lengde_totalt(lengde_m: int) -> str:  # UX-DR31, AR-16
    """«3,5 km totalt»: én desimal med desimalkomma, avrundet halv opp, uten «,0».

    `lengde_m` er lengden for hele turen, ikke den lagrede lengden for én vei ved
    tur-retur. Den som kaller, regner den ut med `domene.tur.total_lengde_m` først.
    """
    return f"{formater_lengde(lengde_m)} totalt"


def formater_niva(niva: Turniva) -> str:  # FR-2, UX-DR31
    """«Grønn – lett», «Blå – moderat», «Rød – moderat» eller «Svart – vanskelig»."""
    return _NIVATEKST[niva]


def nivaord(niva: Turniva, form: str = "hankjonn") -> str:  # FR-12, AR-16
    """Nivåordet bøyd: «hankjonn» (en blå tur), «bestemt» (de blå turene, den blå turen) eller
    «intetkjonn» (blått nivå)."""
    return _NIVAORD[niva][{"hankjonn": 0, "bestemt": 1, "intetkjonn": 2}[form]]


# Godkjent 2026-11-28, Mikrotekst («Nivåtak, tittel» ved høyere nivåtak og for innlogget).
NIVATAK_TITTEL_GRONN = "Ingen grønne turer passer søket"
NIVATAK_TEKST_NY_BRUKER = (
    "Som ny bruker får du grønne turer. Registrer og vurder turene du går, så tilpasser "
    "jeg forslagene etter hvordan turene kjentes for deg."
)


def nivatak_tittel(nivatak: Turniva, har_historikk: bool) -> str:  # FR-8, UX-DR22
    """Tittelen ved «bare over nivåtaket»: nivåtaket nevnes når det er over grønt."""
    if not har_historikk or nivatak == Turniva.GRONN:
        return NIVATAK_TITTEL_GRONN
    return f"Ingen turer opp til {nivaord(nivatak, 'intetkjonn')} nivå passer søket"


def nivatak_tekst(nivatak: Turniva, har_historikk: bool) -> str:  # FR-8, UX-DR22
    """Teksten for innlogget bruker ved «bare over nivåtaket». Gjesten har egen tekst i malen."""
    if not har_historikk:
        return NIVATAK_TEKST_NY_BRUKER
    return (
        f"Akkurat nå foreslår jeg turer opp til {nivaord(nivatak, 'intetkjonn')} nivå, "
        "og ingen av dem passer søket."
    )


def formater_hoydemeter(hoydemeter_m: int) -> str:  # FR-6, UX-DR31
    """«ca. 130»: høydemeterne for hele turen, avrundet halv opp til nærmeste 10 m."""
    tiere = (Decimal(hoydemeter_m) / 10).quantize(Decimal(1), rounding=ROUND_HALF_UP)
    return f"ca. {int(tiere) * 10}"


def _naermeste_10(verdi: float) -> int:  # FR-6
    """Avrunder halv opp til nærmeste 10. Via `str`, så flyttallet regnes slik det står."""
    tiere = (Decimal(str(verdi)) / 10).quantize(Decimal(1), rounding=ROUND_HALF_UP)
    return int(tiere) * 10


def laveste_og_hoyeste(
    hoydeprofil: Iterable[tuple[float, float]],
) -> tuple[int, int]:  # FR-6, UX-DR15
    """Laveste og høyeste punkt i høydeprofilen, avrundet til nærmeste 10 m.

    Profilen er par av (avstand, høyde). «Kartet i tekst» og Turillustrasjon (6.1) bruker
    begge denne funksjonen. Ved tur-retur dekker profilen én vei, som har de samme
    ytterpunktene som hele turen. Tom profil gir `ValueError`.
    """
    hoyder = [hoyde for _, hoyde in hoydeprofil]
    if not hoyder:
        raise ValueError("Høydeprofilen er tom, så den har ikke laveste og høyeste punkt.")
    return _naermeste_10(min(hoyder)), _naermeste_10(max(hoyder))


def formater_form(form: Form) -> str:  # FR-6
    """«Rundtur» eller «Tur-retur» (Formmerke)."""
    return _FORMNAVN[Form(form)]


def formater_turtype(turtype: str) -> str:  # FR-4
    """«Marka», «Utsikt» eller «Topptur»."""
    return _TURTYPENAVN[turtype]


def turtype_treff(turtype: str) -> str:  # FR-6
    """«Utsikt – som du ba om» (Turtype-treff)."""
    return f"{formater_turtype(turtype)} – som du ba om"


def _timer(minutter: int) -> str:  # FR-4
    """«2» eller «2,5»: hele timer eller halvtimer med desimalkomma."""
    timer, rest = divmod(minutter, 60)
    if rest == 0:
        return str(timer)
    if rest == 30:
        return f"{timer},5"
    raise ValueError(f"Varigheten må være hele eller halve timer, fikk {minutter} minutter.")


def formater_varighet(minutter: int) -> str:  # FR-4, UX-DR31
    """«1 t», «1,5 t» … «12 t»: varigheten i valglista og i søkeoppsummeringen."""
    return f"{_timer(minutter)} t"


def formater_varighet_timer(minutter: int) -> str:  # FR-12, UX-DR31
    """«1 time», «1,5 timer» eller «2 timer»: varigheten i løpende tekst."""
    return "1 time" if minutter == 60 else f"{_timer(minutter)} timer"


def varighetsvalg() -> tuple[tuple[int, str], ...]:  # FR-4
    """De 23 valgene for Varighet, 1–12 t i halvtimessteg, bygget av konstantene i `sok`."""
    return tuple(
        (minutter, formater_varighet(minutter))
        for minutter in range(MIN_VARIGHET_MIN, MAKS_VARIGHET_MIN + 1, VARIGHET_STEG_MIN)
    )


def turtypevalg() -> tuple[tuple[str, str], ...]:  # FR-4
    """Turtypene som kan velges, uten «Alle turtyper»."""
    return tuple((turtype, formater_turtype(turtype)) for turtype in TURTYPER)


def datoperiode(i_dag: date) -> tuple[date, ...]:  # FR-4
    """De 31 datoene som kan velges: fra i dag til og med i dag + 30 dager."""
    return tuple(i_dag + timedelta(days=dager) for dager in range(DATO_DAGER_FREM + 1))


def formater_dato(dato: date) -> str:  # FR-4
    """«7. november»."""
    return f"{dato.day}. {_MANEDER[dato.month - 1]}"


def formater_dato_valg(dato: date) -> str:  # FR-4. Formatet er godkjent i Mikrotekst.
    """«Lørdag 7. november»: teksten i datovalget."""
    return f"{_UKEDAGER[dato.weekday()].capitalize()} {formater_dato(dato)}"


def formater_ukedag(dato: date) -> str:  # FR-9
    """«lørdag»: ukedagen med små bokstaver."""
    return _UKEDAGER[dato.weekday()]


def formater_dato_med_ukedag(dato: date) -> str:  # FR-10
    """«lørdag 28. november»: datoen i meldingen om manglende værvarsel."""
    return f"{formater_ukedag(dato)} {formater_dato(dato)}"


# Mikrotekst › Bekledningstips (EXPERIENCE.md l.143–147, UX-DR31).
BEKLEDNING_OVERSKRIFT = "Bekledningstips for {dag}"
BEKLEDNING_GRUNNLAG = "Etter værvarselet for startpunktet kl. 10–16."  # Godkjent (mock)
BEKLEDNING_KREDITERING = "Data fra MET Norge"  # NFR-7
BEKLEDNING_KREDITERING_URL = "https://www.met.no/"
# Godkjent 2026-11-29, Mikrotekst («Uten værvarsel, for langt frem»).
BEKLEDNING_FOR_LANGT_FREM = (
    "Jeg har ikke værvarsel for {dato} ennå, så jeg kan ikke gi bekledningstips. "
    "Varselet kommer omtrent 9–10 dager før."
)
# Godkjent 2026-11-29, Mikrotekst («Uten værvarsel, MET svarer ikke»).
BEKLEDNING_UTILGJENGELIG = (
    "Jeg får ikke hentet værvarselet akkurat nå, så jeg kan ikke gi bekledningstips."
)


@dataclass(frozen=True)
class BekledningsVisning:  # FR-9, FR-10
    """Bekledningstips på Turforslag, ferdig formatert. Enten tips eller en melding."""

    overskrift: str
    tips: tuple[str, ...] = ()
    grunnlag: str = ""
    kreditering: str = ""
    kreditering_url: str = ""
    melding: str = ""


def bekledningsvisning(  # FR-9, FR-10, NFR-7
    dato: date, tips: Iterable[str] = (), grunn: Grunn | None = None
) -> BekledningsVisning:
    """Seksjonen for datoen: tips fra værvarselet, eller meldingen som forklarer hvorfor ikke."""
    overskrift = BEKLEDNING_OVERSKRIFT.format(dag=formater_ukedag(dato))
    tips = tuple(tips)
    if tips:
        return BekledningsVisning(
            overskrift,
            tips=tips,
            grunnlag=BEKLEDNING_GRUNNLAG,
            kreditering=BEKLEDNING_KREDITERING,
            kreditering_url=BEKLEDNING_KREDITERING_URL,
        )
    if grunn == Grunn.FOR_LANGT_FREM:
        melding = BEKLEDNING_FOR_LANGT_FREM.format(dato=formater_dato_med_ukedag(dato))
    else:
        melding = BEKLEDNING_UTILGJENGELIG
    return BekledningsVisning(overskrift, melding=melding)


def formater_dato_kort(dato: date) -> str:  # FR-6
    """«Lørdag 7. nov.»: datoen i søkeoppsummeringen."""
    ukedag = _UKEDAGER[dato.weekday()].capitalize()
    return f"{ukedag} {dato.day}. {_MANEDER_KORT[dato.month - 1]}"


def datovalg(i_dag: date) -> tuple[tuple[date, str], ...]:  # FR-4
    """De 31 valgene for Dato, med tekst som «Lørdag 7. november»."""
    return tuple((dato, formater_dato_valg(dato)) for dato in datoperiode(i_dag))


def siste_dato(i_dag: date) -> str:  # FR-4
    """«26. desember»: den siste datoen som kan velges, til feilmeldingen for Dato."""
    return formater_dato(datoperiode(i_dag)[-1])


def norsk_sorteringsnokkel(tekst: str) -> str:  # FR-4
    """Nøkkel som sorterer etter norsk alfabet: Æ, Ø og Å kommer etter Z."""
    return tekst.casefold().translate(_NORSK_SORTERING)


def sorter_startpunkter(
    startpunkter: Iterable[tuple[str, str]],
) -> tuple[tuple[str, str], ...]:  # FR-4
    """Sorterer par av (id, navn) på navnet etter norsk alfabet, og så på ID."""
    return tuple(sorted(startpunkter, key=lambda par: (norsk_sorteringsnokkel(par[1]), par[0])))


def sokeoppsummering(sok: Sok, startpunkt_navn: str | None = None) -> str:  # FR-6, UX-DR16
    """«Lørdag 7. nov. · 2 t · Utsikt», med startpunktet til slutt når det er valgt."""
    deler = [formater_dato_kort(sok.dato), formater_varighet(sok.varighet_min)]
    if sok.turtype is not None:
        deler.append(formater_turtype(sok.turtype))
    if startpunkt_navn:
        deler.append(startpunkt_navn)
    return " · ".join(deler)


def kartbeskrivelse(tur: Tur) -> str:  # FR-6, UX-DR15
    """«Kartet i tekst»: laget fra turdata, aldri av KI.

    «Rundtur på 3,5 km totalt fra Granvannet p-plass. Ruten stiger ca. 130 høydemeter,
    fra 180 til 310 moh.» Lengde og høydemeter gjelder hele turen (dobbelt ved tur-retur).
    """
    laveste, hoyeste = laveste_og_hoyeste(tur.hoydeprofil)
    lengde = formater_lengde_totalt(total_lengde_m(tur.form, tur.lengde_m))
    hoydemeter = formater_hoydemeter(
        total_hoydemeter_m(tur.form, tur.hoydemeter_m, tur.nedstigning_m)
    )
    return (
        f"{formater_form(tur.form)} på {lengde} fra {tur.startpunkt_navn}. "
        f"Ruten stiger {hoydemeter} høydemeter, fra {laveste} til {hoyeste} moh."
    )


def illustrasjon_bildetekst(tur: Tur) -> str:  # FR-6, UX-DR15
    """«Rundtur. Laveste punkt 180 moh, høyeste 310 moh.»: bildeteksten til Turillustrasjon.

    Tallene kommer fra `laveste_og_hoyeste`, som «Kartet i tekst» også bruker.
    """
    laveste, hoyeste = laveste_og_hoyeste(tur.hoydeprofil)
    return f"{formater_form(tur.form)}. Laveste punkt {laveste} moh, høyeste {hoyeste} moh."


def rutekreditering(kilde: str) -> tuple[str, str]:  # NFR-7
    """(tekst, url) for «Rute: © …» der illustrasjonen står uten kart. Etter turens `kilde`."""
    if kilde.lower().startswith(("osm", "openstreetmap")):
        return "OpenStreetMap contributors", "https://www.openstreetmap.org/copyright"
    return "Kartverket", "https://www.kartverket.no/api-og-data/vilkar-for-bruk"


# Turrutebasen på Geonorges kartkatalog (åpnet og lest 2026-11-30: siden viser datasettet).
TURRUTEBASEN_URL = "https://kartkatalog.geonorge.no/metadata/d1422d17-6d95-4ef1-96ab-8af31744dd63"
OSM_RUTEDATA_URL = "https://www.openstreetmap.org/copyright"


def kildelenke(kilde: str) -> tuple[str, str, str]:  # FR-6, NFR-7
    """(synlig tekst, skjult tekst, url) for lenken til rutekilden på turer uten ut.no-lenke.

    Følger turens `kilde`: Turrutebasen hos Kartverket (datasettet på Geonorge) eller OSM.
    """
    navn, _ = rutekreditering(kilde)
    if navn == "Kartverket":
        return "Se rutedataene hos Kartverket", " (åpnes hos Kartverket)", TURRUTEBASEN_URL
    return "Se rutedataene hos OpenStreetMap", " (åpnes hos OpenStreetMap)", OSM_RUTEDATA_URL


def kart_geojson(tur: Tur) -> dict[str, Any]:  # FR-6, AR-10
    """GeoJSON-`Feature` med rutelinjen (WGS84, lon lat) til `kart.js` via `json_script`.

    `properties.start` er rutens første punkt, der startmarkøren «S» står, så `kart.js`
    ikke regner ut noe selv. Ved tur-retur er linjen den lagrede veien ut.
    """
    koordinater = [[punkt[0], punkt[1]] for punkt in tur.geometry]
    return {
        "type": "Feature",
        "geometry": {"type": "LineString", "coordinates": koordinater},
        "properties": {"start": koordinater[0] if koordinater else None},
    }


@dataclass(frozen=True)
class Turvisning:  # FR-6
    """Teksten for én tur på Turforslag. Alt er ferdig formatert."""

    id: str
    navn: str
    niva: str
    nivatekst: str
    turtype_treff: str | None
    topptur_erstattet: bool
    form: str
    startpunkt_navn: str
    lengde: str
    hoydemeter: str
    tid: str
    ut_no_url: str
    begrunnelse: str
    kartbeskrivelse: str
    kart_navn: str
    kart_geojson: dict[str, Any] = field(hash=False)
    kildelenke_tekst: str = ""  # FR-6: bare når turen mangler ut.no-lenke
    kildelenke_skjult: str = ""
    kildelenke_url: str = ""
    skrevet_med_ki: bool = False  # FR-12: «✦ Skrevet med KI» eller «Begrunnelse fra mal»
    illustrasjon: Illustrasjon | None = None  # FR-6: `None` = ingen figur
    illustrasjon_tekst: str = ""  # FR-6: bildeteksten (figcaption)


@dataclass(frozen=True)
class Forslagsvisning:  # FR-6, FR-7, FR-8
    """Det Turforslag viser: søkeoppsummeringen og enten en tur eller et Tilstandspanel."""

    sokeoppsummering: str
    status: Status
    tur: Turvisning | None
    alle_vist: bool = False  # FR-7: Tilstandspanel «alle vist»
    ingress_alle_vist: str = ""
    endringsforslag: tuple[Endringsforslag, ...] = ()  # FR-8, UX-DR17
    fra_historikk: bool = False  # FR-17: turforslag fra historikken
    over_nivatak: bool = False  # FR-17: merknaden «Denne turen er over nivået …»
    nivatak_tittel: str = ""  # FR-8: h1, title og data-tittel ved «bare over nivåtaket»
    nivatak_tekst: str = ""  # FR-8: teksten for innlogget bruker
    onske_ignorert: bool = False  # FR-13: meldingen «Jeg kunne ikke ta hensyn til ønsket ditt …»

    @property
    def ingen_treff(self) -> bool:  # FR-8
        return self.status == Status.INGEN_TREFF

    @property
    def bare_over_nivatak(self) -> bool:  # FR-8
        return self.status == Status.BARE_OVER_NIVATAK


# Tallord for antall turer (1–12 med bokstaver). Fra 13 brukes siffer.
_TALLORD = ("én", "to", "tre", "fire", "fem", "seks", "sju", "åtte", "ni", "ti", "elleve", "tolv")


def antall_turer(antall: int, entall: str = "tur", flertall: str = "turer") -> str:  # FR-7
    """«én tur», «fire turer», «13 turer»: tallord for 1–12 og siffer fra 13."""
    if antall < 1:
        raise ValueError(f"Antallet turer må være minst 1, fikk {antall}.")
    tall = _TALLORD[antall - 1] if antall <= len(_TALLORD) else str(antall)
    return f"{tall} {entall if antall == 1 else flertall}"


def alle_vist_ingress(
    antall: int, turtype: str | None, varighet_min: int, status: Status
) -> str:  # FR-7, UX-DR19
    """«Det var fire turer med utsikt som passer 2 timer.» (Tilstandspanel «alle vist»).

    Turtypen formuleres naturlig: «turer med utsikt», «turer i marka», «toppturer».
    Når toppturen er erstattet, var treffene utsiktsturer, så ingressen sier «med utsikt».
    Uten valgt turtype står det ingen turtype.
    """
    if status == Status.TOPPTUR_ERSTATTET:
        turtype = "utsikt"
    if turtype == "topptur":
        turer = antall_turer(antall, "topptur", "toppturer")
    elif turtype == "marka":
        turer = f"{antall_turer(antall)} i marka"
    elif turtype is not None:
        turer = f"{antall_turer(antall)} med {formater_turtype(turtype).lower()}"
    else:
        turer = antall_turer(antall)
    return f"Det var {turer} som passer {formater_varighet_timer(varighet_min)}."


def turvisning(
    sok: Sok, status: Status, tur: Tur, begrunnelse: str, skrevet_med_ki: bool = False
) -> Turvisning:  # FR-6
    """Formaterer turen. Tid og nivå kommer fra turdatabasen og regnes aldri på nytt."""
    treff = None
    if sok.turtype is not None and sok.turtype in tur.turtyper:
        treff = turtype_treff(sok.turtype)
    return _turvisning(tur, begrunnelse, treff, status == Status.TOPPTUR_ERSTATTET, skrevet_med_ki)


def _turvisning(
    tur: Tur,
    begrunnelse: str,
    treff: str | None,
    topptur_erstattet: bool,
    skrevet_med_ki: bool = False,
) -> Turvisning:  # FR-6
    illustrasjon = lag_illustrasjon(tur)
    kilde_tekst, kilde_skjult, kilde_url = ("", "", "") if tur.ut_no_url else kildelenke(tur.kilde)
    return Turvisning(
        id=tur.id,
        navn=tur.navn,
        niva=Turniva(tur.turniva).value,
        nivatekst=formater_niva(tur.turniva),
        turtype_treff=treff,
        topptur_erstattet=topptur_erstattet,
        form=formater_form(tur.form),
        startpunkt_navn=tur.startpunkt_navn,
        lengde=formater_lengde(total_lengde_m(tur.form, tur.lengde_m)),
        hoydemeter=formater_hoydemeter(
            total_hoydemeter_m(tur.form, tur.hoydemeter_m, tur.nedstigning_m)
        ),
        tid=formater_tid(tur.estimert_tid_min),
        ut_no_url=tur.ut_no_url,
        begrunnelse=begrunnelse,
        kartbeskrivelse=kartbeskrivelse(tur),
        kart_navn=f"Kart over {tur.navn}",
        kart_geojson=kart_geojson(tur),
        kildelenke_tekst=kilde_tekst,
        kildelenke_skjult=kilde_skjult,
        kildelenke_url=kilde_url,
        skrevet_med_ki=skrevet_med_ki,
        illustrasjon=illustrasjon,
        illustrasjon_tekst=illustrasjon_bildetekst(tur) if illustrasjon else "",
    )


def forslagsvisning(
    tilstand: Soketilstand,
    tur: Tur | None,
    begrunnelse: str = "",
    startpunkt_navn: str | None = None,
    antall: int | None = None,
    endringsforslag: tuple[Endringsforslag, ...] = (),
    skrevet_med_ki: bool = False,
) -> Forslagsvisning:  # FR-6, FR-7, FR-8
    """Visningen av søketilstanden. `tur` er gjeldende tur, eller `None` ved Tilstandspanel.

    `antall` er antallet turer i rangeringen som fortsatt finnes og passer («alle vist»).
    Uten det brukes hele rangeringen. `endringsforslag` vises i Tilstandspanelet (FR-8).
    """
    vist = tur is None and er_alle_vist(tilstand)
    ingress = ""
    if vist:
        ingress = alle_vist_ingress(
            len(tilstand.rangerte_tur_ider) if antall is None else antall,
            tilstand.sok.turtype,
            tilstand.sok.varighet_min,
            tilstand.status,
        )
    return Forslagsvisning(
        sokeoppsummering=sokeoppsummering(tilstand.sok, startpunkt_navn),
        status=tilstand.status,
        tur=(
            turvisning(tilstand.sok, tilstand.status, tur, begrunnelse, skrevet_med_ki)
            if tur
            else None
        ),
        alle_vist=vist,
        ingress_alle_vist=ingress,
        endringsforslag=endringsforslag,
        nivatak_tittel=nivatak_tittel(tilstand.nivatak, tilstand.har_historikk),
        nivatak_tekst=nivatak_tekst(tilstand.nivatak, tilstand.har_historikk),
    )


FRA_HISTORIKKEN = "Fra historikken din"  # FR-17, Mikrotekst


def historikkvisning(tur: Tur, begrunnelse: str, over_nivatak: bool) -> Forslagsvisning:  # FR-17
    """Turforslaget fra historikken: «Fra historikken din» i stedet for søkeoppsummeringen,
    uten Turtype-treff. Ingen søketilstand er med."""
    return Forslagsvisning(
        sokeoppsummering=FRA_HISTORIKKEN,
        status=Status.TREFF,
        tur=_turvisning(tur, begrunnelse, None, False),
        fra_historikk=True,
        over_nivatak=over_nivatak,
    )


# Registrering og Historikk (FR-16, FR-17, UX-DR27–29). Verdiene lagres i databasen.
_VANSKELIGHET = (("lett", "Lett"), ("moderat", "Moderat"), ("vanskelig", "Vanskelig"))

MIN_BRUKT_TID_MIN = 10
MAKS_BRUKT_TID_MIN = 24 * 60
MIN_FORNOYDHET = 1
MAKS_FORNOYDHET = 5


def vanskelighetsvalg() -> tuple[tuple[str, str], ...]:  # FR-16
    """(verdi, tekst) for opplevd vanskelighet: «Lett», «Moderat» og «Vanskelig»."""
    return _VANSKELIGHET


def fornoydhetsvalg() -> tuple[tuple[str, str], ...]:  # FR-16
    """(verdi, tekst) for fornøydhet, 1–5."""
    return tuple((str(n), str(n)) for n in range(MIN_FORNOYDHET, MAKS_FORNOYDHET + 1))


def formater_vanskelighet(vanskelighet: str) -> str:  # FR-17
    """«Lett», «Moderat» eller «Vanskelig»."""
    return dict(_VANSKELIGHET)[vanskelighet]


def formater_brukt_tid(minutter: int) -> str:  # FR-17, UX-DR31
    """«45 min», «2 t» eller «1 t 50 min»: brukt tid, uten «ca.»."""
    return formater_tid(minutter).removeprefix("ca. ")


def formater_estimert_tid(minutter: int) -> str:  # FR-17, UX-DR31
    """«estimert ca. 1 t 35 min»: turens estimerte tid under brukt tid."""
    return f"estimert {formater_tid(minutter)}"


def formater_dato_historikk(dato: date) -> str:  # FR-17
    """«7. nov.»: datoen i Historikk."""
    return f"{dato.day}. {_MANEDER_KORT[dato.month - 1]}"


def formater_fornoydhet(fornoydhet: int) -> str:  # FR-17
    """«5 av 5»."""
    return f"{fornoydhet} av {MAKS_FORNOYDHET}"


@dataclass(frozen=True)
class Turoppsummering:  # FR-16, UX-DR27
    """Hvilken tur det gjelder, øverst på Registrer gjennomført tur."""

    id: str
    navn: str
    niva: str
    nivatekst: str
    form: str
    lengde: str
    estimert_tid: str
    illustrasjon: Illustrasjon | None = None  # FR-6: liten variant uten bildetekst
    kreditering: str = ""  # NFR-7: «Kartverket» eller «OpenStreetMap contributors»
    kreditering_url: str = ""


def illustrasjonsfelt(tur: Tur) -> dict[str, Any]:  # FR-6, NFR-7
    """Illustrasjon og kreditering for varianter uten kart (Søk og Turoppsummering)."""
    illustrasjon = lag_illustrasjon(tur)
    if illustrasjon is None:
        return {}
    tekst, url = rutekreditering(tur.kilde)
    return {"illustrasjon": illustrasjon, "kreditering": tekst, "kreditering_url": url}


@dataclass(frozen=True)
class Pynt:  # FR-6, UX-DR10
    """Pyntvarianten av Turillustrasjon på Søk, med krediteringen under."""

    illustrasjon: Illustrasjon
    kreditering: str
    kreditering_url: str


def pynt(tur: Tur | None) -> Pynt | None:  # FR-6, UX-DR10
    """Pynten for turen, eller `None` uten tur eller uten nok punkter."""
    felt = illustrasjonsfelt(tur) if tur else {}
    return Pynt(**felt) if felt else None


def turoppsummering(tur: Tur) -> Turoppsummering:  # FR-16, UX-DR27
    """Navn, nivå, form, lengde og estimert tid. Nivå og tid kommer fra turdatabasen."""
    return Turoppsummering(
        id=tur.id,
        navn=tur.navn,
        niva=Turniva(tur.turniva).value,
        nivatekst=formater_niva(tur.turniva),
        form=formater_form(tur.form),
        lengde=formater_lengde(total_lengde_m(tur.form, tur.lengde_m)),
        estimert_tid=formater_estimert_tid(tur.estimert_tid_min),
        **illustrasjonsfelt(tur),
    )


@dataclass(frozen=True)
class Historikkrad:  # FR-17, UX-DR28
    """Én rad i Historikk. Alt er ferdig formatert."""

    id: int
    tur_id: str
    tur_navn: str
    niva: str
    nivatekst: str
    dato: str
    tillegg: str  # skjult tillegg til handlingene: «– Turnavn, 7. nov.»
    brukt_tid: str
    estimert_tid: str
    vanskelighet: str
    fornoydhet: str


def historikkrad(
    registrering_id: int,
    tur: Tur,
    dato: date,
    brukt_tid_min: int,
    vanskelighet: str,
    fornoydhet: int,
) -> Historikkrad:  # FR-17, UX-DR28
    """Raden for en registrering av turen."""
    kort_dato = formater_dato_historikk(dato)
    return Historikkrad(
        id=registrering_id,
        tur_id=tur.id,
        tur_navn=tur.navn,
        niva=Turniva(tur.turniva).value,
        nivatekst=formater_niva(tur.turniva),
        dato=kort_dato,
        tillegg=f"– {tur.navn}, {kort_dato}",
        brukt_tid=formater_brukt_tid(brukt_tid_min),
        estimert_tid=formater_estimert_tid(tur.estimert_tid_min),
        vanskelighet=formater_vanskelighet(vanskelighet),
        fornoydhet=formater_fornoydhet(fornoydhet),
    )


# Fremgangslinjen i Historikk (FR-17.1). Godkjent 2026-11-28, Mikrotekst: målet nådd og
# underveis med teller 2 («Etter én til»). IKKE godkjent: «Etter to til» ved teller 1, som er
# [ASSUMPTION] til produkteier har godkjent den (PRD §10).
FREMGANG_MALET_NADD_FOR = "{antall} {niva} turer som føltes lette – godt gått!"
FREMGANG_MALET_NADD_PYNT = "🎉"
FREMGANG_MALET_NADD_ETTER = "Neste gang kan du få {neste} turer."
FREMGANG_UNDERVEIS = (
    "Du har gått {teller} av {mal} {niva} turer som føltes lette. "
    "Etter {igjen} til foreslår jeg {neste} turer først neste gang du søker."
)
_TELLEORD = {1: "én", 2: "to", 3: "Tre"}


@dataclass(frozen=True)
class Fremgangstekst:  # FR-17.1
    """Teksten ferdig delt: `pynt` (🎉) skal stå i `aria-hidden`. `pynt` og `etter` er tomme
    ved underveis."""

    foran: str
    pynt: str = ""
    etter: str = ""


def fremgangstekst(fremgang: Fremgang) -> Fremgangstekst | None:  # FR-17.1, AR-16
    """Linjen for fremgangen, eller `None` når ingen linje skal stå."""
    if fremgang.niva is None or fremgang.neste_niva is None:
        return None
    niva = nivaord(fremgang.niva, "bestemt")
    neste = nivaord(fremgang.neste_niva, "bestemt")
    if fremgang.variant == Fremgangsvariant.MALET_NADD:
        return Fremgangstekst(
            FREMGANG_MALET_NADD_FOR.format(antall=_TELLEORD[TURER_PER_HEVING], niva=niva),
            FREMGANG_MALET_NADD_PYNT,
            FREMGANG_MALET_NADD_ETTER.format(neste=neste),
        )
    if fremgang.variant == Fremgangsvariant.UNDERVEIS:
        return Fremgangstekst(
            FREMGANG_UNDERVEIS.format(
                teller=fremgang.teller,
                mal=TURER_PER_HEVING,
                niva=niva,
                igjen=_TELLEORD[TURER_PER_HEVING - fremgang.teller],
                neste=neste,
            )
        )
    return None
