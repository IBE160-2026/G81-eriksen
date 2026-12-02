"""Turillustrasjon: høydeprofilen med tall, akse og markører i en fast `viewBox` (FR-6, UX-DR12).

Ren og deterministisk: samme tur gir samme tegning, uten database, nettverk eller klokke.
Bare standardbiblioteket. Malene tegner formene som inline SVG, og fargene kommer fra
CSS-klasser. Profilen er 470×140. Rutesilhuetten er tatt bort, for kartet viser ruten.
"""

import math
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from typing import Any

from domene.tur import Form, Tur

PROFIL_BREDDE = 470
PROFIL_HOYDE = 140
MAKS_PUNKTER = 200

_MARG_VENSTRE = 46.0  # plass til høydetallene («420 m») til venstre for flaten
_MARG_HOYRE = 10.0
_MARG_TOPP = 16.0
_MARG_BUNN = 30.0  # plass til avstandsaksen under grunnlinjen
_MIN_SPENN_M = 50.0  # en flat tur skal se flat ut, ikke som et fjell


Punkt = tuple[float, float]


@dataclass(frozen=True)
class Akseetikett:  # FR-6
    x: float
    tekst: str
    anker: str  # SVG text-anchor: start, middle eller end


@dataclass(frozen=True)
class Illustrasjon:  # FR-6
    """Ferdige punkter i `viewBox`, stiene (`d`-verdier) og tekstene for høydeprofilen."""

    profil: tuple[Punkt, ...]
    profil_sti: str
    profil_flate: str  # profilen lukket ned til bunnen, for fyllet
    start: Punkt
    slutt: Punkt
    topp: Punkt | None  # toppunktet, bare når det ikke ligger rett ved start eller slutt
    hoyeste_y: float
    laveste_y: float
    hoyeste_tekst: str  # «420 m», samme avrunding som bildeteksten
    laveste_tekst: str
    grunnlinje_y: float
    flate_x0: float
    flate_x1: float
    akse: tuple[Akseetikett, ...]


def _indekser(antall: int, maks: int, ekstra: tuple[int, ...] = ()) -> list[int]:
    """Jevnt fordelte indekser, høyst `maks`. Første, siste og `ekstra` er alltid med."""
    if antall <= maks:
        return list(range(antall))
    n = maks - len(ekstra)
    jevne = {round(i * (antall - 1) / (n - 1)) for i in range(n)}
    return sorted(jevne | set(ekstra))


def _sti(punkter: tuple[Punkt, ...]) -> str:
    return "M" + " L".join(f"{x:g},{y:g}" for x, y in punkter)


def _profil(
    profil: tuple[tuple[float, float], ...],
) -> tuple[tuple[Punkt, ...], float, float, float, float]:
    """Skalerte punkter, og høyeste og laveste y. Vertikalen er minst `_MIN_SPENN_M` høy."""
    hoyder = [h for _, h in profil]
    ekstra = (hoyder.index(min(hoyder)), hoyder.index(max(hoyder)))
    valgt = [profil[i] for i in _indekser(len(profil), MAKS_PUNKTER, tuple(sorted(set(ekstra))))]
    avstander = [a for a, _ in valgt]
    a0, a1 = min(avstander), max(avstander)
    h0, h1 = min(hoyder), max(hoyder)
    midt = (h0 + h1) / 2
    lo, hi = (
        (h0, h1) if h1 - h0 >= _MIN_SPENN_M else (midt - _MIN_SPENN_M / 2, midt + _MIN_SPENN_M / 2)
    )
    x_min, x_maks = _MARG_VENSTRE, PROFIL_BREDDE - _MARG_HOYRE
    y_topp, y_bunn = _MARG_TOPP, PROFIL_HOYDE - _MARG_BUNN

    def y(hoyde: float) -> float:
        return round(y_bunn - (hoyde - lo) / (hi - lo) * (y_bunn - y_topp), 1)

    punkter = []
    for i, (avstand, hoyde) in enumerate(valgt):
        if a1 > a0:
            x = x_min + (avstand - a0) / (a1 - a0) * (x_maks - x_min)
        else:
            x = x_min + i / (len(valgt) - 1) * (x_maks - x_min)
        punkter.append((round(x, 1), y(hoyde)))
    return tuple(punkter), y(h1), y(h0), a0, a1


def lag_illustrasjon(tur: Tur) -> Illustrasjon | None:  # FR-6
    """Høydeprofilen for turen, eller `None` når rute eller profil har færre enn to punkter."""
    if len(tur.geometry) < 2 or len(tur.hoydeprofil) < 2:
        return None
    # Lokal import: domene.tekst importerer denne modulen.
    from domene.tekst import formater_lengde, laveste_og_hoyeste

    profil, hoyeste_y, laveste_y, a0, a1 = _profil(tur.hoydeprofil)
    laveste, hoyeste = laveste_og_hoyeste(tur.hoydeprofil)
    sti = _sti(profil)
    x0, x1 = profil[0][0], profil[-1][0]
    topp = min(profil, key=lambda punkt: punkt[1])
    # Toppunktet får egen ring bare når det ligger et stykke fra start og slutt.
    ring = topp if abs(topp[0] - x0) > 12 and abs(topp[0] - x1) > 12 else None
    lengde = round(a1 - a0)
    if tur.form == Form.TUR_RETUR:  # profilen dekker én vei, så enden er snupunktet
        akse = (
            Akseetikett(x0, "Start", "start"),
            Akseetikett(x1, f"Snu {formater_lengde(lengde)}", "end"),
        )
    else:
        akse = (
            Akseetikett(x0, "Start", "start"),
            Akseetikett(round((x0 + x1) / 2, 1), formater_lengde(round(lengde / 2)), "middle"),
            Akseetikett(x1, formater_lengde(lengde), "end"),
        )
    return Illustrasjon(
        profil=profil,
        profil_sti=sti,
        profil_flate=f"{sti} V{PROFIL_HOYDE - _MARG_BUNN:g} H{x0:g} Z",
        start=profil[0],
        slutt=profil[-1],
        topp=ring,
        hoyeste_y=hoyeste_y,
        laveste_y=laveste_y,
        hoyeste_tekst=f"{hoyeste} m",
        laveste_tekst=f"{laveste} m",
        grunnlinje_y=PROFIL_HOYDE - _MARG_BUNN,
        flate_x0=_MARG_VENSTRE,
        flate_x1=PROFIL_BREDDE - _MARG_HOYRE,
        akse=akse,
    )


KART_BREDDE = 500  # FR-4, FR-6: viewBox-bredden; høyden følger utsnittets sideforhold
KART_PRIKK = 6.0  # radius, uten kant
KART_TEKSTHOYDE = 13.0  # caption 12.5 px, skalert med visningsbredden (500 mot ca. 600 px)
KART_TEGNBREDDE = 6.6  # grov gjennomsnittsbredde per tegn i caption
SENTRUM_NAVN = "Oslo sentrum"

Linje = Sequence[Sequence[float]]


@dataclass(frozen=True)
class Kartnavn:  # FR-4, FR-6
    """En prikk i `viewBox` og plasseringen av navnet (`anker`: start, end eller middle)."""

    id: str
    navn: str
    x: float
    y: float
    tekst_x: float
    tekst_y: float
    anker: str


@dataclass(frozen=True)
class Sokkart:  # FR-4, FR-6
    """Kartet på Søk: fast `viewBox`, stier (`d`-verdier) for hav, vann og veier og punktene."""

    bredde: int
    hoyde: int
    hav: tuple[str, ...]
    vann: tuple[str, ...]
    veier: tuple[str, ...]
    sentrum: Kartnavn
    prikker: tuple[Kartnavn, ...]
    rect_x: float  # øvre venstre hjørne av firkanten for Oslo sentrum (10 x 10)
    rect_y: float


Startpunktdata = tuple[str, str, float, float]  # (id, navn, breddegrad, lengdegrad)


def _boks(x: float, y: float, anker: str, navn: str) -> tuple[float, float, float, float]:
    """Tekstens omrisseboks (x0, y0, x1, y1) med `(x, y)` som grunnlinjepunkt."""
    b = len(navn) * KART_TEGNBREDDE
    x0 = {"start": x, "end": x - b, "middle": x - b / 2}[anker]
    return (x0, y - KART_TEKSTHOYDE * 0.8, x0 + b, y + KART_TEKSTHOYDE * 0.25)


def _treffer(a: tuple[float, float, float, float], b: tuple[float, float, float, float]) -> bool:
    return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]


def _plasser_navn(
    punkter: list[tuple[str, str, float, float]], bredde: float, hoyde: float
) -> list[Kartnavn]:
    """Navn til høyre, venstre, over eller under prikken: første plassering uten overlapp.

    Punktene tas i gitt rekkefølge (sentrum først, så startpunktene etter id), så resultatet er
    deterministisk. Finnes ingen ledig plass, brukes plasseringen med færrest treff.
    """
    avstand = KART_PRIKK + 5.0
    prikkebokser = [
        (x - KART_PRIKK, y - KART_PRIKK, x + KART_PRIKK, y + KART_PRIKK) for *_, x, y in punkter
    ]
    brukt: list[tuple[float, float, float, float]] = []
    ut = []
    for id_, navn, x, y in punkter:
        valg = (
            ("start", x + avstand, y + KART_TEKSTHOYDE * 0.35),
            ("end", x - avstand, y + KART_TEKSTHOYDE * 0.35),
            ("middle", x, y - avstand),
            ("middle", x, y + avstand + KART_TEKSTHOYDE * 0.7),
        )
        beste = None
        for anker, tx, ty in valg:
            boks = _boks(tx, ty, anker, navn)
            utenfor = boks[0] < 0 or boks[1] < 0 or boks[2] > bredde or boks[3] > hoyde
            treff = sum(_treffer(boks, andre) for andre in brukt + prikkebokser)
            treff += 10 if utenfor else 0
            if beste is None or treff < beste[0]:
                beste = (treff, anker, tx, ty, boks)
            if treff == 0:
                break
        assert beste is not None
        _, anker, tx, ty, boks = beste
        brukt.append(boks)
        ut.append(Kartnavn(id_, navn, round(x, 1), round(y, 1), round(tx, 1), round(ty, 1), anker))
    return ut


def lag_sokkart(kart: Any, startpunkter: Iterable[Startpunktdata]) -> Sokkart | None:  # FR-4, FR-6
    """Kartet for Søk, eller `None` når kartdataene mangler eller er ugyldige.

    Ren og deterministisk, bare standardbiblioteket. `kart` er den innleste kartfila
    (`bbox`, `sentrum`, `hav`, `vann`, `veier`, koordinater som [lengdegrad, breddegrad]).
    Utsnittet er fast, nord er opp, og målestokken er lik på begge akser (lengdegraden
    ganges med cos(breddegrad)). Startpunkter utenfor utsnittet utelates. Bare startpunktene
    er dynamiske, aldri ruter eller turer.
    """
    try:
        vest, sor, ost, nord = (float(v) for v in kart["bbox"])
        sentrum = tuple(float(v) for v in kart["sentrum"])
        if not (ost > vest and nord > sor and len(sentrum) == 2):
            return None
        k = math.cos(math.radians((sor + nord) / 2))
        skala = KART_BREDDE / ((ost - vest) * k)
        hoyde = round((nord - sor) * skala)

        def xy(lon: float, lat: float) -> Punkt:
            return (round((lon - vest) * k * skala, 1), round((nord - lat) * skala, 1))

        def sti(linje: Linje, lukk: bool) -> str | None:
            punkter = [xy(float(p[0]), float(p[1])) for p in linje]
            if len(punkter) < 2:  # aldri bare «M»
                return None
            return "M" + " L".join(f"{x:g},{y:g}" for x, y in punkter) + (" Z" if lukk else "")

        def stier(linjer: Iterable[Linje], lukk: bool) -> tuple[str, ...]:
            return tuple(d for d in (sti(linje, lukk) for linje in linjer) if d)

        hav = stier(kart["hav"], True)
        vann = stier(kart["vann"], True)
        veier = stier(kart["veier"], False)
        sx, sy = xy(sentrum[0], sentrum[1])
    except (KeyError, TypeError, ValueError, IndexError, ZeroDivisionError):
        return None
    if not (hav or vann or veier):
        return None
    gyldige: list[tuple[str, str, float, float]] = []
    for sp in startpunkter:
        try:
            id_, navn, lat, lon = sp
            id_, navn, lat, lon = str(id_), str(navn), float(lat), float(lon)
        except (TypeError, ValueError):
            continue  # ugyldig startpunkt: hopp over, Søk skal aldri gi feil
        if math.isfinite(lat) and math.isfinite(lon) and vest <= lon <= ost and sor <= lat <= nord:
            gyldige.append((id_, navn, lat, lon))
    inne = [(id_, navn, *xy(lon, lat)) for id_, navn, lat, lon in sorted(gyldige)]
    navngitt = _plasser_navn([("sentrum", SENTRUM_NAVN, sx, sy), *inne], KART_BREDDE, hoyde)
    return Sokkart(
        bredde=KART_BREDDE,
        hoyde=hoyde,
        hav=hav,
        vann=vann,
        veier=veier,
        sentrum=navngitt[0],
        prikker=tuple(navngitt[1:]),
        rect_x=round(sx - 5, 1),
        rect_y=round(sy - 5, 1),
    )
