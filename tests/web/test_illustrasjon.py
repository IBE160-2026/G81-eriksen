"""Turillustrasjon på Turforslag, Søk og Turoppsummering (story 6.1, FR-6, UX-DR12, AR-17)."""

import re
import tempfile
from dataclasses import replace
from datetime import date
from pathlib import Path
from unittest import mock

from django.test import TestCase

from tests.web.testturer import TURER, lag_tur, lagre_testturer
from turforslag import sokflyt, turdata
from turforslag.models import Bruker, Registrering

I_DAG = date(2026, 11, 26)
SVG = re.compile(r"<svg class=.illu-.*?</svg>", re.DOTALL)
BILDETEKST = "Tur-retur. Laveste punkt 210 moh, høyeste 270 moh."
KART = 'class="kart no-js"'


def figurer(html: str) -> list[str]:
    return re.findall(r"<figure\b.*?</figure>", html, re.DOTALL)


def lang_tur(tur_id="noklevann-rundt", **endringer):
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
        self.assertEqual(len(svger), 1)
        for svg in svger:
            self.assertIn('aria-hidden="true"', svg)
            self.assertIn('focusable="false"', svg)
        # Høydetallene på aksen er de samme som i bildeteksten (UX-DR15).
        self.assertIn(">270 m</text>", svger[0])
        self.assertIn(">210 m</text>", svger[0])
        self.assertIn('viewBox="0 0 470 140"', svger[0])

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
        linjer = re.findall(r'<path class="illu-profil-linje" d="([^"]+)"', svar.content.decode())
        self.assertEqual(len(linjer), 1)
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


class SokKartTest(TestCase):
    """Kartet på Søk (FR-4, FR-6, UX-DR10, NFR-7): kartfil og startpunktene som prikker."""

    def setUp(self):
        sokflyt._tom_kartcache()
        self.addCleanup(sokflyt._tom_kartcache)

    def kart(self):
        html = self.client.get("/").content.decode()
        (kart,) = re.findall(r'<div class="sok-kart">.*?</p>\s*</div>', html, re.DOTALL)
        (svg,) = re.findall(r"<svg .*?</svg>", kart, re.DOTALL)
        return html, kart, svg

    def test_sok_har_kartet_med_en_prikk_og_et_navn_per_startpunkt(self):  # FR-4, FR-6
        lagre_testturer()
        _, _, svg = self.kart()
        self.assertEqual(svg.count('class="sok-kart-prikk"'), 3)
        for navn in ("Bråten", "Åsen", "Øvresetra", "Oslo sentrum"):
            self.assertEqual(svg.count(f">{navn}</text>"), 1, navn)
        self.assertNotIn("Aaa uten turer", svg)  # uten turer, så ikke med
        self.assertIn("sok-kart-hav", svg)
        self.assertIn("sok-kart-vann", svg)
        self.assertIn("sok-kart-vei", svg)

    def test_svg_er_interaktivt_kart_uten_title_style_farger_og_skript(self):  # AR-17, FR-6
        lagre_testturer()
        html, kart, svg = self.kart()
        self.assertIn('role="group"', svg)
        self.assertIn('aria-label="Kart over startpunkter"', svg)
        self.assertIn('focusable="false"', svg)
        self.assertNotIn("aria-hidden", svg)
        for forbudt in ("<title", "style=", "#b", "rgb", "hsl", "<script", "<image", "onclick"):
            self.assertNotIn(forbudt, svg)
        self.assertNotIn("style=", html)
        self.assertEqual(figurer(html), [])
        self.assertEqual(SVG.findall(html), [])  # ingen Turillustrasjon på Søk
        self.assertNotIn("sok-pynt", html)

    def test_hver_prikk_er_en_lenke_med_aria_label(self):  # FR-4
        lagre_testturer()
        _, _, svg = self.kart()
        lenker = re.findall(r"<a [^>]*>", svg)
        self.assertEqual(len(lenker), 3)
        self.assertEqual(svg.count("</a>"), 3)
        for lenke in lenker:
            self.assertRegex(lenke, r'href="\?startpunkt=[^"#]+#startpunkt"')
            self.assertRegex(lenke, r'aria-label="Velg startpunkt [^"]+"')
            self.assertNotIn("aria-current", lenke)
        self.assertIn('aria-label="Velg startpunkt Åsen"', svg)

    def test_valgt_startpunkt_merkes_og_nullstilles_ved_nytt_klikk(self):  # FR-4
        lagre_testturer()
        html = self.client.get("/?startpunkt=brate").content.decode()
        (svg,) = re.findall(r"<svg viewBox.*?</svg>", html, re.DOTALL)
        valgt = [lenke for lenke in re.findall(r"<a [^>]*>", svg) if "aria-current" in lenke]
        self.assertEqual(len(valgt), 1)
        self.assertIn('aria-current="true"', valgt[0])
        self.assertIn('aria-label="Velg startpunkt Bråten"', valgt[0])
        self.assertIn('href="?startpunkt=#startpunkt"', valgt[0])
        self.assertIn("sok-kart-valgt", valgt[0])

    def test_ukjent_startpunkt_ignoreres(self):  # FR-4
        lagre_testturer()
        svar = self.client.get("/?startpunkt=xyz")
        self.assertEqual(svar.status_code, 200)
        self.assertNotIn('aria-current="true"', svar.content.decode())
        self.assertNotContains(svar, "sok-kart-valgt")

    def test_kreditering_under_kartet(self):  # NFR-7
        lagre_testturer()
        _, kart, svg = self.kart()
        self.assertIn(
            'Kart: © <a href="https://www.openstreetmap.org/copyright" lang="en">'
            "OpenStreetMap contributors</a>",
            kart,
        )
        self.assertLess(kart.index("</svg>"), kart.index("OpenStreetMap"))
        self.assertNotIn("Kartverket", kart)

    def test_kartet_finnes_uten_turdata_bare_uten_startpunkter(self):  # FR-6
        svar = self.client.get("/")  # tom database: ingen prikker, men kartet og sentrum
        self.assertEqual(svar.status_code, 200)
        self.assertContains(svar, "Hvor lang tid har du?")
        self.assertNotContains(svar, "sok-kart-prikk")

    def test_nytt_startpunkt_i_data_gir_ny_prikk_uten_kodeendring(self):  # FR-4
        lagre_testturer()
        _, _, for_ = self.kart()
        ny = replace(
            lag_tur("ny-tur", "brate"),
            startpunkt_id="nytt",
            startpunkt_navn="Nytt sted",
            startpunkt_lat=59.9,
            startpunkt_lon=10.6,
        )
        turdata.lagre_turer([ny])
        _, _, etter = self.kart()
        self.assertEqual(for_.count("sok-kart-prikk"), 3)
        self.assertEqual(etter.count("sok-kart-prikk"), 4)
        self.assertIn(">Nytt sted</text>", etter)

    def test_ingen_kart_og_ingen_feil_uten_gyldig_kartfil(self):  # FR-6
        lagre_testturer()
        with tempfile.TemporaryDirectory() as mappe:
            ugyldig = Path(mappe) / "sokkart.json"
            for innhold in (None, "ikke json", "{}", "[]"):
                if innhold is not None:
                    ugyldig.write_text(innhold)
                sokflyt._tom_kartcache()
                with self.subTest(innhold=innhold), mock.patch.object(sokflyt, "KARTFIL", ugyldig):
                    svar = self.client.get("/")
                    self.assertEqual(svar.status_code, 200)
                    self.assertNotContains(svar, "sok-kart")
                    self.assertContains(svar, "Hvor lang tid har du?")

    def test_forbigaaende_lesefeil_lagres_ikke(self):  # FR-6
        lagre_testturer()
        with mock.patch.object(sokflyt, "KARTFIL", Path("finnes-ikke.json")):
            with self.assertLogs("turforslag.sokflyt", "WARNING"):
                self.assertNotContains(self.client.get("/"), "sok-kart")
        self.assertContains(self.client.get("/"), "sok-kart-prikk")  # fila er lesbar igjen

    def test_kartet_er_skjult_under_1100_px_og_tar_ingen_plass(self):  # FR-6
        css = (Path(__file__).resolve().parents[2] / "turforslag/static/css/side.css").read_text(
            encoding="utf-8"
        )
        avsnitt = css.split("/* Kart over Oslomarka")[1].split("\n.sok-kart-hav")[0]
        for_media, i_media = avsnitt.split("@media (min-width: 1100px) {")
        self.assertIn(".sok-kart {\n  display: none;\n}", for_media)
        self.assertNotIn("display: block", for_media)
        self.assertIn("display: block", i_media)
        self.assertNotIn("display: none", i_media)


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
        self.assertEqual(len(SVG.findall(kort)), 1)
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
