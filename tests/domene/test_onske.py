"""Rensing og lengde for fritekstønsket (FR-4, NFR-8)."""

import json
from pathlib import Path
from unittest import TestCase

from domene.onske import MAKS_ONSKE, lengde_onske, rens_onske


class RensOnskeTest(TestCase):
    def test_grensen_er_200(self):  # FR-4
        self.assertEqual(MAKS_ONSKE, 200)

    def test_crlf_og_cr_blir_lf(self):  # FR-4
        self.assertEqual(rens_onske("a\r\nb\rc\nd"), "a\nb\nc\nd")

    def test_mellomrom_og_linjeskift_forst_og_sist_fjernes(self):  # FR-4
        self.assertEqual(rens_onske(" \t\r\n forbi et vann \n  "), "forbi et vann")

    def test_bare_mellomrom_blir_tomt(self):  # FR-4
        for tekst in ("", " ", "\r\n", " \t\n "):
            with self.subTest(tekst=repr(tekst)):
                self.assertEqual(rens_onske(tekst), "")

    def test_mellomrom_inni_beholdes(self):  # FR-4
        self.assertEqual(rens_onske("rundt  5 km"), "rundt  5 km")


class LengdeOnskeTest(TestCase):
    def test_crlf_er_ett_tegn(self):  # FR-4
        self.assertEqual(lengde_onske("a\r\nb"), 3)

    def test_emoji_er_ett_tegn(self):  # FR-4
        self.assertEqual(lengde_onske("😀😀"), 2)

    def test_norske_bokstaver_er_ett_tegn_hver(self):  # FR-4
        self.assertEqual(lengde_onske("æøå ÆØÅ"), 7)

    def test_lengden_regnes_etter_rensing(self):  # FR-4
        self.assertEqual(lengde_onske("  abc  "), 3)

    def test_felles_tilfeller_med_javascript(self):  # FR-4, AR-18
        """Samme tilfeller som `tests/js/forbedring.test.cjs`, så tegntelleren i nettleseren og
        serveren er enige."""
        fil = Path(__file__).resolve().parents[1] / "fixtures" / "onske_tegn.json"
        tilfeller = json.loads(fil.read_text(encoding="utf-8"))
        self.assertGreaterEqual(len(tilfeller), 20)
        for tilfelle in tilfeller:
            with self.subTest(tekst=tilfelle["tekst"][:20]):
                self.assertEqual(lengde_onske(tilfelle["tekst"]), tilfelle["forventet"])
