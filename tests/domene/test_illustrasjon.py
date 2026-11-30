"""Turillustrasjon: punktene for rute og høydeprofil (story 6.1, FR-6, UX-DR12)."""

import json
import math
import re
import unittest
from dataclasses import replace
from pathlib import Path

from domene.illustrasjon import (
    KART_BREDDE,
    KART_TEGNBREDDE,
    KART_TEKSTHOYDE,
    MAKS_PUNKTER,
    PROFIL_BREDDE,
    PROFIL_HOYDE,
    RUTE_BREDDE,
    RUTE_HOYDE,
    _boks,
    lag_illustrasjon,
    lag_sokkart,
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


# --- Kartet på Søk (FR-4, FR-6) ---

KARTFIL = Path(__file__).resolve().parents[2] / "data" / "sokkart.json"
SEKS = (
    ("frognerseteren", "Frognerseteren", 59.97905, 10.67654),
    ("gjettum", "Gjettum", 59.91045, 10.52768),
    ("grorud", "Grorud stasjon", 59.96144, 10.88203),
    ("ostmarksetra", "Østmarksetra", 59.889997, 10.864696),
    ("sognsvann", "Sognsvann", 59.96711, 10.73382),
    ("vettakollen", "Vettakollen stasjon", 59.95969, 10.69587),
)
MINI = {
    "bbox": [10.0, 59.0, 11.0, 60.0],
    "sentrum": [10.5, 59.5],
    "hav": [[[10.0, 59.0], [10.4, 59.0], [10.0, 59.4]]],
    "vann": [[[10.6, 59.6], [10.7, 59.6], [10.7, 59.7], [10.6, 59.6]]],
    "veier": [[[10.0, 59.2], [10.9, 59.9]]],
}


def tall_i(sti: str) -> list[tuple[float, float]]:
    return [tuple(map(float, p.split(","))) for p in re.findall(r"-?\d+\.?\d*,-?\d+\.?\d*", sti)]


def tekstboks(p):
    return _boks(p.tekst_x, p.tekst_y, p.anker, p.navn), KART_TEGNBREDDE, KART_TEKSTHOYDE


class SokkartTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = json.loads(KARTFIL.read_text(encoding="utf-8"))

    def kart(self, startpunkter=SEKS, data=None):
        return lag_sokkart(self.data if data is None else data, startpunkter)

    def test_ett_punkt_per_startpunkt_og_alt_innenfor_viewbox(self):  # FR-4, FR-6
        k = self.kart()
        self.assertEqual(k.bredde, KART_BREDDE)
        self.assertEqual([p.id for p in k.prikker], [s[0] for s in SEKS])
        for p in (*k.prikker, k.sentrum):
            self.assertTrue(0 <= p.x <= k.bredde and 0 <= p.y <= k.hoyde, p)
            boks, _, _ = tekstboks(p)
            self.assertTrue(0 <= boks[0] and boks[2] <= k.bredde, p)
            self.assertTrue(0 <= boks[1] and boks[3] <= k.hoyde, p)
        self.assertEqual(k.sentrum.navn, "Oslo sentrum")

    def test_fast_utsnitt_og_sideforhold_ca_4_til_5(self):  # FR-6
        k = self.kart()
        self.assertEqual(self.kart(SEKS[:2]).hoyde, k.hoyde)
        self.assertEqual(self.kart(()).bredde, k.bredde)
        self.assertAlmostEqual(k.bredde / k.hoyde, 0.8, delta=0.03)

    def test_nord_opp_og_lik_malestokk(self):  # FR-6
        k = lag_sokkart(
            MINI, [("a", "A", 59.5, 10.5), ("b", "B", 59.75, 10.5), ("c", "C", 59.5, 10.75)]
        )
        a, b, c = k.prikker
        self.assertLess(b.y, a.y)  # nord er opp
        self.assertEqual(a.x, b.x)
        dx, dy = c.x - a.x, a.y - b.y
        # 0,25 grader lengde er cos(59,5 grader) ganger så langt som 0,25 grader bredde.
        self.assertAlmostEqual(dx / dy, math.cos(math.radians(59.5)), delta=0.01)

    def test_navn_overlapper_ikke_hverandre_eller_prikker(self):  # FR-4
        k = self.kart()
        punkter = (k.sentrum, *k.prikker)
        bokser = [tekstboks(p)[0] for p in punkter]
        for i, a in enumerate(bokser):
            for b in bokser[i + 1 :]:
                self.assertFalse(a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3])
            for p in punkter:
                r = 6
                self.assertFalse(
                    a[0] < p.x + r and p.x - r < a[2] and a[1] < p.y + r and p.y - r < a[3]
                )

    def test_deterministisk(self):  # FR-6
        self.assertEqual(self.kart(), self.kart(tuple(reversed(SEKS))))

    def test_stier_er_tegnet_fra_kartdata(self):  # FR-6
        k = lag_sokkart(MINI, [])
        (vei,) = k.veier
        (x0, y0), (x1, y1) = tall_i(vei)
        self.assertEqual((x0, x1 > x0, y1 < y0), (0.0, True, True))
        self.assertTrue(k.hav[0].endswith("Z") and k.vann[0].endswith("Z"))

    def test_startpunkt_utenfor_utsnittet_utelates(self):  # FR-6
        k = self.kart(SEKS + (("bergen", "Bergen", 60.39, 5.32),))
        self.assertEqual(len(k.prikker), 6)

    def test_nytt_startpunkt_gir_ny_prikk(self):  # FR-4
        k = self.kart(SEKS + (("nytt", "Nytt sted", 59.85, 10.6),))
        self.assertEqual(len(k.prikker), 7)

    def test_tomme_flater_gir_none(self):  # FR-6
        self.assertIsNone(lag_sokkart({**MINI, "hav": [], "vann": [], "veier": []}, SEKS))
        self.assertIsNone(
            lag_sokkart({**MINI, "hav": [[]], "vann": [[[10.1, 59.1]]], "veier": []}, SEKS)
        )

    def test_linjer_med_under_to_punkter_hoppes_over(self):  # FR-6
        k = lag_sokkart({**MINI, "veier": [[[10.2, 59.2]], [], [[10.0, 59.2], [10.9, 59.9]]]}, [])
        self.assertEqual(len(k.veier), 1)
        for sti in (*k.hav, *k.vann, *k.veier):
            self.assertIn(" L", sti)

    def test_ugyldige_startpunkter_hoppes_over_uten_feil(self):  # FR-4
        ugyldige = (
            ("a", "A", None, 10.5),
            ("b", "B", "x", 10.5),
            ("c", "C", float("nan"), 10.5),
            ("d", "D", 59.5),
            None,
            ("e", "E", 59.5, [1]),
        )
        k = lag_sokkart(MINI, [*ugyldige, ("ok", "Ok", "59.4", "10.4")])
        self.assertEqual([p.id for p in k.prikker], ["ok"])

    def test_sentrumsfirkanten_er_beregnet_i_domenet(self):  # FR-6
        k = lag_sokkart(MINI, [])
        self.assertEqual(
            (k.rect_x, k.rect_y), (round(k.sentrum.x - 5, 1), round(k.sentrum.y - 5, 1))
        )

    def test_ugyldige_kartdata_gir_none(self):  # FR-6
        for ugyldig in (
            None,
            {},
            [],
            "x",
            {**MINI, "bbox": [1, 2]},
            {**MINI, "hav": [[["a", 1]]]},
            {**MINI, "bbox": [11.0, 59.0, 10.0, 60.0]},
            {**MINI, "bbox": [10, 59, 10, 59]},
        ):
            with self.subTest(ugyldig=ugyldig):
                self.assertIsNone(lag_sokkart(ugyldig, SEKS))


class EkteDataTest(unittest.TestCase):
    """De ekte startpunktene i `data/turer.geojson` mot den ekte `data/sokkart.json`."""

    def test_alle_seks_med_innenfor_viewbox_og_uten_navneoverlapp(self):  # FR-4, FR-6
        turer = json.loads((KARTFIL.parent / "turer.geojson").read_text(encoding="utf-8"))
        funnet = {}
        for f in turer["features"]:
            p = f["properties"]
            funnet[p["startpunkt_id"]] = (
                p["startpunkt_id"],
                p["startpunkt_navn"],
                p["startpunkt_lat"],
                p["startpunkt_lon"],
            )
        self.assertGreaterEqual(len(funnet), 6)  # 7 med Lutvann (story 6.2)
        kart = json.loads(KARTFIL.read_text(encoding="utf-8"))
        k = lag_sokkart(kart, funnet.values())
        self.assertEqual(sorted(p.id for p in k.prikker), sorted(funnet))
        punkter = (k.sentrum, *k.prikker)
        bokser = [tekstboks(p)[0] for p in punkter]
        for i, a in enumerate(bokser):
            self.assertTrue(0 <= a[0] and a[2] <= k.bredde and 0 <= a[1] and a[3] <= k.hoyde)
            for b in bokser[i + 1 :]:
                self.assertFalse(a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3])
        for p in punkter:
            self.assertTrue(0 <= p.x <= k.bredde and 0 <= p.y <= k.hoyde)


if __name__ == "__main__":
    unittest.main()
