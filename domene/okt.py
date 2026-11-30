"""Søketilstanden som lagres i økten (AD-5, FR-7).

Tilstanden har søket, statusen og den frosne rangeringen fra `velg_turer`, så en ny
innlasting gir samme tur uten å rangere på nytt. `til_dict` og `fra_dict` gir en verdi som
kan lagres som JSON, med datoen som ISO-streng. `fra_dict` tåler at felt som kommer senere
(som begrunnelsene fra 4.5), mangler, og at ukjente felt finnes. «Nytt forslag» og «Start fra
første forslag igjen» (1.11) er rene funksjoner som gir en ny tilstand uten ny rangering.
"""

from collections.abc import Callable, Iterable
from dataclasses import dataclass, replace
from datetime import date
from typing import Any

from domene.niva import Sperre
from domene.sok import Sok
from domene.tur import Turniva
from domene.utvalg import NIVATAK_UTEN_HISTORIKK, Status, Utvalg


@dataclass(frozen=True)
class LagretBegrunnelse:  # FR-12, AD-10 punkt 3
    """Den ferdige begrunnelsen for én tur i ett søk, og om KI skrev den."""

    tur_id: str
    tekst: str
    ki: bool


@dataclass(frozen=True)
class Soketilstand:  # AD-5, FR-7
    """Ett søk i økten. `gjeldende_tur_id` er `None` når ingen tur vises."""

    sok: Sok
    status: Status
    rangerte_tur_ider: tuple[str, ...]
    viste_tur_ider: tuple[str, ...] = ()
    gjeldende_tur_id: str | None = None
    nivaheving: bool = False
    nivatak: Turniva = NIVATAK_UTEN_HISTORIKK  # frosset ved søket (FR-19)
    # Grunnlaget for begrunnelsen og meldingene, frosset ved søket (FR-12, FR-8)
    grunnniva: Turniva = NIVATAK_UTEN_HISTORIKK
    sperre: Sperre | None = None
    har_historikk: bool = False
    foretrukne_turtyper: tuple[str, ...] = ()  # sortert, frosset ved søket (FR-20)
    begrunnelser: tuple[LagretBegrunnelse, ...] = ()  # lagres første gang turen vises (FR-12)
    # Fritekstønsket (FR-11), tolkingen (kall A) og om ønsket ble ignorert, frosset ved søket.
    # `tolkning` er `None` når kall A ikke er gjort, og en tom tuple når ingen tur passer ønsket.
    onske: str = ""
    tolkning: tuple[str, ...] | None = None
    onske_ignorert: bool = False

    def til_dict(self) -> dict[str, Any]:  # AD-5
        return {
            "sok": {
                "varighet_min": self.sok.varighet_min,
                "dato": self.sok.dato.isoformat(),
                "turtype": self.sok.turtype,
                "startpunkt_id": self.sok.startpunkt_id,
            },
            "status": self.status.value,
            "rangerte_tur_ider": list(self.rangerte_tur_ider),
            "viste_tur_ider": list(self.viste_tur_ider),
            "gjeldende_tur_id": self.gjeldende_tur_id,
            "nivaheving": self.nivaheving,
            "nivatak": self.nivatak.value,
            "grunnniva": self.grunnniva.value,
            "sperre": (
                {"niva": self.sperre.niva.value, "turniva": self.sperre.turniva.value}
                if self.sperre
                else None
            ),
            "har_historikk": self.har_historikk,
            "foretrukne_turtyper": list(self.foretrukne_turtyper),
            "begrunnelser": [
                {"tur_id": b.tur_id, "tekst": b.tekst, "ki": b.ki} for b in self.begrunnelser
            ],
            "onske": self.onske,
            "tolkning": None if self.tolkning is None else list(self.tolkning),
            "onske_ignorert": self.onske_ignorert,
        }

    @classmethod
    def fra_dict(cls, data: dict[str, Any]) -> "Soketilstand":  # AD-5
        """Gjør en lagret verdi om til tilstanden. Ugyldige verdier gir `ValueError`."""
        try:
            sok_data = data["sok"]
            sok = Sok(
                varighet_min=sok_data["varighet_min"],
                dato=date.fromisoformat(sok_data["dato"]),
                turtype=sok_data.get("turtype"),
                startpunkt_id=sok_data.get("startpunkt_id"),
            )
            gjeldende = data.get("gjeldende_tur_id")
            if gjeldende is not None and not isinstance(gjeldende, str):
                raise ValueError(f"Ugyldig gjeldende tur-ID {gjeldende!r}.")
            return cls(
                sok=sok,
                status=Status(data["status"]),
                rangerte_tur_ider=_ider(data["rangerte_tur_ider"]),
                viste_tur_ider=_ider(data.get("viste_tur_ider", [])),
                gjeldende_tur_id=gjeldende,
                nivaheving=bool(data.get("nivaheving", False)),
                nivatak=Turniva(data.get("nivatak", NIVATAK_UTEN_HISTORIKK.value)),
                grunnniva=Turniva(data.get("grunnniva", NIVATAK_UTEN_HISTORIKK.value)),
                sperre=_sperre(data.get("sperre")),
                har_historikk=bool(data.get("har_historikk", False)),
                foretrukne_turtyper=tuple(sorted(_ider(data.get("foretrukne_turtyper", [])))),
                begrunnelser=_begrunnelser(data.get("begrunnelser", [])),
                onske=onske if isinstance(onske := data.get("onske"), str) else "",
                tolkning=_tolkning(data.get("tolkning")),
                onske_ignorert=data.get("onske_ignorert") is True,
            )
        except (KeyError, TypeError, AttributeError) as feil:
            raise ValueError(f"Søketilstanden kan ikke leses: {feil!r}.") from feil


def _sperre(verdi: Any) -> Sperre | None:  # FR-19
    if verdi is None:
        return None
    return Sperre(niva=Turniva(verdi["niva"]), turniva=Turniva(verdi["turniva"]))


def _tolkning(verdi: Any) -> tuple[str, ...] | None:  # NFR-2, AD-5
    """Leser tolkingen defensivt: mangler den eller er den ugyldig, er kall A «ikke gjort»."""
    if not isinstance(verdi, list | tuple) or not all(isinstance(i, str) for i in verdi):
        return None
    return tuple(verdi)


def _begrunnelser(verdi: Any) -> tuple[LagretBegrunnelse, ...]:  # NFR-2, AD-5
    """Leser de lagrede begrunnelsene defensivt: ugyldige oppføringer hoppes over."""
    if not isinstance(verdi, list | tuple):
        return ()
    resultat: list[LagretBegrunnelse] = []
    sett: set[str] = set()
    for rad in verdi:
        if not isinstance(rad, dict):
            continue
        tur_id, tekst, ki = rad.get("tur_id"), rad.get("tekst"), rad.get("ki")
        if not (isinstance(tur_id, str) and isinstance(tekst, str) and isinstance(ki, bool)):
            continue
        if not tekst.strip() or tur_id in sett:
            continue
        sett.add(tur_id)
        resultat.append(LagretBegrunnelse(tur_id, tekst, ki))
    return tuple(resultat)


def _ider(verdi: Any) -> tuple[str, ...]:  # AD-5
    if not isinstance(verdi, list | tuple) or not all(isinstance(i, str) for i in verdi):
        raise ValueError(f"Forventet en liste med tur-ID-er, fikk {verdi!r}.")
    return tuple(verdi)


def ny_soketilstand(
    sok: Sok,
    utvalg: Utvalg,
    nivaheving: bool = False,
    nivatak: Turniva = NIVATAK_UTEN_HISTORIKK,
    *,
    grunnniva: Turniva = NIVATAK_UTEN_HISTORIKK,
    sperre: Sperre | None = None,
    har_historikk: bool = False,
    foretrukne_turtyper: Iterable[str] = (),
    onske: str = "",
    tolkning: Iterable[str] | None = None,
    onske_ignorert: bool = False,
) -> Soketilstand:  # AD-5, FR-7
    """Tilstanden rett etter et søk: første tur i rangeringen vises, om det finnes en."""
    forste = utvalg.rangerte_tur_ider[0] if utvalg.rangerte_tur_ider else None
    return Soketilstand(
        sok=sok,
        status=utvalg.status,
        rangerte_tur_ider=utvalg.rangerte_tur_ider,
        viste_tur_ider=(forste,) if forste else (),
        gjeldende_tur_id=forste,
        nivaheving=nivaheving,
        nivatak=nivatak,
        grunnniva=grunnniva,
        sperre=sperre,
        har_historikk=har_historikk,
        foretrukne_turtyper=tuple(sorted(foretrukne_turtyper)),
        onske=onske,
        tolkning=None if tolkning is None else tuple(tolkning),
        onske_ignorert=onske_ignorert,
    )


def alle_vist(tilstand: Soketilstand) -> bool:  # FR-7
    """«Alle vist»: søket hadde treff, ingen tur vises, og alle turene i rangeringen er vist.

    Det er ikke det samme som en ukjent søke-ID eller en tilstand uten treff.
    """
    return (
        tilstand.gjeldende_tur_id is None
        and tilstand.status in (Status.TREFF, Status.TOPPTUR_ERSTATTET)
        and bool(tilstand.rangerte_tur_ider)
        and set(tilstand.rangerte_tur_ider) <= set(tilstand.viste_tur_ider)
    )


def neste_forslag(
    tilstand: Soketilstand, fra_tur_id: str | None, gyldig: Callable[[str], bool]
) -> Soketilstand:  # FR-7, NFR-2
    """«Nytt forslag»: neste tur i den frosne rangeringen som ikke er vist.

    Går bare videre når `fra_tur_id` er gjeldende tur, så et dobbeltklikk eller en gammel
    POST gir samme tilstand tilbake. En tur der `gyldig` gir `False` (slettet, eller ikke
    lenger innenfor tid og nivåtak), hoppes over og markeres som vist. Er det ingen igjen,
    blir `gjeldende_tur_id` `None` («alle vist»).
    """
    if tilstand.gjeldende_tur_id is None or fra_tur_id != tilstand.gjeldende_tur_id:
        return tilstand
    viste = list(tilstand.viste_tur_ider)
    if tilstand.gjeldende_tur_id not in viste:
        viste.append(tilstand.gjeldende_tur_id)
    for tur_id in tilstand.rangerte_tur_ider:
        if tur_id in viste:
            continue
        viste.append(tur_id)
        if gyldig(tur_id):
            return replace(tilstand, viste_tur_ider=tuple(viste), gjeldende_tur_id=tur_id)
    return replace(tilstand, viste_tur_ider=tuple(viste), gjeldende_tur_id=None)


def start_pa_nytt(tilstand: Soketilstand) -> Soketilstand:  # FR-7
    """«Start fra første forslag igjen»: første tur vises, og listen over viste starter på nytt.

    Gjelder bare ved «alle vist». Ellers (for eksempel et dobbeltklikk) gis samme tilstand.
    """
    if not alle_vist(tilstand):
        return tilstand
    forste = tilstand.rangerte_tur_ider[0]
    return replace(tilstand, viste_tur_ider=(forste,), gjeldende_tur_id=forste)


def lagret_begrunnelse(tilstand: Soketilstand, tur_id: str) -> LagretBegrunnelse | None:  # FR-12
    """Den lagrede begrunnelsen for turen, eller `None`."""
    for b in tilstand.begrunnelser:
        if b.tur_id == tur_id:
            return b
    return None


def med_begrunnelse(
    tilstand: Soketilstand, tur_id: str, tekst: str, ki: bool
) -> Soketilstand:  # FR-12
    """Erstatter begrunnelsen for turen, eller legger den til."""
    ny = LagretBegrunnelse(tur_id, tekst, ki)
    andre = tuple(b for b in tilstand.begrunnelser if b.tur_id != tur_id)
    return replace(tilstand, begrunnelser=(*andre, ny))
