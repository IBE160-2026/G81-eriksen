"""Turillustrasjon på Turforslag, Søk og Turoppsummering (story 6.1, FR-6, UX-DR12, AR-17)."""

import re
from dataclasses import replace
from datetime import date
from io import StringIO
from unittest import mock

from django.core.management import call_command
from django.test import TestCase

from domene.illustrasjon import lag_illustrasjon
from tests.web.testturer import TURER, lag_tur, lagre_testturer
from turforslag import turdata
from turforslag.models import Bruker, Registrering
from turforslag.sokflyt import PYNT_TUR_ID

I_DAG = date(2026, 11, 26)
SVG = re.compile(r"<svg class=.illu-.*?</svg>", re.DOTALL)
BILDETEKST = "Tur-retur. Laveste punkt 210 moh, høyeste 270 moh."
KART = 'class="kart no-js"'


def figurer(html: str) -> list[str]:
    return re.findall(r"<figure\b.*?</figure>", html, re.DOTALL)


def lang_tur(tur_id=PYNT_TUR_ID, **endringer):
    """En tur med mange punkter: 600 punkter i ruten og 400 i profilen."""
    ruten = tuple((10.7 + i * 1e-4, 59.95 + ((i * 7) % 50) * 1e-4) for i in range(600))
    profilen = tuple((i * 10.0, 200.0 + (i % 40) * 3) for i in range(400))
    felt = {"navn": "Pyntetur", "geometry": ruten, "hoydeprofil": profilen} | endringer
    return lag_tur(tur_id, "brate", **felt)


@mock.patch("django.utils.timezone.localdate", return_value=I_DAG)
class ForslagIllustrasjonTest(TestCase):
    @classmethod
    def setUpTestData(cls):
        lagre_testturer()

    def forslag(self, **data):
        felt = {"varighet": "150", "dato": "2026-11-26", "turtype": "utsikt", "startpunkt": ""}
        svar = self.client.post("/", felt | data)
        return svar["Location"], self.client.get(svar["Location"])

    def test_figur_med_bildetekst_og_skjulte_svg(self, _):  # FR-6, UX-DR18
        _, svar = self.forslag()
        (figur,) = figurer(svar.content.decode())
        self.assertIn("<figcaption", figur)
        self.assertIn(BILDETEKST, figur)
        svger = SVG.findall(figur)
        self.assertEqual(len(svger), 2)
        for svg in svger:
            self.assertIn('aria-hidden="true"', svg)
            self.assertIn('focusable="false"', svg)
        self.assertIn('viewBox="0 0 96 72"', svger[0])
        self.assertIn('viewBox="0 0 300 76"', svger[1])

    def test_svg_har_ingen_farger_style_title_skript_eller_lenker(self, _):  # AR-17
        _, svar = self.forslag()
        for svg in SVG.findall(figurer(svar.content.decode())[0]):
            for forbudt in (
                "<title",
                "style=",
                "<script",
                "<a ",
                "href",
                "xlink",
                "<image",
                "<use",
            ):
                self.assertNotIn(forbudt, svg)
            self.assertIsNone(re.search(r"#[0-9a-fA-F]{3,8}\b|rgb|hsl|url\(", svg), svg)

    def test_bildeteksten_har_samme_tall_som_kartet_i_tekst(self, _):  # FR-6, UX-DR15
        _, svar = self.forslag()
        self.assertContains(svar, "fra 210 til 270 moh")
        self.assertContains(svar, "Laveste punkt 210 moh, høyeste 270 moh")

    def test_plass_5_etter_ut_no_og_for_kartet(self, _):  # UX-DR12
        turdata.lagre_turer([replace(TURER[0], ut_no_url="https://ut.no/turforslag/1")])
        _, svar = self.forslag(turtype="", varighet="180")
        html = svar.content.decode()
        self.assertIn('class="ut-no"', html)
        self.assertLess(html.index('class="faktarute"'), html.index('class="ut-no"'))
        self.assertLess(html.index('class="ut-no"'), html.index("<figure"))
        self.assertLess(html.index("<figure"), html.index(KART))
        self.assertLess(html.index("<figure"), html.index("Kartet i tekst</h2>"))

    def test_plass_5_med_kildelenke_i_stedet_for_ut_no(self, _):  # UX-DR12, FR-6
        _, svar = self.forslag(turtype="", varighet="180")
        html = svar.content.decode()
        self.assertEqual(html.count('class="ut-no"'), 1)
        self.assertLess(html.index('class="faktarute"'), html.index('class="ut-no"'))
        self.assertLess(html.index('class="ut-no"'), html.index("<figure"))

    def test_ingen_figur_for_tur_med_for_faa_punkter(self, _):  # FR-6, NFR-2, AR-22
        turdata.lagre_turer([replace(TURER[1], geometry=TURER[1].geometry[:1])])
        _, svar = self.forslag()
        html = svar.content.decode()
        self.assertEqual(figurer(html), [])
        self.assertNotIn("turillustrasjon", html)
        self.assertContains(svar, "Kartet i tekst</h2>")
        self.assertContains(svar, KART)
        self.assertContains(svar, "Åsen utsikt")
        # Samme for en for kort profil.
        turdata.lagre_turer([replace(TURER[1], hoydeprofil=((0, 210),))])
        _, svar = self.forslag()
        self.assertEqual(figurer(svar.content.decode()), [])

    def test_fragmentet_har_figuren(self, _):  # FR-6, UX-DR12
        adresse, _ = self.forslag()
        innhold = self.client.get(adresse, headers={"x-fragment": "1"}).content.decode()
        self.assertEqual(len(figurer(innhold)), 1)
        self.assertIn(BILDETEKST, innhold)
        self.assertLess(innhold.index("<figure"), innhold.index(KART))

    def test_ingen_style_attributter_og_csp_uten_style_src(self, _):  # AR-17
        _, svar = self.forslag()
        self.assertNotIn("style=", svar.content.decode())
        self.assertNotIn("style-src", svar["Content-Security-Policy"])

    def test_mange_punkter_gir_hoyst_200_per_linje(self, _):  # FR-6
        turdata.lagre_turer([lang_tur("utsikt-kort", turtyper=("utsikt",), navn="Åsen utsikt")])
        _, svar = self.forslag()
        linjer = re.findall(
            r'<path class="illu-(?:rute|profil)-linje" d="([^"]+)"', svar.content.decode()
        )
        self.assertEqual(len(linjer), 2)
        for linje in linjer:
            self.assertLessEqual(linje.count("L") + 1, 200)
            self.assertGreater(linje.count("L"), 100)


class HistorikkIllustrasjonTest(TestCase):
    def test_forslag_fra_historikken_har_figuren(self):  # FR-6, FR-17
        lagre_testturer()
        ola = Bruker.objects.create_user("ola@eksempel.no", "Passord2026!")
        self.client.force_login(ola)
        r = Registrering.objects.create(
            bruker=ola,
            tur_id="utsikt-kort",
            dato=date(2026, 11, 7),
            brukt_tid_min=110,
            vanskelighet="lett",
            fornoydhet=5,
        )
        svar = self.client.get(f"/historikk/{r.id}/")
        self.assertEqual(svar.status_code, 200)
        html = svar.content.decode()
        self.assertEqual(len(figurer(html)), 1)
        self.assertIn(BILDETEKST, html)
        self.assertLess(html.index("<figure"), html.index(KART))

    def test_historikk_har_kildelenke_for_tur_uten_url(self):  # FR-6, FR-17
        lagre_testturer()
        ola = Bruker.objects.create_user("ola2@eksempel.no", "Passord2026!")
        self.client.force_login(ola)
        r = Registrering.objects.create(
            bruker=ola,
            tur_id="utsikt-kort",
            dato=date(2026, 11, 7),
            brukt_tid_min=110,
            vanskelighet="lett",
            fornoydhet=5,
        )
        html = self.client.get(f"/historikk/{r.id}/").content.decode()
        self.assertEqual(html.count('class="ut-no"'), 1)
        self.assertIn("Se rutedataene hos Kartverket", html)
        self.assertNotIn("Se turen på ut.no", html)


class SokPyntTest(TestCase):
    def test_pynt_tur_finnes_i_de_ekte_turdataene_med_illustrasjon(self):  # FR-6, UX-DR10
        call_command("lastinn", stdout=StringIO(), stderr=StringIO())
        tur = turdata.hent_tur(PYNT_TUR_ID)
        self.assertIsNotNone(tur, f"{PYNT_TUR_ID} finnes ikke i data/turer.geojson")
        self.assertIsNotNone(lag_illustrasjon(tur))
        self.assertIn("sok-pynt", self.client.get("/").content.decode())

    def test_pynt_uten_bildetekst_med_kreditering(self):  # FR-6, UX-DR10, NFR-7
        lagre_testturer()
        turdata.lagre_turer([lang_tur()])
        html = self.client.get("/").content.decode()
        (pynt,) = re.findall(r'<div class="sok-pynt">.*?</p>\s*</div>', html, re.DOTALL)
        self.assertIn('aria-hidden="true"', pynt)
        self.assertIn("turillustrasjon-pynt", pynt)
        self.assertEqual(len(SVG.findall(pynt)), 2)
        self.assertNotIn("figcaption", pynt)
        self.assertNotIn(" moh", pynt)
        self.assertIn(
            'Rute: © <a href="https://www.kartverket.no/api-og-data/vilkar-for-bruk">Kartverket</a>',
            pynt,
        )
        self.assertEqual(figurer(html), [])
        self.assertNotIn("style=", html)

    def test_kreditering_for_osm(self):  # NFR-7
        lagre_testturer()
        turdata.lagre_turer([lang_tur(kilde="osm")])
        self.assertContains(
            self.client.get("/"),
            'Rute: © <a href="https://www.openstreetmap.org/copyright" lang="en">'
            "OpenStreetMap contributors</a>",
        )

    def test_ukjent_pynt_tur_gir_ingen_pynt_og_ingen_feil(self):  # FR-6
        lagre_testturer()
        svar = self.client.get("/")
        self.assertEqual(svar.status_code, 200)
        self.assertNotContains(svar, "sok-pynt")
        self.assertContains(svar, "Hvor lang tid har du?")

    def test_pynt_tur_med_for_faa_punkter_gir_ingen_pynt(self):  # FR-6
        lagre_testturer()
        turdata.lagre_turer([lang_tur(geometry=((10.7, 59.95),))])
        self.assertNotContains(self.client.get("/"), "sok-pynt")


class TuroppsummeringIllustrasjonTest(TestCase):
    def setUp(self):
        lagre_testturer()
        turdata.lagre_turer([lang_tur("marka-lang")])

    def test_liten_variant_uten_bildetekst_i_registrering(self):  # FR-6, UX-DR28
        ola = Bruker.objects.create_user("ola@eksempel.no", "Passord2026!")
        self.client.force_login(ola)
        html = self.client.get("/registrer/marka-lang/").content.decode()
        (kort,) = re.findall(r'<section class="turoppsummering".*?</section>', html, re.DOTALL)
        self.assertIn("turillustrasjon-liten", kort)
        self.assertIn('aria-hidden="true"', kort)
        self.assertEqual(len(SVG.findall(kort)), 2)
        self.assertNotIn("figcaption", kort)
        self.assertIn("Rute: © ", kort)

    def test_gjest_far_den_pa_logg_inn_og_lag_konto(self):  # FR-6, UX-DR28
        for side in ("logg-inn", "lag-konto"):
            svar = self.client.get(f"/{side}/?next=/registrer/marka-lang/")
            self.assertEqual(svar.status_code, 200, side)
            self.assertContains(svar, "turillustrasjon-liten", msg_prefix=side)

    def test_ingen_illustrasjon_uten_nok_punkter(self):  # FR-6, AR-22
        turdata.lagre_turer([lang_tur("marka-lang", hoydeprofil=((0, 1),))])
        ola = Bruker.objects.create_user("ola@eksempel.no", "Passord2026!")
        self.client.force_login(ola)
        svar = self.client.get("/registrer/marka-lang/")
        self.assertContains(svar, 'class="turoppsummering"')
        self.assertNotContains(svar, "turillustrasjon")
