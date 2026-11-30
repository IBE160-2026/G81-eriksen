"""Turillustrasjon: punktene for rute og høydeprofil i en fast `viewBox` (FR-6, UX-DR12).

Ren og deterministisk: samme tur gir samme tegning, uten database, nettverk eller klokke.
Bare standardbiblioteket. Malene tegner formene som inline SVG, og fargene kommer fra
CSS-klasser. Formatet følger mockupen `key-turforslag.html`: rute 96×72 og profil 300×76.
"""

import math
from dataclasses import dataclass

from domene.tur import Tur

RUTE_BREDDE = 96  # FR-6
RUTE_HOYDE = 72
PROFIL_BREDDE = 300
PROFIL_HOYDE = 76
MAKS_PUNKTER = 200

_RUTE_MARG = 9.0  # linje 3 px og startprikk (r 5 + kant 2) skal ligge innenfor
_PROFIL_MARG_X = 2.0
_PROFIL_TOPP = 24.0  # som i mockupen: høyeste punkt under solen
_PROFIL_BUNN = 68.0

Punkt = tuple[float, float]


@dataclass(frozen=True)
class Illustrasjon:  # FR-6
    """Ferdige punkter i `viewBox` og stiene (`d`-verdier) for SVG-formene."""

    rute: tuple[Punkt, ...]
    start: Punkt
    profil: tuple[Punkt, ...]
    rute_sti: str
    profil_sti: str
    profil_flate: str  # profilen lukket ned til bunnen, for fyllet


def _indekser(antall: int, maks: int, ekstra: tuple[int, ...] = ()) -> list[int]:
    """Jevnt fordelte indekser, høyst `maks`. Første, siste og `ekstra` er alltid med."""
    if antall <= maks:
        return list(range(antall))
    n = maks - len(ekstra)
    jevne = {round(i * (antall - 1) / (n - 1)) for i in range(n)}
    return sorted(jevne | set(ekstra))


def _sti(punkter: tuple[Punkt, ...]) -> str:
    return "M" + " L".join(f"{x:g},{y:g}" for x, y in punkter)


def _rute(geometry: tuple[tuple[float, ...], ...]) -> tuple[Punkt, ...]:
    valgt = [geometry[i] for i in _indekser(len(geometry), MAKS_PUNKTER)]
    midt_lat = sum(p[1] for p in geometry) / len(geometry)
    k = math.cos(math.radians(midt_lat))
    xs = [p[0] * k for p in valgt]
    ys = [p[1] for p in valgt]  # nord er opp, så y snus under
    x0, x1, y0, y1 = min(xs), max(xs), min(ys), max(ys)
    bredde, hoyde = x1 - x0, y1 - y0
    flate_b, flate_h = RUTE_BREDDE - 2 * _RUTE_MARG, RUTE_HOYDE - 2 * _RUTE_MARG
    grenser = [flate / d for flate, d in ((flate_b, bredde), (flate_h, hoyde)) if d > 0]
    skala = min(grenser, default=0.0)  # ingen utstrekning: ett punkt midt i flaten
    midt_x, midt_y = (x0 + x1) / 2, (y0 + y1) / 2
    return tuple(
        (
            round(RUTE_BREDDE / 2 + (x - midt_x) * skala, 1),
            round(RUTE_HOYDE / 2 - (y - midt_y) * skala, 1),
        )
        for x, y in zip(xs, ys, strict=True)
    )


def _profil(profil: tuple[tuple[float, float], ...]) -> tuple[Punkt, ...]:
    hoyder = [h for _, h in profil]
    ekstra = (hoyder.index(min(hoyder)), hoyder.index(max(hoyder)))
    valgt = [profil[i] for i in _indekser(len(profil), MAKS_PUNKTER, tuple(sorted(set(ekstra))))]
    avstander = [a for a, _ in valgt]
    a0, a1 = min(avstander), max(avstander)
    h0, h1 = min(hoyder), max(hoyder)
    bredde = PROFIL_BREDDE - 2 * _PROFIL_MARG_X
    punkter = []
    for i, (avstand, hoyde) in enumerate(valgt):
        if a1 > a0:
            x = _PROFIL_MARG_X + (avstand - a0) / (a1 - a0) * bredde
        else:
            x = _PROFIL_MARG_X + i / (len(valgt) - 1) * bredde
        if h1 > h0:
            y = _PROFIL_BUNN - (hoyde - h0) / (h1 - h0) * (_PROFIL_BUNN - _PROFIL_TOPP)
        else:
            y = PROFIL_HOYDE / 2
        punkter.append((round(x, 1), round(y, 1)))
    return tuple(punkter)


def lag_illustrasjon(tur: Tur) -> Illustrasjon | None:  # FR-6
    """Illustrasjonen for turen, eller `None` når rute eller profil har færre enn to punkter."""
    if len(tur.geometry) < 2 or len(tur.hoydeprofil) < 2:
        return None
    rute = _rute(tur.geometry)
    profil = _profil(tur.hoydeprofil)
    sti = _sti(profil)
    return Illustrasjon(
        rute=rute,
        start=rute[0],
        profil=profil,
        rute_sti=_sti(rute),
        profil_sti=sti,
        profil_flate=f"{sti} V{PROFIL_HOYDE} H{profil[0][0]:g} Z",
    )
