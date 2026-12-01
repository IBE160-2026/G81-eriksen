"""Bygger `data/sokkart.json`: kartdata til kartet på Søk (FR-4, FR-6, UX-DR10).

Kjøres med `python -m skript.bygg_sokkart` og krever nett. Henter kystlinje, vann og
hovedveier for et fast utsnitt rundt Oslomarka fra OpenStreetMap (Overpass API, ODbL, ingen
nøkkel), klipper til utsnittet, forenkler med Douglas–Peucker og runder koordinatene. Alt
beregnes i minnet før noe skrives. Samme svar gir samme fil byte for byte.

Skriptet importerer bare standardbiblioteket (AR-2). Appen henter aldri kartdata mens den kjører.
"""

import json
import math
import os
import sys
import tempfile
import time
import urllib.error
import urllib.parse
import urllib.request
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Any

DATA = Path(__file__).resolve().parents[1] / "data"
UTDATA = "sokkart.json"

# Fast utsnitt (vest, sør, øst, nord). Sideforholdet er ca. 4:5 etter cos(breddegrad).
BBOX = (10.41, 59.78, 10.95, 60.115)
SENTRUM = (10.7502, 59.9115)  # Jernbanetorget
FORENKLING_VEI = 0.0004  # grader, ca. 40 m
FORENKLING_VANN = 0.00030
FORENKLING_KYST = 0.00030
MIN_VANN_KM2 = 0.06
KOORD_DESIMALER = 4
MAKS_BYTES = 150_000

OVERPASS = (
    "https://overpass-api.de/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
)
USER_AGENT = "YourNextAdventure/0.1 https://github.com/IBE160-2026/G81-eriksen"
TIDSAVBRUDD_S = 120
FORSOK = 4

Punkt = tuple[float, float]
Hent = Callable[[str], bytes]


class KartFeil(Exception):
    """Norsk feilmelding som skriptet skriver før det stopper med exit-kode 1."""


def _bbox_tekst() -> str:
    w, s, e, n = BBOX
    return f"{s},{w},{n},{e}"


SPORRINGER = {
    "kyst": f'way["natural"="coastline"]({_bbox_tekst()});out geom;',
    "vann": (
        f'(way["natural"="water"]["water"!~"pond|basin|wastewater|reservoir"]({_bbox_tekst()});'
        f'relation["natural"="water"]["type"="multipolygon"]({_bbox_tekst()}););out geom;'
    ),
    "veier": f'way["highway"~"^(motorway|trunk|primary)$"]({_bbox_tekst()});out geom;',
}


def hent(sporring: str) -> bytes:
    """Sender `sporring` til Overpass, med nye forsøk og reservetjenere. Går mot nettet."""
    data = urllib.parse.urlencode({"data": f"[out:json][timeout:90];{sporring}"}).encode()
    siste = "ingen svar"
    for forsok in range(FORSOK):
        for url in OVERPASS:
            foresporsel = urllib.request.Request(url, data=data, headers={"User-Agent": USER_AGENT})
            try:
                with urllib.request.urlopen(foresporsel, timeout=TIDSAVBRUDD_S) as svar:
                    innhold = svar.read()
                if innhold.lstrip().startswith(b"{"):
                    return innhold
                siste = f"{urllib.parse.urlsplit(url).netloc} ga et svar som ikke er JSON"
            except (urllib.error.URLError, TimeoutError, OSError) as feil:
                siste = f"{urllib.parse.urlsplit(url).netloc}: {feil}"
        if forsok < FORSOK - 1:
            time.sleep(5 * 2**forsok)
    raise KartFeil(f"Fikk ikke kartdata fra Overpass ({siste}).")


# --- Geometri ---


def _dp(punkter: Sequence[Punkt], toleranse: float) -> list[Punkt]:
    """Douglas–Peucker (iterativ, så lange linjer ikke sprenger rekursjonsgrensen)."""
    if len(punkter) < 3:
        return list(punkter)
    behold = [False] * len(punkter)
    behold[0] = behold[-1] = True
    stabel = [(0, len(punkter) - 1)]
    while stabel:
        a, b = stabel.pop()
        (ax, ay), (bx, by) = punkter[a], punkter[b]
        dx, dy = bx - ax, by - ay
        lengde = math.hypot(dx, dy)
        storst, indeks = -1.0, -1
        for i in range(a + 1, b):
            px, py = punkter[i]
            if lengde == 0:
                d = math.hypot(px - ax, py - ay)
            else:
                d = abs(dy * (px - ax) - dx * (py - ay)) / lengde
            if d > storst:
                storst, indeks = d, i
        if storst > toleranse:
            behold[indeks] = True
            stabel += [(a, indeks), (indeks, b)]
    return [p for p, ja in zip(punkter, behold, strict=True) if ja]


def _klipp_segment(p: Punkt, q: Punkt) -> tuple[Punkt, Punkt] | None:
    """Liang–Barsky: delen av segmentet innenfor `BBOX`, eller `None`."""
    w, s, e, n = BBOX
    t0, t1 = 0.0, 1.0
    dx, dy = q[0] - p[0], q[1] - p[1]
    for pp, qq in ((-dx, p[0] - w), (dx, e - p[0]), (-dy, p[1] - s), (dy, n - p[1])):
        if pp == 0:
            if qq < 0:
                return None
            continue
        r = qq / pp
        if pp < 0:
            if r > t1:
                return None
            t0 = max(t0, r)
        else:
            if r < t0:
                return None
            t1 = min(t1, r)
    return (p[0] + t0 * dx, p[1] + t0 * dy), (p[0] + t1 * dx, p[1] + t1 * dy)


def _klipp_linje(linje: Sequence[Punkt]) -> list[list[Punkt]]:
    """Linjen klippet til utsnittet, som sammenhengende biter."""
    biter: list[list[Punkt]] = []
    gjeldende: list[Punkt] = []
    for p, q in zip(linje, linje[1:], strict=False):
        seg = _klipp_segment(p, q)
        if seg is None:
            if len(gjeldende) > 1:
                biter.append(gjeldende)
            gjeldende = []
            continue
        a, b = seg
        if gjeldende and gjeldende[-1] == a:
            gjeldende.append(b)
        else:
            if len(gjeldende) > 1:
                biter.append(gjeldende)
            gjeldende = [a, b]
        if b != q:  # forlot utsnittet
            biter.append(gjeldende)
            gjeldende = []
    if len(gjeldende) > 1:
        biter.append(gjeldende)
    return biter


def _flate_km2(ring: Sequence[Punkt]) -> float:
    k = math.cos(math.radians(60.0))
    sum_ = 0.0
    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1], strict=True):
        sum_ += x1 * k * y2 - x2 * k * y1
    return abs(sum_) / 2 * (111.32 * 111.32)


def _sett_sammen(linjer: Sequence[Sequence[Punkt]]) -> list[list[Punkt]]:
    """Setter linjer sammen ende mot ende (nøyaktig lik koordinat). Deterministisk."""
    rest = [list(linje) for linje in linjer if len(linje) > 1]
    ferdige: list[list[Punkt]] = []
    while rest:
        kjede = rest.pop(0)
        endret = True
        while endret and kjede[0] != kjede[-1]:
            endret = False
            for i, kandidat in enumerate(rest):
                if kandidat[0] == kjede[-1]:
                    kjede += kandidat[1:]
                elif kandidat[-1] == kjede[-1]:
                    kjede += kandidat[::-1][1:]
                elif kandidat[-1] == kjede[0]:
                    kjede = kandidat[:-1] + kjede
                elif kandidat[0] == kjede[0]:
                    kjede = kandidat[::-1][:-1] + kjede
                else:
                    continue
                rest.pop(i)
                endret = True
                break
        ferdige.append(kjede)
    return ferdige


def _omkrets_pos(p: Punkt) -> float:
    """Posisjon langs utsnittets ramme, med klokken fra sørvest (0 til 4)."""
    w, s, e, n = BBOX
    x, y = p
    tol = 1e-9
    if abs(x - w) < tol:
        return (y - s) / (n - s)
    if abs(y - n) < tol:
        return 1 + (x - w) / (e - w)
    if abs(x - e) < tol:
        return 2 + (n - y) / (n - s)
    return 3 + (e - x) / (e - w)


def _pa_ramme(p: Punkt) -> bool:
    w, s, e, n = BBOX
    tol = 1e-9
    return ((abs(p[0] - w) < tol or abs(p[0] - e) < tol) and s - tol <= p[1] <= n + tol) or (
        (abs(p[1] - s) < tol or abs(p[1] - n) < tol) and w - tol <= p[0] <= e + tol
    )


def _hav(kystbiter: list[list[Punkt]]) -> list[list[Punkt]]:
    """Havflatene. OSM-kystlinja har land til venstre og hav til høyre, så havet ligger med
    klokken langs rammen fra der en kjede slutter til der neste kjede begynner. Lukkede kjeder
    (øyer og holmer) tegnes ikke."""
    kjeder = [k for k in _sett_sammen(kystbiter) if k[0] != k[-1]]
    for kjede in kjeder:
        if not (_pa_ramme(kjede[0]) and _pa_ramme(kjede[-1])):
            raise KartFeil("Kystlinjen fra Overpass er ikke sammenhengende innenfor utsnittet.")
    start = {i: _omkrets_pos(k[0]) for i, k in enumerate(kjeder)}
    brukt: set[int] = set()
    flater = []
    for i0 in sorted(start, key=lambda i: start[i]):
        if i0 in brukt:
            continue
        flate: list[Punkt] = []
        i = i0
        while i not in brukt:
            brukt.add(i)
            flate += kjeder[i]
            pos = _omkrets_pos(kjeder[i][-1])
            # Neste kjede med klokken fra `pos` (kan være samme kjede etter en hel runde).
            neste = min(start, key=lambda j: (start[j] - pos) % 4 or 4.0)
            avstand = (start[neste] - pos) % 4 or 4.0
            hjorne = math.floor(pos) + 1
            while hjorne < pos + avstand:
                flate.append(_HJORNER[hjorne % 4])
                hjorne += 1
            i = neste
        flater.append(flate)
    return flater


w_, s_, e_, n_ = BBOX
_HJORNER = {1: (w_, n_), 2: (e_, n_), 3: (e_, s_), 0: (w_, s_)}


# --- Bygging ---


def _linje(geom: list[dict[str, float]]) -> list[Punkt]:
    return [(p["lon"], p["lat"]) for p in geom]


def _rund(punkter: Sequence[Punkt]) -> list[list[float]]:
    ut: list[list[float]] = []
    for x, y in punkter:
        p = [round(x, KOORD_DESIMALER), round(y, KOORD_DESIMALER)]
        if not ut or ut[-1] != p:
            ut.append(p)
    return ut


def _elementer(svar: bytes) -> list[dict[str, Any]]:
    try:
        data = json.loads(svar)
        elementer = data["elements"]
        if not isinstance(elementer, list):
            raise TypeError("elements er ikke en liste")
    except (ValueError, KeyError, TypeError) as feil:
        raise KartFeil(f"Overpass ga et svar som ikke kunne leses ({feil}).") from feil
    if data.get("remark"):  # f.eks. tidsavbrudd eller minnegrense: svaret er ufullstendig
        raise KartFeil(f"Overpass ga et ufullstendig svar ({data['remark']}).")
    return elementer


def bygg(hent_fn: Callable[[str], bytes]) -> dict[str, Any]:
    kyst = []
    for el in _elementer(hent_fn(SPORRINGER["kyst"])):
        if el.get("type") == "way" and el.get("geometry"):
            kyst += _klipp_linje(_linje(el["geometry"]))
    hav = [_rund(_dp(f, FORENKLING_KYST)) for f in _hav(kyst)]

    ringer: list[list[Punkt]] = []
    for el in _elementer(hent_fn(SPORRINGER["vann"])):
        if el.get("type") == "way" and el.get("geometry"):
            linje = _linje(el["geometry"])
            if linje[0] == linje[-1]:
                ringer.append(linje)
        elif el.get("type") == "relation":
            deler = [
                _linje(m["geometry"])
                for m in el.get("members", [])
                if m.get("role") == "outer" and m.get("geometry")
            ]
            ringer += [r for r in _sett_sammen(deler) if r[0] == r[-1]]
    vann = []
    for ring in sorted(ringer):
        if len(ring) < 4 or _flate_km2(ring[:-1]) < MIN_VANN_KM2:
            continue
        if not any(w_ <= x <= e_ and s_ <= y <= n_ for x, y in ring):
            continue
        enkel = _rund(_dp(ring, FORENKLING_VANN))
        if len(enkel) >= 4:
            vann.append(enkel)
    # Samme innsjø kan komme både som vei og relasjon: fjern like ringer.
    vann = [list(r) for r in {json.dumps(r): r for r in vann}.values()]

    veilinjer = []
    for el in _elementer(hent_fn(SPORRINGER["veier"])):
        if el.get("type") == "way" and el.get("geometry"):
            veilinjer += _klipp_linje(_linje(el["geometry"]))
    veier = [_rund(_dp(v, FORENKLING_VEI)) for v in _sett_sammen(veilinjer)]
    veier = sorted(v for v in veier if len(v) > 1)

    for navn, innhold in (("kystlinje", hav), ("vann", vann), ("veier", veier)):
        if not innhold:
            raise KartFeil(f"Overpass ga ingen {navn} for utsnittet, så fila er ikke skrevet.")
    return {
        "kilde": "OpenStreetMap contributors, ODbL",
        "bbox": list(BBOX),
        "sentrum": list(SENTRUM),
        "hav": hav,
        "vann": sorted(vann),
        "veier": veier,
    }


def skriv(kart: dict[str, Any], mappe: Path = DATA) -> int:
    """Skriver fila via en midlertidig fil, så den gamle aldri blir delvis overskrevet."""
    tekst = json.dumps(kart, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + "\n"
    if len(tekst.encode()) > MAKS_BYTES:
        raise KartFeil(f"Kartfila ble {len(tekst.encode())} byte, over grensen på {MAKS_BYTES}.")
    fd, midlertidig = tempfile.mkstemp(dir=mappe, suffix=".tmp")
    try:
        with os.fdopen(fd, "w", encoding="utf-8", newline="\n") as f:
            f.write(tekst)
        os.replace(midlertidig, mappe / UTDATA)
    except OSError as feil:
        Path(midlertidig).unlink(missing_ok=True)
        raise KartFeil(f"Kunne ikke skrive {UTDATA} ({feil}).") from feil
    return len(tekst.encode())


def main() -> int:
    try:
        kart = bygg(lambda s: hent(s))
        antall = skriv(kart)
    except KartFeil as feil:
        print(f"Feil: {feil}", file=sys.stderr)
        return 1
    print(f"Skrev {DATA / UTDATA} ({antall} byte).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
