"""Fritekstønsket på Søk (FR-4, NFR-8): bryter, felt, grense på 200 tegn og at det ikke lagres."""

import json
import re
import shutil
import subprocess
import unittest
from datetime import date
from pathlib import Path
from unittest import mock

from django.test import TestCase, override_settings

from domene.onske import lengde_onske
from tests.web.testturer import lagre_testturer

ROT = Path(__file__).resolve().parents[2]
I_DAG = date(2026, 11, 26)
ONSKE = "forbi et vann"


def data(**endringer):
    soke = {"varighet": "180", "dato": "2026-11-28", "turtype": "", "startpunkt": ""}
    soke.update(endringer)
    return soke


class FritekstBase(TestCase):
    @classmethod
    def setUpTestData(cls):
        lagre_testturer()

    def setUp(self):
        patcher = mock.patch("django.utils.timezone.localdate", return_value=I_DAG)
        patcher.start()
        self.addCleanup(patcher.stop)

    def forslag(self, svar) -> str:
        """Forslagssiden uten CSRF-token og søke-ID, så to søk kan sammenlignes."""
        self.assertEqual(svar.status_code, 302)
        side = self.client.get(svar["Location"]).content.decode()
        side = re.sub(r'value="[A-Za-z0-9]{64}"', "", side)
        side = re.sub(r"/forslag/[A-Za-z0-9_-]+/", "/forslag/ID/", side)
        return re.sub(r"sok=[A-Za-z0-9_-]+", "sok=ID", side)


@override_settings(FRITEKST_AKTIV=False)
class AvTest(FritekstBase):
    def test_innstillingen_er_paa_som_standard_fra_4_7(self):  # FR-4, FR-11, PRD §7.1
        from config import settings

        self.assertIs(settings.FRITEKST_AKTIV, True)

    def test_feltet_vises_ikke(self):  # FR-4
        side = self.client.get("/").content.decode()
        self.assertNotIn("<textarea", side)
        self.assertNotIn("Fritekst", side)
        self.assertNotIn("onske", side)

    def test_manipulert_post_med_onske_gir_ingen_feil_og_lagrer_ikke_onsket(self):  # NFR-8
        for onske in (ONSKE, "x" * 500, "   "):
            with self.subTest(lengde=len(onske)):
                svar = self.client.post("/", data(onske=onske))
                self.assertEqual(svar.status_code, 302)
                lagret = str(dict(self.client.session))
                self.assertNotIn("x" * 20, lagret)
                self.assertNotIn(ONSKE, lagret)

    def test_soket_er_som_for(self):  # FR-4
        med = self.client.post("/", data(onske=ONSKE))
        uten = self.client.post("/", data())
        self.assertEqual(self.forslag(med), self.forslag(uten))


@override_settings(FRITEKST_AKTIV=True)
class PaTest(FritekstBase):
    def side(self):
        return self.client.get("/").content.decode()

    def test_feltet_har_etikett_plassholder_og_hjelpetekst(self):  # FR-4, UX-DR9
        side = self.side()
        self.assertIn("<textarea", side)
        self.assertRegex(
            side, r'<label class="label" for="onske">Fritekstønske <span[^>]*>\(valgfritt\)'
        )
        self.assertIn(
            'placeholder="For eksempel &quot;rundt 5 km&quot; eller &quot;forbi et vann&quot;"',
            side,
        )
        self.assertIn(
            "Jeg prøver å ta hensyn til ønsket ditt. Det sendes til KI, så skriv ikke navn "
            "eller andre personopplysninger.",
            side,
        )

    def test_feltet_star_etter_startpunkt_og_for_knappen(self):  # FR-4, UX-DR9
        side = self.side()
        self.assertLess(side.index('name="startpunkt"'), side.index("<textarea"))
        self.assertLess(side.index("<textarea"), side.index("Finn en tur"))

    def test_ingen_maxlength_og_ingen_teller_uten_javascript(self):  # FR-4, UX-DR9
        side = self.side()
        self.assertNotIn("maxlength", side)
        self.assertNotIn("/ 200 tegn", side)
        self.assertNotIn("onske-teller", side)
        self.assertNotIn("style=", side)

    def test_200_tegn_er_gyldig(self):  # FR-4
        svar = self.client.post("/", data(onske="x" * 200))
        self.assertEqual(svar.status_code, 302)

    def test_201_tegn_gir_feil_ved_feltet(self):  # FR-4, UX-DR6, NFR-8
        svar = self.client.post("/", data(onske="x" * 201))
        side = svar.content.decode()
        self.assertEqual(svar.status_code, 200)
        self.assertIn("Ønsket kan ha høyst 200 tegn. Nå har det 201.", side)
        self.assertEqual(side.count('class="feltfeil"'), 1)
        self.assertRegex(side, r'<textarea[^>]*aria-invalid="true"')
        self.assertRegex(side, r'<textarea[^>]*aria-describedby="onske-feil onske-hint"')
        self.assertRegex(side, r"<textarea[^>]* autofocus")
        self.assertIn("feltfeil-ikon", side)  # «!»-ikonet, så feilen ikke bare vises med farge
        self.assertIn("x" * 201, side)  # teksten beholdes
        self.assertNotIn("sok", self.client.session)

    def test_linjeskift_telles_som_ett_tegn(self):  # FR-4
        onske = "x" * 198 + "\r\n" + "y"  # 200 tegn etter \r\n -> \n
        self.assertEqual(self.client.post("/", data(onske=onske)).status_code, 302)
        feil = self.client.post("/", data(onske="x" * 199 + "\r\n" + "y"))
        self.assertIn("Nå har det 201.", feil.content.decode())

    def test_mellomrom_forst_og_sist_telles_ikke(self):  # FR-4
        onske = "  \n" + "x" * 200 + "\r\n   "
        self.assertEqual(self.client.post("/", data(onske=onske)).status_code, 302)

    def test_bare_mellomrom_er_tomt_og_gyldig(self):  # FR-4
        for onske in ("", "   ", "\r\n\r\n", "\t"):
            with self.subTest(onske=repr(onske)):
                self.assertEqual(self.client.post("/", data(onske=onske)).status_code, 302)

    def test_emoji_er_ett_tegn(self):  # FR-4, AR-18
        self.assertEqual(self.client.post("/", data(onske="😀" * 200)).status_code, 302)
        feil = self.client.post("/", data(onske="😀" * 201))
        self.assertIn("Nå har det 201.", feil.content.decode())

    def test_feil_i_et_annet_felt_beholder_onsket(self):  # FR-4
        svar = self.client.post("/", data(varighet="", onske=ONSKE))
        side = svar.content.decode()
        self.assertEqual(svar.status_code, 200)
        self.assertRegex(side, r"<textarea[^>]*>forbi et vann</textarea>")
        self.assertNotRegex(side, r"<textarea[^>]*aria-invalid")

    def test_nul_tegn_gir_feil_uten_krasj(self):  # NFR-8
        svar = self.client.post("/", data(onske="a\x00b"))
        self.assertEqual(svar.status_code, 200)
        self.assertEqual(svar.content.decode().count('class="feltfeil"'), 1)

    def test_enormt_onske_ekkoes_bare_delvis_tilbake(self):  # NFR-8
        svar = self.client.post("/", data(onske="x" * 100_000))
        side = svar.content.decode()
        self.assertIn("Nå har det 100000.", side)
        # Kartet på Søk (ca. 100 kB) er med i begge sidene; ønsket på 100 000 tegn ekkoes ikke.
        vanlig = self.client.post("/", data(onske="x" * 201)).content.decode()
        self.assertLess(len(side), len(vanlig) + 10_000)

    def test_feil_rekkefolge_felt_for_onske_far_fokus(self):  # UX-DR6
        side = self.client.post("/", data(varighet="", onske="x" * 201)).content.decode()
        self.assertRegex(side, r"<select[^>]*name=\"varighet\"[^>]* autofocus")
        self.assertNotRegex(side, r"<textarea[^>]* autofocus")

    def test_gyldig_onske_lagres_i_soketilstanden(self):  # FR-4, FR-11, AD-5
        svar = self.client.post("/", data(onske=ONSKE))
        self.assertEqual(svar.status_code, 302)
        lagret = next(iter(self.client.session["sok"].values()))
        self.assertEqual(lagret["onske"], ONSKE)

    def test_endre_sok_fyller_inn_onsket(self):  # FR-11, UX-DR10
        svar = self.client.post("/", data(onske=ONSKE))
        sok_id = svar["Location"].rstrip("/").rsplit("/", 1)[1]
        side = self.client.get(f"/?sok={sok_id}").content.decode()
        self.assertRegex(side, r"<textarea[^>]*>forbi et vann</textarea>")


class JavaScriptTest(TestCase):
    def js(self) -> str:
        return (ROT / "turforslag/static/forbedring.js").read_text(encoding="utf-8")

    @unittest.skipUnless(shutil.which("node"), "node er ikke installert")
    def test_javascript_telling_er_lik_serverens(self):  # FR-4, AR-18
        funksjon = re.search(r"  function antallTegn\(tekst\) \{.*?\n  \}\n", self.js(), re.S)
        tilfeller = [
            "",
            "   ",
            "abc",
            "  abc  ",
            "a\r\nb",
            "a\rb",
            "😀" * 5,
            "æøå ÆØÅ",
            "\x1fab\x1f",
            "\x85ab\x85",
            "﻿ab﻿",
            " ab　",
            " ab ",
            " \t\n x \r\n ",
            "a" * 200,
            "😀" * 201,
            "a​b",
            " ab ",
        ]
        skript = (
            funksjon.group(0)
            + "console.log(JSON.stringify("
            + json.dumps(tilfeller)
            + ".map(antallTegn)));"
        )
        svar = subprocess.run(
            ["node", "-e", skript], capture_output=True, text=True, encoding="utf-8", check=True
        )
        self.assertEqual(json.loads(svar.stdout), [lengde_onske(t) for t in tilfeller])

    def test_telleren_har_teller_opplesning_og_stille_forste_kjoring(self):  # FR-4, AR-18
        js = self.js()
        for tekst in ("data-onske", '" / " + maks + " tegn"', "aria-live", "polite", "pageshow"):
            with self.subTest(tekst=tekst):
                self.assertIn(tekst, js)
        self.assertIn("Ønsket kan ha høyst", js)
