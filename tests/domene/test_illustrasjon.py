"""Turillustrasjon: punktene for rute og høydeprofil (story 6.1, FR-6, UX-DR12)."""

import math
import unittest
from dataclasses import replace

from domene.illustrasjon import (
    MAKS_PUNKTER,
    PROFIL_BREDDE,
    PROFIL_HOYDE,
    RUTE_BREDDE,
    RUTE_HOYDE,
    lag_illustrasjon,
)
from domene.tur import Form, Tur, Turniva

BASIS = Tur(
    id="t",
    navn="Tur",
    startpunkt_id="s",
    startpunkt_navn="Start",
    startpunkt_lat=60.0,
    startpunkt_lon=10.0,
    startpunkt_hoyde_m=100,
    form=Form.RUNDTUR,
    turtyper=("marka",),
    lengde_m=3000,
    hoydemeter_m=100,
    nedstigning_m=100,
    hoydeprofil=((0.0, 100.0), (1500.0, 200.0), (3000.0, 100.0)),
    turniva=Turniva.GRONN,
    estimert_tid_min=60,
    ut_no_url="",
    kilde="turrutebasen",
    lisens="CC BY 4.0",
    geometry=((10.0, 60.0), (10.02, 60.01), (10.0, 60.02)),
)


def tur(**endringer) -> Tur:
    return replace(BASIS, **endringer)


def innenfor(punkter, bredde, hoyde):
    return all(0 <= x <= bredde and 0 <= y <= hoyde for x, y in punkter)


class IllustrasjonTest(unittest.TestCase):
    def test_vanlig_tur_ligger_innenfor_viewbox(self):  # FR-6
        ill = lag_illustrasjon(BASIS)
        self.assertIsNotNone(ill)
        self.assertTrue(innenfor(ill.rute, RUTE_BREDDE, RUTE_HOYDE))
        self.assertTrue(innenfor(ill.profil, PROFIL_BREDDE, PROFIL_HOYDE))
        self.assertEqual(ill.start, ill.rute[0])
        self.assertTrue(ill.rute_sti.startswith("M"))
        self.assertIn(" L", ill.profil_sti)
        self.assertTrue(ill.profil_flate.endswith("Z"))

    def test_lik_malestokk_og_nord_opp(self):  # FR-6
        # 0,02 grader bred og 0,02 grader høy. Ved 60° N er lengdegraden halvparten så lang.
        geometri = ((10.0, 60.0), (10.02, 60.0), (10.02, 60.02), (10.0, 60.02))
        ill = lag_illustrasjon(tur(geometry=geometri))
        (x0, y0), (x1, y1), (_, y2), _ = ill.rute
        bredde, hoyde = x1 - x0, y0 - y2
        self.assertAlmostEqual(bredde / hoyde, math.cos(math.radians(60.01)), delta=0.02)
        self.assertGreater(y0, y2)  # nord (høyere breddegrad) er oppover, altså lavere y
        self.assertEqual(y0, y1)

    def test_rute_er_sentrert(self):  # FR-6
        ill = lag_illustrasjon(BASIS)
        xs = [x for x, _ in ill.rute]
        ys = [y for _, y in ill.rute]
        self.assertAlmostEqual((min(xs) + max(xs)) / 2, RUTE_BREDDE / 2, delta=0.1)
        self.assertAlmostEqual((min(ys) + max(ys)) / 2, RUTE_HOYDE / 2, delta=0.1)

    def test_nedsampling_til_hoyst_200_med_ender_og_ytterpunkter(self):  # FR-6
        n = 1000
        geometri = tuple((10 + i * 1e-4, 60 + math.sin(i / 50) * 0.01) for i in range(n))
        profil = tuple((float(i * 10), 100 + math.sin(i / 37) * 50) for i in range(n))
        profil = profil[:333] + ((3330.0, 1.0),) + profil[333:]  # laveste et sted midt i
        profil = profil[:777] + ((7770.0, 999.0),) + profil[777:]  # og høyeste
        ill = lag_illustrasjon(tur(geometry=geometri, hoydeprofil=profil))
        self.assertLessEqual(len(ill.rute), MAKS_PUNKTER)
        self.assertLessEqual(len(ill.profil), MAKS_PUNKTER)
        self.assertGreater(len(ill.rute), 100)
        hoyder = [y for _, y in ill.profil]
        self.assertEqual(min(hoyder), 24.0)  # høyeste punkt er med, øverst i flaten
        self.assertEqual(max(hoyder), 68.0)  # laveste punkt er med, nederst
        self.assertEqual(ill.profil[0][0], 2.0)
        self.assertEqual(ill.profil[-1][0], PROFIL_BREDDE - 2.0)

    def test_nedsampling_beholder_forste_og_siste_rutepunkt(self):  # FR-6
        # 500 punkter på en diagonal mot nordøst: første er lengst sørvest, siste lengst nordøst.
        n = 500
        geometri = tuple((10 + i * 1e-4, 60 + i * 1e-4) for i in range(n))
        ill = lag_illustrasjon(tur(geometry=geometri))
        self.assertLessEqual(len(ill.rute), MAKS_PUNKTER)
        self.assertLess(len(ill.rute), n)
        forste, siste = ill.rute[0], ill.rute[-1]
        # Første punkt er sørvest (lavest x, høyest y), siste nordøst (høyest x, lavest y).
        self.assertEqual(forste[0], min(x for x, _ in ill.rute))
        self.assertEqual(forste[1], max(y for _, y in ill.rute))
        self.assertEqual(siste[0], max(x for x, _ in ill.rute))
        self.assertEqual(siste[1], min(y for _, y in ill.rute))
        # De skalerte originalpunktene: samme figur som av bare første og siste punkt.
        ende = lag_illustrasjon(tur(geometry=(geometri[0], geometri[-1])))
        self.assertEqual((forste, siste), (ende.rute[0], ende.rute[-1]))
        self.assertEqual(ill.start, forste)

    def test_flat_profil_er_en_vannrett_linje_midt_i_flaten(self):  # FR-6, NFR-2
        ill = lag_illustrasjon(tur(hoydeprofil=((0.0, 150.0), (1000.0, 150.0), (2000.0, 150.0))))
        self.assertEqual({y for _, y in ill.profil}, {PROFIL_HOYDE / 2})
        self.assertTrue(innenfor(ill.profil, PROFIL_BREDDE, PROFIL_HOYDE))

    def test_profil_uten_avstand_gir_ikke_deling_pa_null(self):  # NFR-2
        ill = lag_illustrasjon(tur(hoydeprofil=((5.0, 100.0), (5.0, 200.0))))
        self.assertTrue(innenfor(ill.profil, PROFIL_BREDDE, PROFIL_HOYDE))

    def test_tur_retur_langs_samme_vei(self):  # FR-6, NFR-2
        ut = ((10.0, 60.0), (10.01, 60.005), (10.02, 60.01))
        ill = lag_illustrasjon(tur(form=Form.TUR_RETUR, geometry=ut + ut[-2::-1]))
        self.assertTrue(innenfor(ill.rute, RUTE_BREDDE, RUTE_HOYDE))

    def test_rett_nord_sor(self):  # FR-6, NFR-2
        ill = lag_illustrasjon(tur(geometry=((10.0, 60.0), (10.0, 60.01), (10.0, 60.02))))
        self.assertTrue(innenfor(ill.rute, RUTE_BREDDE, RUTE_HOYDE))
        self.assertEqual({x for x, _ in ill.rute}, {RUTE_BREDDE / 2})

    def test_rett_ost_vest_og_ett_punkt_gjentatt(self):  # NFR-2
        ost_vest = lag_illustrasjon(tur(geometry=((10.0, 60.0), (10.02, 60.0))))
        self.assertTrue(innenfor(ost_vest.rute, RUTE_BREDDE, RUTE_HOYDE))
        samme = lag_illustrasjon(tur(geometry=((10.0, 60.0), (10.0, 60.0))))
        self.assertTrue(innenfor(samme.rute, RUTE_BREDDE, RUTE_HOYDE))

    def test_faerre_enn_to_punkter_gir_ingen_illustrasjon(self):  # FR-6, NFR-2
        self.assertIsNone(lag_illustrasjon(tur(geometry=((10.0, 60.0),))))
        self.assertIsNone(lag_illustrasjon(tur(geometry=())))
        self.assertIsNone(lag_illustrasjon(tur(hoydeprofil=((0.0, 100.0),))))
        self.assertIsNone(lag_illustrasjon(tur(hoydeprofil=())))

    def test_deterministisk(self):  # FR-6, AD-8
        self.assertEqual(lag_illustrasjon(BASIS), lag_illustrasjon(replace(BASIS)))


if __name__ == "__main__":
    unittest.main()
