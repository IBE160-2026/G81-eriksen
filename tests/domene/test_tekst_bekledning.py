"""Tekstene for Bekledningstips: ukedag, dato og seksjonen (FR-9, FR-10, NFR-7)."""

from datetime import date
from unittest import TestCase

from domene.tekst import (
    BekledningsVisning,
    bekledningsvisning,
    formater_dato_med_ukedag,
    formater_ukedag,
)
from domene.tips import Grunn


class UkedagTest(TestCase):
    def test_ukedagen_har_sma_bokstaver(self):  # FR-9
        dager = ["mandag", "tirsdag", "onsdag", "torsdag", "fredag", "lørdag", "søndag"]
        for i, dag in enumerate(dager):
            with self.subTest(dag=dag):
                self.assertEqual(formater_ukedag(date(2026, 11, 23 + i)), dag)

    def test_dato_med_ukedag(self):  # FR-10
        self.assertEqual(formater_dato_med_ukedag(date(2026, 11, 28)), "lørdag 28. november")
        self.assertEqual(formater_dato_med_ukedag(date(2026, 12, 1)), "tirsdag 1. desember")


class BekledningsvisningTest(TestCase):
    DATO = date(2026, 11, 28)

    def test_med_tips_har_grunnlag_kreditering_og_ingen_melding(self):  # FR-9, NFR-7
        v = bekledningsvisning(self.DATO, ("A", "B"))
        self.assertEqual(v.overskrift, "Bekledningstips for lørdag")
        self.assertEqual(v.tips, ("A", "B"))
        self.assertEqual(v.grunnlag, "Etter værvarselet for startpunktet kl. 10–16.")
        self.assertEqual(v.kreditering, "Data fra MET Norge")
        self.assertTrue(v.kreditering_url.startswith("https://"))
        self.assertEqual(v.melding, "")

    def test_for_langt_frem_gir_melding_med_dato_og_uten_kreditering(self):  # FR-10
        v = bekledningsvisning(self.DATO, grunn=Grunn.FOR_LANGT_FREM)
        self.assertEqual(
            v.melding,
            "Jeg har ikke værvarsel for lørdag 28. november ennå, så jeg kan ikke gi "
            "bekledningstips. Varselet kommer omtrent 9–10 dager før.",
        )
        self.assertEqual((v.tips, v.grunnlag, v.kreditering, v.kreditering_url), ((), "", "", ""))

    def test_utilgjengelig_gir_melding_uten_kreditering(self):  # FR-10
        v = bekledningsvisning(self.DATO, grunn=Grunn.UTILGJENGELIG)
        self.assertEqual(
            v.melding,
            "Jeg får ikke hentet værvarselet akkurat nå, så jeg kan ikke gi bekledningstips.",
        )
        self.assertEqual((v.tips, v.kreditering), ((), ""))

    def test_uten_tips_og_uten_grunn_er_utilgjengelig(self):  # FR-10
        self.assertIn("Jeg får ikke hentet", bekledningsvisning(self.DATO).melding)

    def test_visningen_er_frossen(self):  # AR-2
        with self.assertRaises(AttributeError):
            BekledningsVisning("x").overskrift = "y"
