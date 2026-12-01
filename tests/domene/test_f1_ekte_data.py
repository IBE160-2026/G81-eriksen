"""Brukertest F1 (FR-8): «Utsikt fra Grorud stasjon, 2,5 t» mot den ekte turdatabasen."""

import json
import unittest
from datetime import date
from pathlib import Path

from domene.sok import Sok
from domene.tur import Tur
from domene.utvalg import NIVATAK_UTEN_HISTORIKK, Status, foresla_endringer, velg_turer

TURFIL = Path(__file__).resolve().parents[2] / "data" / "turer.geojson"


def alle_turer() -> list[Tur]:
    data = json.loads(TURFIL.read_text(encoding="utf-8"))
    return [Tur.fra_geojson_feature(f) for f in data["features"]]


class F1EkteDataTest(unittest.TestCase):
    def test_utsikt_fra_grorud_gir_konkrete_forslag(self):
        turer = alle_turer()
        sok = Sok(150, date(2026, 11, 29), turtype="utsikt", startpunkt_id="grorud")
        self.assertEqual(velg_turer(sok, turer, NIVATAK_UTEN_HISTORIKK).status, Status.INGEN_TREFF)
        forslag = foresla_endringer(sok, turer, NIVATAK_UTEN_HISTORIKK)
        self.assertEqual(
            [(f.felt, f.verdi, f.etikett) for f in forslag],
            [
                ("startpunkt", "vettakollen", "Prøv fra Vettakollen stasjon"),
                ("turtype", "marka", "Prøv marka (1 t 20 min)"),
            ],
        )
