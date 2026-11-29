"""Værvarsel fra MET Locationforecast med buffer i databasen (FR-9, FR-10, AD-9, AR-11).

Bare denne modulen kaller MET. Kallet går ikke fra nettleseren, koordinatene rundes til 4
desimaler, User-Agent kommer fra `MET_USER_AGENT`, og svaret bufres per koordinat og høyde til
`Expires` med `If-Modified-Since` etterpå. Feil kastes aldri videre: resultatet er da
`IngenVarsel(UTILGJENGELIG)`. Ingen lås eller transaksjon holdes mens MET-kallet pågår.
"""

import logging
from datetime import UTC, date, datetime, timedelta
from decimal import ROUND_HALF_UP, Decimal
from email.utils import parsedate_to_datetime

import httpx2
from django.conf import settings
from django.utils import timezone

from domene.tips import Grunn, IngenVarsel, Timeverdi, Varsel, timeverdier_for_dag
from tjenester.models import Vaerbuffer

logger = logging.getLogger(__name__)

URL = "https://api.met.no/weatherapi/locationforecast/2.0/compact"
TIDSAVBRUDD_S = 5.0
STANDARD_LEVETID = timedelta(minutes=10)  # når svaret mangler en lesbar Expires
GODKJENTE_STATUSER = (200, 203)
FIRE_DESIMALER = Decimal("0.0001")


def _rund(verdi: float) -> Decimal:
    return Decimal(str(verdi)).quantize(FIRE_DESIMALER, rounding=ROUND_HALF_UP)


def hent_varsel(  # FR-9, FR-10
    lat: float,
    lon: float,
    hoyde_m: int,
    dato: date,
    *,
    klient: httpx2.Client | None = None,
    na: datetime | None = None,
) -> Varsel | IngenVarsel:
    """Varsel med timeverdiene kl. 10–16 for datoen, eller `IngenVarsel`. Kaster aldri."""
    egen_klient = klient is None
    klient = klient or httpx2.Client(timeout=TIDSAVBRUDD_S)
    try:
        return _hent(lat, lon, hoyde_m, dato, klient, na or timezone.now())
    except Exception as feil:  # noqa: BLE001 - MET-feil når aldri viewet (FR-10, AR-16)
        logger.warning("Værvarsel feilet uventet: %s", type(feil).__name__)
        return IngenVarsel(Grunn.UTILGJENGELIG)
    finally:
        if egen_klient:
            klient.close()


def _hent(lat, lon, hoyde_m, dato, klient, na) -> Varsel | IngenVarsel:
    user_agent = (settings.MET_USER_AGENT or "").strip()
    if not user_agent:
        logger.warning("MET_USER_AGENT mangler: ingen værkall sendes.")
        return IngenVarsel(Grunn.UTILGJENGELIG)

    sted = {"lat": _rund(lat), "lon": _rund(lon), "hoyde_m": int(round(hoyde_m))}
    rad = Vaerbuffer.objects.filter(**sted).first()

    if (
        rad
        and rad.siste_feil
        and na < rad.siste_feil + timedelta(seconds=settings.MET_VENTETID_ETTER_FEIL_S)
    ):
        return IngenVarsel(Grunn.UTILGJENGELIG)
    if rad and rad.timeverdier and rad.expires and na < rad.expires:
        return _for_dag(rad.timeverdier, dato)

    headers = {"User-Agent": user_agent, "Accept": "application/json"}
    if rad and rad.timeverdier and rad.last_modified:
        headers["If-Modified-Since"] = rad.last_modified
    params = {
        "lat": format(sted["lat"], "f"),
        "lon": format(sted["lon"], "f"),
        "altitude": str(sted["hoyde_m"]),
    }
    try:
        svar = klient.get(URL, params=params, headers=headers, timeout=TIDSAVBRUDD_S)
    except httpx2.HTTPError as feil:
        return _feil(sted, na, type(feil).__name__)

    if svar.status_code == 304 and rad and rad.timeverdier:
        rad.expires = _utlop(svar, na)
        rad.last_modified = svar.headers.get("Last-Modified", rad.last_modified)
        rad.siste_feil = None
        rad.save(update_fields=["expires", "last_modified", "siste_feil"])
        return _for_dag(rad.timeverdier, dato)
    if svar.status_code not in GODKJENTE_STATUSER:
        return _feil(sted, na, f"status {svar.status_code}")
    try:
        timeverdier = _tolk(svar.json())
    except ValueError:
        return _feil(sted, na, "svar som ikke kan tolkes")
    if svar.status_code == 203:
        logger.warning("MET svarte 203: produktet er på vei ut.")
    Vaerbuffer.objects.update_or_create(
        **sted,
        defaults={
            "timeverdier": timeverdier,
            "expires": _utlop(svar, na),
            "last_modified": svar.headers.get("Last-Modified", ""),
            "siste_feil": None,
        },
    )
    return _for_dag(timeverdier, dato)


def _utlop(svar: httpx2.Response, na: datetime) -> datetime:
    try:
        utlop = parsedate_to_datetime(svar.headers["Expires"])
        if utlop.tzinfo is None or utlop <= na:
            raise ValueError  # uten tidssone eller allerede passert: bruk standard levetid
        return utlop
    except (KeyError, TypeError, ValueError):
        return na + STANDARD_LEVETID


def _feil(sted: dict, na: datetime, arsak: str) -> IngenVarsel:
    """Husker feilen (til ventetiden) og lar en eventuell gammel tidsserie stå urørt."""
    logger.warning("MET-kall feilet: %s", arsak)
    Vaerbuffer.objects.update_or_create(**sted, defaults={"siste_feil": na})
    return IngenVarsel(Grunn.UTILGJENGELIG)


def _tolk(data) -> list[dict]:
    """Tidsserien fra et compact-svar som lagringsklare ordbøker. `ValueError` hvis ugyldig."""
    try:
        serie = []
        for punkt in data["properties"]["timeseries"]:
            tidspunkt = datetime.fromisoformat(punkt["time"].replace("Z", "+00:00"))
            if tidspunkt.tzinfo is None:
                raise ValueError("tidspunkt uten tidssone")
            tidspunkt = tidspunkt.astimezone(UTC)
            detaljer = punkt["data"]["instant"]["details"]
            nedbor = None
            for periode in ("next_1_hours", "next_6_hours"):
                blokk = punkt["data"].get(periode)
                if blokk and "precipitation_amount" in blokk.get("details", {}):
                    nedbor = float(blokk["details"]["precipitation_amount"])
                    break
            serie.append(
                {
                    "tidspunkt": tidspunkt.isoformat(),
                    "temperatur_c": float(detaljer["air_temperature"]),
                    "vind_ms": float(detaljer["wind_speed"]),
                    "nedbor_mm": nedbor,
                }
            )
    except (KeyError, TypeError, AttributeError) as feil:
        raise ValueError("ugyldig MET-svar") from feil
    if not serie:
        raise ValueError("tom tidsserie")
    return serie


def _for_dag(lagret: list[dict], dato: date) -> Varsel | IngenVarsel:
    verdier = timeverdier_for_dag(
        (
            Timeverdi(
                datetime.fromisoformat(punkt["tidspunkt"]),
                punkt["temperatur_c"],
                punkt["vind_ms"],
                punkt["nedbor_mm"],
            )
            for punkt in lagret
        ),
        dato,
    )
    if not verdier:
        return IngenVarsel(Grunn.FOR_LANGT_FREM)
    return Varsel(verdier)
