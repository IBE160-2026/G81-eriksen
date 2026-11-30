"""Byggeskriptet for kartet på Søk, med falskt Overpass-svar i stedet for nett (FR-4, FR-6)."""

import io
import json
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest import mock

from skript import bygg_sokkart as bygg
from tests.domene.test_bare_standardbibliotek import ikke_standard_importer

ROT = Path(__file__).resolve().parents[2]
W, S, E, N = bygg.BBOX


def geom(*punkter):
    return [{"lon": x, "lat": y} for x, y in punkter]


KYST = {
    "elements": [
        # Kysten går fra vestkanten til sørkanten med land til venstre og hav til høyre.
        {
            "type": "way",
            "geometry": geom((W - 0.1, S + 0.1), (W + 0.1, S + 0.1), (W + 0.1, S - 0.1)),
        },
        # En holme (lukket) tegnes ikke.
        {
            "type": "way",
            "geometry": geom((10.6, 59.9), (10.61, 59.9), (10.61, 59.91), (10.6, 59.9)),
        },
    ]
}
INNSJO = geom((10.6, 59.9), (10.7, 59.9), (10.7, 60.0), (10.6, 60.0), (10.6, 59.9))
LITEN = geom((10.8, 59.9), (10.8005, 59.9), (10.8005, 59.9005), (10.8, 59.9))
VANN = {
    "elements": [
        {"type": "way", "geometry": INNSJO},
        {"type": "way", "geometry": INNSJO},  # samme innsjø to ganger gir én
        {"type": "way", "geometry": LITEN},  # for liten
        {
            "type": "relation",
            "members": [
                {"role": "outer", "geometry": geom((10.5, 59.85), (10.55, 59.85), (10.55, 59.9))},
                {"role": "outer", "geometry": geom((10.55, 59.9), (10.5, 59.85))},
                {"role": "inner", "geometry": geom((10.51, 59.86), (10.52, 59.86), (10.51, 59.86))},
            ],
        },
    ]
}
VEI = [(10.6 + i * 0.001, 59.9 + (0.00001 if i % 2 else 0)) for i in range(200)]
VEIER = {
    "elements": [
        {"type": "way", "geometry": geom(*VEI)},
        {"type": "way", "geometry": geom((E + 0.5, 59.9), (E + 0.2, 59.9))},  # utenfor utsnittet
    ]
}


def falsk_hent(sporring: str) -> bytes:
    svar = KYST if "coastline" in sporring else VANN if "water" in sporring else VEIER
    return json.dumps(svar).encode()


class ByggSokkartTest(unittest.TestCase):
    def test_forenkler_veier_og_runder_koordinater(self):  # FR-6
        kart = bygg.bygg(falsk_hent)
        (vei,) = kart["veier"]
        self.assertEqual(len(vei), 2)  # 200 nesten rette punkter blir to
        for x, y in vei:
            self.assertEqual(x, round(x, bygg.KOORD_DESIMALER))
            self.assertTrue(W <= x <= E and S <= y <= N)

    def test_vann_dedupliseres_og_sma_vann_og_innerringer_utelates(self):  # FR-6
        kart = bygg.bygg(falsk_hent)
        self.assertEqual(len(kart["vann"]), 2)  # innsjøen og relasjonens ytre ring

    def test_hav_lukkes_langs_rammen_og_holmer_utelates(self):  # FR-6
        kart = bygg.bygg(falsk_hent)
        (hav,) = kart["hav"]
        self.assertIn([W, S], hav)  # sørvest-hjørnet er med
        self.assertTrue(all(W <= x <= E and S <= y <= N for x, y in hav))

    def test_deterministisk(self):  # AR-15
        a = json.dumps(bygg.bygg(falsk_hent), sort_keys=True)
        self.assertEqual(a, json.dumps(bygg.bygg(falsk_hent), sort_keys=True))

    def test_ugyldig_svar_gir_norsk_feil(self):  # AR-15
        with self.assertRaisesRegex(bygg.KartFeil, "ikke kunne leses"):
            bygg.bygg(lambda _: b"{}")

    def test_skriv_er_atomisk_og_begrenset_i_storrelse(self):  # AR-15
        with tempfile.TemporaryDirectory() as mappe:
            mappe = Path(mappe)
            n = bygg.skriv(bygg.bygg(falsk_hent), mappe)
            self.assertEqual(n, len((mappe / bygg.UTDATA).read_bytes()))
            self.assertEqual([f.name for f in mappe.iterdir()], [bygg.UTDATA])
            stor = {"veier": [[[i / 1e5, 0.0], [i / 1e5, 1.0]] for i in range(20000)]}
            with self.assertRaisesRegex(bygg.KartFeil, "over grensen"):
                bygg.skriv(stor, mappe)
            self.assertEqual(n, len((mappe / bygg.UTDATA).read_bytes()))

    def test_main_feil_gir_exit_1_og_fila_er_uendret(self):  # AR-15
        with tempfile.TemporaryDirectory() as mappe:
            fil = Path(mappe) / bygg.UTDATA
            fil.write_text("gammel")
            feil = io.StringIO()
            with (
                mock.patch.object(bygg, "DATA", Path(mappe)),
                mock.patch.object(bygg, "hent", side_effect=bygg.KartFeil("Ingen nett.")),
                redirect_stderr(feil),
                redirect_stdout(io.StringIO()),
            ):
                self.assertEqual(bygg.main(), 1)
            self.assertIn("Ingen nett.", feil.getvalue())
            self.assertEqual(fil.read_text(), "gammel")

    def test_avviser_svar_med_remark_eller_uten_elements(self):  # AR-15
        for svar in ({"elements": [], "remark": "runtime error: Query timed out"}, {"remark": "x"}):
            with self.subTest(svar=svar), self.assertRaises(bygg.KartFeil):
                bygg.bygg(lambda _, svar=svar: json.dumps(svar).encode())

    def test_avviser_tomme_hav_vann_eller_veier(self):  # AR-15
        for tom in ("coastline", "water", "highway"):
            with self.subTest(tom=tom):

                def hent(sporring, tom=tom):
                    if tom in sporring:
                        return b'{"elements": []}'
                    return falsk_hent(sporring)

                with self.assertRaisesRegex(bygg.KartFeil, "ingen"):
                    bygg.bygg(hent)

    def test_hopper_over_ways_uten_geometri(self):  # FR-6
        def hent(sporring):
            svar = json.loads(falsk_hent(sporring))
            svar["elements"] += [{"type": "way"}, {"type": "way", "geometry": []}]
            return json.dumps(svar).encode()

        self.assertEqual(bygg.bygg(hent), bygg.bygg(falsk_hent))

    def test_kystlinje_som_ikke_henger_sammen_gir_feil(self):  # FR-6
        brutt = {"elements": [{"type": "way", "geometry": geom((10.6, 59.85), (10.7, 59.85))}]}

        def hent(sporring):
            return json.dumps(brutt).encode() if "coastline" in sporring else falsk_hent(sporring)

        with self.assertRaisesRegex(bygg.KartFeil, "ikke sammenhengende"):
            bygg.bygg(hent)

    def test_hent_sover_ikke_etter_siste_forsok(self):  # AR-15
        with (
            mock.patch.object(bygg.urllib.request, "urlopen", side_effect=OSError("nede")),
            mock.patch.object(bygg.time, "sleep") as sov,
        ):
            with self.assertRaisesRegex(bygg.KartFeil, "Fikk ikke kartdata"):
                bygg.hent("x")
        self.assertEqual(sov.call_count, bygg.FORSOK - 1)

    def test_midlertidig_fil_ryddes_ved_skrivefeil(self):  # AR-15
        with tempfile.TemporaryDirectory() as mappe:
            with (
                mock.patch.object(bygg.os, "replace", side_effect=OSError("full disk")),
                self.assertRaisesRegex(bygg.KartFeil, "Kunne ikke skrive"),
            ):
                bygg.skriv(bygg.bygg(falsk_hent), Path(mappe))
            self.assertEqual(list(Path(mappe).iterdir()), [])

    def test_importerer_bare_standardbiblioteket(self):  # AR-2
        kilde = (ROT / "skript" / "bygg_sokkart.py").read_text(encoding="utf-8")
        self.assertEqual(ikke_standard_importer(kilde), [])

    def test_den_innsjekkede_kartfila_er_liten_og_har_innholdet(self):  # FR-6
        fil = ROT / "data" / bygg.UTDATA
        self.assertLessEqual(fil.stat().st_size, bygg.MAKS_BYTES)
        kart = json.loads(fil.read_text(encoding="utf-8"))
        self.assertEqual(kart["bbox"], list(bygg.BBOX))
        for nokkel in ("hav", "vann", "veier"):
            self.assertTrue(kart[nokkel], nokkel)
