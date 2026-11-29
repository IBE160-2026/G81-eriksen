"""Værvarsel fra MET med buffer (FR-9, FR-10, AD-9, AR-11). Ingen nettkall: falsk transport."""

import json
import re
from datetime import date, datetime, timedelta
from decimal import Decimal
from pathlib import Path
from zoneinfo import ZoneInfo

import httpx2
from django.test import TestCase, override_settings

from domene.tips import Grunn, IngenVarsel, Varsel
from tjenester.met import hent_varsel
from tjenester.models import Vaerbuffer

ROT = Path(__file__).resolve().parents[2]
FIXTURES = ROT / "tests" / "fixtures" / "met"
UTC = ZoneInfo("UTC")
NA = datetime(2026, 12, 1, 8, 0, tzinfo=UTC)
DATO = date(2026, 12, 1)
UA = "YourNextAdventure/0.1 https://github.com/IBE160-2026/G81-eriksen"
EXPIRES = "Tue, 01 Dec 2026 08:30:00 GMT"
LAST_MODIFIED = "Tue, 01 Dec 2026 06:00:00 GMT"
STED = (59.912345, 10.912399, 200)


def les(navn: str) -> bytes:
    return (FIXTURES / navn).read_bytes()


def ok(navn="200_timeverdier.json", status=200, expires=EXPIRES, last_modified=LAST_MODIFIED):
    headers = {
        "Expires": expires,
        "Last-Modified": last_modified,
        "Content-Type": "application/json",
    }
    return httpx2.Response(status, content=les(navn), headers=headers)


class FalskMet:
    """Transport som teller kallene og svarer med de lagrede svarene i rekkefølge."""

    def __init__(self, *svar, under_kall=None):
        self.svar = list(svar)
        self.foresporsler: list[httpx2.Request] = []
        self.under_kall = under_kall

    @property
    def antall(self) -> int:
        return len(self.foresporsler)

    def __call__(self, foresporsel: httpx2.Request) -> httpx2.Response:
        self.foresporsler.append(foresporsel)
        if self.under_kall:
            self.under_kall()
        svar = self.svar.pop(0) if len(self.svar) > 1 else self.svar[0]
        if isinstance(svar, Exception):
            raise svar
        return svar

    def klient(self) -> httpx2.Client:
        return httpx2.Client(transport=httpx2.MockTransport(self))


def varsel(met: FalskMet, na=NA, dato=DATO, sted=STED):
    return hent_varsel(*sted, dato, klient=met.klient(), na=na)


@override_settings(MET_USER_AGENT=UA, MET_VENTETID_ETTER_FEIL_S=60)
class MetTestBase(TestCase):
    pass


class KallTest(MetTestBase):
    def test_koordinatene_rundes_til_fire_desimaler(self):  # FR-9
        met = FalskMet(ok())
        varsel(met)
        url = str(met.foresporsler[0].url)
        self.assertIn("lat=59.9123", url)
        self.assertIn("lon=10.9124", url)
        self.assertNotIn("59.91234", url)
        self.assertNotIn("10.91239", url)

    def test_hoyden_sendes_som_altitude_i_hele_meter(self):  # FR-9
        met = FalskMet(ok())
        hent_varsel(59.9, 10.9, 200, DATO, klient=met.klient(), na=NA)
        self.assertEqual(met.foresporsler[0].url.params["altitude"], "200")

    def test_kallet_gar_til_locationforecast_compact(self):  # FR-9
        met = FalskMet(ok())
        varsel(met)
        self.assertEqual(met.foresporsler[0].url.path, "/weatherapi/locationforecast/2.0/compact")

    def test_user_agent_er_verdien_fra_settings_uten_epost(self):  # FR-9
        met = FalskMet(ok())
        varsel(met)
        agent = met.foresporsler[0].headers["User-Agent"]
        self.assertEqual(agent, UA)
        self.assertNotIn("@", agent)

    def test_kallet_har_5_sekunders_tidsavbrudd_ogsa_med_innsendt_klient(self):  # FR-10
        met = FalskMet(ok())
        varsel(met)
        self.assertEqual(met.foresporsler[0].extensions["timeout"]["read"], 5.0)
        self.assertEqual(met.foresporsler[0].extensions["timeout"]["connect"], 5.0)

    def test_adressen_har_aldri_fem_desimaler_eller_flere(self):  # FR-9
        for lat, lon in [(59.912345, 10.912399), (59.99999, 10.00001), (60.0, 11.123456789)]:
            with self.subTest(lat=lat, lon=lon):
                met = FalskMet(ok())
                hent_varsel(lat, lon, 100, DATO, klient=met.klient(), na=NA)
                url = str(met.foresporsler[0].url)
                for verdi in re.findall(r"(?:lat|lon)=(-?[0-9.]+)", url):
                    self.assertLessEqual(len(verdi.partition(".")[2]), 4, url)

    def test_uten_user_agent_sendes_ingen_kall(self):  # FR-10
        for verdi in ("", "   "):
            with self.subTest(verdi=verdi), override_settings(MET_USER_AGENT=verdi):
                met = FalskMet(ok())
                with self.assertLogs("tjenester.met", "WARNING"):
                    resultat = varsel(met)
                self.assertEqual(resultat, IngenVarsel(Grunn.UTILGJENGELIG))
                self.assertEqual(met.antall, 0)


class TolkingTest(MetTestBase):
    def test_200_gir_timeverdiene_kl_10_til_16_oslo(self):  # FR-9
        resultat = varsel(FalskMet(ok()))
        self.assertIsInstance(resultat, Varsel)
        # Vinter: 10.00–16.00 Oslo er 09–15 UTC.
        self.assertEqual([v.tidspunkt.hour for v in resultat.timeverdier], list(range(9, 16)))
        forste = resultat.timeverdier[0]
        self.assertEqual(forste.tidspunkt.utcoffset(), timedelta(0))
        self.assertAlmostEqual(forste.temperatur_c, 3.8)
        self.assertEqual(forste.nedbor_mm, 0.0)

    def test_tidspunkter_med_offset_normaliseres_til_utc(self):  # FR-9
        data = json.loads(les("200_timeverdier.json"))
        for punkt in data["properties"]["timeseries"]:
            punkt["time"] = punkt["time"].replace("Z", "+00:00")
        data["properties"]["timeseries"][5]["time"] = "2026-12-01T12:00:00+01:00"  # 11.00 UTC
        svar = httpx2.Response(200, json=data, headers={"Expires": EXPIRES})
        varsel(FalskMet(svar))
        tider = [t["tidspunkt"] for t in Vaerbuffer.objects.get().timeverdier]
        self.assertIn("2026-12-01T11:00:00+00:00", tider)
        self.assertTrue(all(t.endswith("+00:00") for t in tider))

    def test_tidspunkt_uten_tidssone_er_ugyldig(self):  # FR-10
        data = json.loads(les("200_timeverdier.json"))
        data["properties"]["timeseries"][0]["time"] = "2026-12-01T06:00:00"
        with self.assertLogs("tjenester.met", "WARNING"):
            resultat = varsel(FalskMet(httpx2.Response(200, json=data)))
        self.assertEqual(resultat, IngenVarsel(Grunn.UTILGJENGELIG))

    def test_nedbor_kommer_fra_neste_time(self):  # FR-9
        resultat = varsel(FalskMet(ok()))
        nedbor = {v.tidspunkt.hour: v.nedbor_mm for v in resultat.timeverdier}
        self.assertEqual((nedbor[10], nedbor[11], nedbor[12]), (0.3, 0.3, 0.0))

    def test_bare_seks_timers_verdier_gir_tidspunktene_kl_10_til_16(self):  # FR-9
        met = FalskMet(ok("200_seks_timer.json"))
        resultat = varsel(met, dato=date(2026, 12, 3))
        self.assertIsInstance(resultat, Varsel)
        self.assertEqual(len(resultat.timeverdier), 1)  # 12.00 UTC = 13.00 Oslo
        self.assertEqual(resultat.timeverdier[0].nedbor_mm, 1.2)

    def test_dato_utenfor_tidsserien_gir_for_langt_frem(self):  # FR-10
        resultat = varsel(FalskMet(ok()), dato=date(2026, 12, 20))
        self.assertEqual(resultat, IngenVarsel(Grunn.FOR_LANGT_FREM))

    def test_203_brukes_som_200_med_advarsel(self):  # FR-9
        met = FalskMet(ok(status=203))
        with self.assertLogs("tjenester.met", "WARNING"):
            resultat = varsel(met)
        self.assertIsInstance(resultat, Varsel)
        self.assertEqual(Vaerbuffer.objects.count(), 1)


class BufferTest(MetTestBase):
    def test_200_lagrer_serien_expires_og_last_modified(self):  # AD-9
        varsel(FalskMet(ok()))
        rad = Vaerbuffer.objects.get()
        self.assertEqual(
            (rad.lat, rad.lon, rad.hoyde_m), (Decimal("59.9123"), Decimal("10.9124"), 200)
        )
        self.assertEqual(rad.expires, datetime(2026, 12, 1, 8, 30, tzinfo=UTC))
        self.assertEqual(rad.last_modified, LAST_MODIFIED)
        self.assertEqual(len(rad.timeverdier), 14)
        self.assertIsNone(rad.siste_feil)

    def test_gyldig_buffer_brukes_for_en_annen_dato_uten_kall(self):  # AD-9
        met = FalskMet(ok())
        varsel(met)
        resultat = varsel(met, na=NA + timedelta(minutes=10), dato=date(2026, 12, 20))
        self.assertEqual(met.antall, 1)
        self.assertEqual(resultat, IngenVarsel(Grunn.FOR_LANGT_FREM))
        self.assertIsInstance(varsel(met, na=NA + timedelta(minutes=10)), Varsel)
        self.assertEqual(met.antall, 1)

    def test_utlopt_buffer_sender_if_modified_since(self):  # AD-9
        met = FalskMet(
            ok(), httpx2.Response(304, headers={"Expires": "Tue, 01 Dec 2026 09:00:00 GMT"})
        )
        varsel(met)
        varsel(met, na=NA + timedelta(hours=1))
        self.assertNotIn("If-Modified-Since", met.foresporsler[0].headers)
        self.assertEqual(met.foresporsler[1].headers["If-Modified-Since"], LAST_MODIFIED)

    def test_304_beholder_timeverdiene_og_oppdaterer_expires(self):  # AD-9
        met = FalskMet(
            ok(), httpx2.Response(304, headers={"Expires": "Tue, 01 Dec 2026 10:00:00 GMT"})
        )
        varsel(met)
        for_304 = list(Vaerbuffer.objects.get().timeverdier)
        resultat = varsel(met, na=NA + timedelta(hours=1))
        rad = Vaerbuffer.objects.get()
        self.assertIsInstance(resultat, Varsel)
        self.assertEqual(rad.timeverdier, for_304)
        self.assertEqual(rad.expires, datetime(2026, 12, 1, 10, 0, tzinfo=UTC))
        self.assertEqual(rad.last_modified, LAST_MODIFIED)
        varsel(met, na=NA + timedelta(hours=1, minutes=30))
        self.assertEqual(met.antall, 2)  # ikke kalt igjen før den nye Expires

    def test_304_med_last_modified_oppdaterer_last_modified(self):  # AD-9
        nytt = "Tue, 01 Dec 2026 09:00:00 GMT"
        svar = httpx2.Response(
            304, content=les("304.txt"), headers={"Expires": EXPIRES, "Last-Modified": nytt}
        )
        met = FalskMet(ok(), svar)
        varsel(met)
        varsel(met, na=NA + timedelta(hours=1))
        self.assertEqual(Vaerbuffer.objects.get().last_modified, nytt)

    def test_expires_som_mangler_mangler_tidssone_eller_er_passert_far_ti_minutter(self):  # AD-9
        for navn, headers in {
            "mangler": {},
            "uten tidssone": {"Expires": "Tue, 01 Dec 2026 08:30:00 -0000"},
            "passert": {"Expires": "Tue, 01 Dec 2026 07:00:00 GMT"},
            "null": {"Expires": "0"},
        }.items():
            with self.subTest(navn):
                Vaerbuffer.objects.all().delete()
                varsel(
                    FalskMet(
                        httpx2.Response(200, content=les("200_timeverdier.json"), headers=headers)
                    )
                )
                self.assertEqual(Vaerbuffer.objects.get().expires, NA + timedelta(minutes=10))

    def test_200_etter_utlop_erstatter_serien(self):  # AD-9
        ny = ok(
            "200_seks_timer.json",
            expires="Tue, 01 Dec 2026 12:00:00 GMT",
            last_modified="Tue, 01 Dec 2026 09:00:00 GMT",
        )
        met = FalskMet(ok(), ny)
        varsel(met)
        varsel(met, na=NA + timedelta(hours=1), dato=date(2026, 12, 3))
        rad = Vaerbuffer.objects.get()
        self.assertEqual(len(rad.timeverdier), 3)
        self.assertEqual(rad.last_modified, "Tue, 01 Dec 2026 09:00:00 GMT")
        self.assertEqual(rad.expires, datetime(2026, 12, 1, 12, 0, tzinfo=UTC))

    def test_svar_uten_lesbar_expires_far_ti_minutter(self):  # AD-9
        varsel(FalskMet(ok(expires="ikke en dato")))
        self.assertEqual(Vaerbuffer.objects.get().expires, NA + timedelta(minutes=10))

    def test_ulike_hoyder_og_steder_har_hver_sin_rad(self):  # AD-9
        met = FalskMet(ok())
        varsel(met)
        varsel(met, sted=(59.912345, 10.912399, 300))
        varsel(met, sted=(60.0, 10.912399, 200))
        self.assertEqual((met.antall, Vaerbuffer.objects.count()), (3, 3))


class FeilTest(MetTestBase):
    def test_feilsvar_gir_utilgjengelig_og_kaster_aldri(self):  # FR-10
        feil = {
            "429": httpx2.Response(429, content=les("429.json")),
            "500": httpx2.Response(500, content=les("500.json")),
            "403": httpx2.Response(403, content=b""),
            "503": httpx2.Response(503, content=b""),
            "ugyldig json": httpx2.Response(200, content=les("ugyldig.json")),
            "tom serie": httpx2.Response(
                200, content=json.dumps({"properties": {"timeseries": []}}).encode()
            ),
            "feil form": httpx2.Response(200, content=b'{"properties": {}}'),
            "timeout": httpx2.ReadTimeout("for sent"),
            "nettfeil": httpx2.ConnectError("nede"),
        }
        for navn, svar in feil.items():
            with self.subTest(navn), self.assertLogs("tjenester.met", "WARNING"):
                Vaerbuffer.objects.all().delete()
                resultat = varsel(FalskMet(svar))
                self.assertEqual(resultat, IngenVarsel(Grunn.UTILGJENGELIG))

    def test_304_uten_lagret_serie_er_en_feil(self):  # FR-10
        svar = httpx2.Response(304, content=les("304.txt"))
        with self.assertLogs("tjenester.met", "WARNING"):
            resultat = varsel(FalskMet(svar))
        self.assertEqual(resultat, IngenVarsel(Grunn.UTILGJENGELIG))
        self.assertEqual(Vaerbuffer.objects.get().timeverdier, [])

    def test_ugyldig_svar_lagres_ikke(self):  # FR-10
        with self.assertLogs("tjenester.met", "WARNING"):
            varsel(FalskMet(httpx2.Response(200, content=les("ugyldig.json"))))
        rad = Vaerbuffer.objects.get()
        self.assertEqual(rad.timeverdier, [])
        self.assertIsNone(rad.expires)
        self.assertIsNotNone(rad.siste_feil)

    def test_feil_logges_med_status_uten_koordinater(self):  # FR-10
        with self.assertLogs("tjenester.met", "WARNING") as logg:
            varsel(FalskMet(httpx2.Response(429, content=les("429.json"))))
        tekst = " ".join(logg.output)
        self.assertIn("429", tekst)
        self.assertNotIn("59.9", tekst)

    def test_utlopt_buffer_brukes_ikke_til_tips_men_staar(self):  # FR-10
        met = FalskMet(ok(), httpx2.Response(500, content=les("500.json")))
        varsel(met)
        with self.assertLogs("tjenester.met", "WARNING"):
            resultat = varsel(met, na=NA + timedelta(hours=1))
        self.assertEqual(resultat, IngenVarsel(Grunn.UTILGJENGELIG))
        rad = Vaerbuffer.objects.get()
        self.assertEqual(len(rad.timeverdier), 14)
        self.assertEqual(rad.last_modified, LAST_MODIFIED)

    def test_ventetid_etter_feil_hindrer_nytt_kall(self):  # FR-10, NFR-2
        met = FalskMet(httpx2.Response(429, content=les("429.json")), ok())
        with self.assertLogs("tjenester.met", "WARNING"):
            varsel(met)
        innen = varsel(met, na=NA + timedelta(seconds=30))
        self.assertEqual(innen, IngenVarsel(Grunn.UTILGJENGELIG))
        self.assertEqual(met.antall, 1)
        etter = varsel(met, na=NA + timedelta(seconds=61))
        self.assertIsInstance(etter, Varsel)
        self.assertEqual(met.antall, 2)
        self.assertIsNone(Vaerbuffer.objects.get().siste_feil)

    @override_settings(MET_VENTETID_ETTER_FEIL_S=5)
    def test_ventetiden_kommer_fra_settings(self):  # NFR-2
        met = FalskMet(httpx2.Response(500, content=les("500.json")), ok())
        with self.assertLogs("tjenester.met", "WARNING"):
            varsel(met)
        self.assertIsInstance(varsel(met, na=NA + timedelta(seconds=6)), Varsel)

    def test_feil_i_databasen_kastes_ikke_videre(self):  # FR-10
        from unittest import mock

        with mock.patch("tjenester.met.Vaerbuffer.objects") as objekter:
            objekter.filter.side_effect = RuntimeError("db nede")
            with self.assertLogs("tjenester.met", "WARNING"):
                resultat = varsel(FalskMet(ok()))
        self.assertEqual(resultat, IngenVarsel(Grunn.UTILGJENGELIG))


class SamtidigTest(MetTestBase):
    def test_rad_opprettet_mellom_lesing_og_skriving_gir_fortsatt_varsel(self):  # NFR-2
        def annen_instans():
            Vaerbuffer.objects.get_or_create(
                lat=Decimal("59.9123"),
                lon=Decimal("10.9124"),
                hoyde_m=200,
                defaults={"timeverdier": [], "expires": NA},
            )

        met = FalskMet(ok(), under_kall=annen_instans)
        resultat = varsel(met)
        self.assertIsInstance(resultat, Varsel)
        self.assertEqual(Vaerbuffer.objects.count(), 1)
        self.assertEqual(len(Vaerbuffer.objects.get().timeverdier), 14)


class KildeTest(TestCase):
    def test_met_adressen_star_bare_i_tjenester_met(self):  # AR-2
        funnet = []
        for fil in ROT.rglob("*.py"):
            relativ = fil.relative_to(ROT).parts
            if relativ[0] in {"venv", ".venv", "node_modules", "tests", ".claude", "_bmad"}:
                continue
            if "api.met.no" in fil.read_text(encoding="utf-8"):
                funnet.append("/".join(relativ))
        self.assertEqual(funnet, ["tjenester/met.py"])
