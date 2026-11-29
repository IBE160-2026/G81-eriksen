"""Bekledningstips og varselplan (FR-9, FR-10, AR-11, NFR-6). Ingen database, nett eller klokke."""

from dataclasses import FrozenInstanceError
from datetime import date, datetime, timedelta
from unittest import TestCase
from zoneinfo import ZoneInfo

from domene.tips import (
    Grunn,
    IngenVarsel,
    Timeverdi,
    Varsel,
    Varselplan,
    lag_bekledningstips,
    timeverdier_for_dag,
    varselplan,
)

OSLO = ZoneInfo("Europe/Oslo")
UTC = ZoneInfo("UTC")

NEDBOR = "Fare for nedbør – husk regntøy"
KALDT = "Kaldt – ta med lue, votter og et varmt mellomlag"
LAG = "Ta med et ekstra lag"
VARMT = "Varmt – ta med drikke og solbeskyttelse"
VIND = "Mye vind – ta med vindtett jakke"
SKO = "Gode sko og litt mat og drikke"


def tv(time_oslo, dato=date(2026, 12, 1), temp=10.0, vind=3.0, nedbor=0.0, minutt=0):
    lokal = datetime(dato.year, dato.month, dato.day, time_oslo, minutt, tzinfo=OSLO)
    return Timeverdi(lokal.astimezone(UTC), temp, vind, nedbor)


def dag(temp_lav=10.0, temp_hoy=12.0, vind=3.0, nedbor=0.0):
    """Tre timer: laveste og høyeste temperatur, største vind og all nedbør i hver sin time."""
    return (
        tv(10, temp=temp_lav, vind=vind, nedbor=nedbor),
        tv(12, temp=temp_hoy),
        tv(14, temp=temp_hoy),
    )


def tips(**kwargs):
    return lag_bekledningstips(dag(**kwargs))


class DataklasserTest(TestCase):
    def test_dataklassene_er_frosne(self):  # FR-9, AR-11
        verdi = tv(10)
        for objekt, felt in (
            (verdi, "temperatur_c"),
            (Varsel((verdi,)), "timeverdier"),
            (IngenVarsel(Grunn.UTILGJENGELIG), "grunn"),
        ):
            with self.subTest(felt=felt), self.assertRaises(FrozenInstanceError):
                setattr(objekt, felt, None)

    def test_varsel_uten_timeverdier_gir_valueerror(self):  # FR-9, AR-11
        with self.assertRaises(ValueError):
            Varsel(())

    def test_varsel_beholder_timeverdiene(self):  # FR-9, AR-11
        verdi = tv(10)
        self.assertEqual(Varsel([verdi]).timeverdier, (verdi,))

    def test_ingen_varsel_har_grunn(self):  # FR-9, FR-10, AR-11
        self.assertEqual(IngenVarsel(Grunn.FOR_LANGT_FREM).grunn, Grunn.FOR_LANGT_FREM)
        self.assertEqual({g.name for g in Grunn}, {"FOR_LANGT_FREM", "UTILGJENGELIG"})

    def test_timeverdi_uten_tidssone_gir_valueerror(self):  # FR-9, AR-11
        with self.assertRaises(ValueError):
            Timeverdi(datetime(2026, 12, 1, 10), 5.0, 2.0, None)

    def test_nedbor_kan_vaere_tom(self):  # FR-9, AR-11
        verdi = Timeverdi(datetime(2026, 12, 1, 10, tzinfo=UTC), 5.0, 2.0)
        self.assertIsNone(verdi.nedbor_mm)


class TimeverdierForDagTest(TestCase):
    def utc_timer(self, dato, fra, til):
        """Hele UTC-timer fra `fra` til og med `til` på datoen."""
        return tuple(
            Timeverdi(datetime(dato.year, dato.month, dato.day, h, tzinfo=UTC), 5.0, 2.0, 0.0)
            for h in range(fra, til + 1)
        )

    def timer(self, dato, serie):
        return [v.tidspunkt.hour for v in timeverdier_for_dag(serie, dato)]

    def test_vinter_09_til_15_utc_er_med(self):  # FR-9, AR-11
        dato = date(2026, 12, 1)
        serie = self.utc_timer(dato, 0, 23)
        self.assertEqual(self.timer(dato, serie), [9, 10, 11, 12, 13, 14, 15])

    def test_vinter_16_utc_er_ikke_med(self):  # FR-9
        dato = date(2026, 12, 1)
        self.assertNotIn(16, self.timer(dato, self.utc_timer(dato, 0, 23)))

    def test_sommer_08_til_14_utc_er_med(self):  # FR-9, AR-11
        dato = date(2026, 7, 1)
        serie = self.utc_timer(dato, 0, 23)
        self.assertEqual(self.timer(dato, serie), [8, 9, 10, 11, 12, 13, 14])

    def test_overgang_til_sommertid_28_mars_2027(self):  # FR-9
        dato = date(2027, 3, 28)
        serie = self.utc_timer(dato, 0, 23)
        # Sommertid fra kl. 02 (+02:00): 10.00–16.00 Oslo er 08–14 UTC.
        self.assertEqual(self.timer(dato, serie), [8, 9, 10, 11, 12, 13, 14])

    def test_overgang_til_vintertid_31_oktober_2027(self):  # FR-9
        dato = date(2027, 10, 31)
        serie = self.utc_timer(dato, 0, 23)
        # Vintertid fra kl. 03 (+01:00): 10.00–16.00 Oslo er 09–15 UTC.
        self.assertEqual(self.timer(dato, serie), [9, 10, 11, 12, 13, 14, 15])

    def test_dagen_foer_og_etter_er_ikke_med(self):  # FR-9
        serie = (tv(12, dato=date(2026, 11, 30)), tv(12, dato=date(2026, 12, 2)))
        self.assertEqual(timeverdier_for_dag(serie, date(2026, 12, 1)), ())

    def test_halv_time_etter_16_er_ikke_med(self):  # FR-9
        serie = (tv(16), tv(16, minutt=30))
        self.assertEqual(len(timeverdier_for_dag(serie, date(2026, 12, 1))), 1)

    def test_ingen_tidspunkt_i_tidsrommet_gir_tom_tuple(self):  # FR-9
        serie = (tv(8), tv(20))
        self.assertEqual(timeverdier_for_dag(serie, date(2026, 12, 1)), ())
        self.assertEqual(timeverdier_for_dag((), date(2026, 12, 1)), ())


class NedborTest(TestCase):
    def test_04_mm_gir_ikke_regntoy(self):  # FR-9
        self.assertNotIn(NEDBOR, tips(nedbor=0.4))

    def test_05_mm_gir_regntoy(self):  # FR-9
        self.assertEqual(tips(nedbor=0.5)[0], NEDBOR)

    def test_nedbor_summeres_for_10_til_15(self):  # FR-9
        serie = (tv(10, nedbor=0.2), tv(12, nedbor=0.2), tv(15, nedbor=0.1))
        self.assertIn(NEDBOR, lag_bekledningstips(serie))

    def test_perioden_som_starter_16_teller_ikke(self):  # FR-9
        serie = (tv(10), tv(15, nedbor=0.0), tv(16, nedbor=5.0))
        self.assertNotIn(NEDBOR, lag_bekledningstips(serie))

    def test_manglende_nedbor_teller_som_null(self):  # FR-9
        serie = (
            Timeverdi(tv(10).tidspunkt, 10.0, 3.0, None),
            Timeverdi(tv(12).tidspunkt, 10.0, 3.0, 0.5),
        )
        self.assertIn(NEDBOR, lag_bekledningstips(serie))
        alle_tomme = (Timeverdi(tv(10).tidspunkt, 10.0, 3.0, None),)
        self.assertNotIn(NEDBOR, lag_bekledningstips(alle_tomme))


class TemperaturTest(TestCase):
    def test_49_gir_kaldt(self):  # FR-9
        self.assertIn(KALDT, tips(temp_lav=4.9))
        self.assertNotIn(LAG, tips(temp_lav=4.9))

    def test_5_og_15_gir_ekstra_lag(self):  # FR-9
        for temp in (5.0, 15.0):
            with self.subTest(temp=temp):
                self.assertIn(LAG, tips(temp_lav=temp))
                self.assertNotIn(KALDT, tips(temp_lav=temp))

    def test_151_gir_ingen_av_dem(self):  # FR-9
        resultat = tips(temp_lav=15.1, temp_hoy=16.0)
        self.assertNotIn(KALDT, resultat)
        self.assertNotIn(LAG, resultat)

    def test_20_gir_ikke_varmt_og_201_gir_det(self):  # FR-9
        self.assertNotIn(VARMT, tips(temp_lav=16.0, temp_hoy=20.0))
        self.assertIn(VARMT, tips(temp_lav=16.0, temp_hoy=20.1))


class VindTest(TestCase):
    def test_79_gir_ikke_vindtips_og_8_gir_det(self):  # FR-9
        self.assertNotIn(VIND, tips(vind=7.9))
        self.assertIn(VIND, tips(vind=8.0))


class KombinasjonTest(TestCase):
    def test_fem_tips_samtidig_i_riktig_rekkefolge(self):  # FR-9
        resultat = lag_bekledningstips(
            (tv(10, temp=3.0, vind=9.0, nedbor=2.0), tv(13, temp=21.0), tv(15))
        )
        self.assertEqual(resultat, (NEDBOR, KALDT, VARMT, VIND, SKO))

    def test_rolig_dag_gir_bare_sko(self):  # FR-9
        resultat = lag_bekledningstips(
            (tv(10, temp=16.0, vind=3.0, nedbor=0.0), tv(13, temp=19.0, vind=3.0))
        )
        self.assertEqual(resultat, (SKO,))

    def test_kaldt_og_ekstra_lag_vises_aldri_sammen(self):  # FR-9
        for lav in (-10.0, 0.0, 4.9, 5.0, 10.0, 15.0, 15.1, 30.0):
            with self.subTest(lav=lav):
                resultat = tips(temp_lav=lav, temp_hoy=max(lav, 12.0))
                self.assertFalse(KALDT in resultat and LAG in resultat)

    def test_tom_tuple_gir_valueerror(self):  # FR-9
        with self.assertRaises(ValueError):
            lag_bekledningstips(())


class Klokka16Test(TestCase):
    def test_temperatur_og_vind_kl_16_teller_med(self):  # FR-9
        serie = (tv(10, temp=16.0), tv(16, temp=3.0, vind=9.0))
        resultat = lag_bekledningstips(serie)
        self.assertIn(KALDT, resultat)
        self.assertIn(VIND, resultat)


class VarselplanTest(TestCase):
    def na(self, time, minutt=0, dato=date(2026, 12, 1)):
        return datetime(dato.year, dato.month, dato.day, time, minutt, tzinfo=OSLO)

    def test_i_dag_1559_gir_hent(self):  # FR-9
        self.assertEqual(varselplan(date(2026, 12, 1), self.na(15, 59)), Varselplan.HENT)

    def test_i_dag_1600_gir_passert(self):  # FR-9
        self.assertEqual(varselplan(date(2026, 12, 1), self.na(16)), Varselplan.PASSERT)

    def test_i_gar_gir_passert(self):  # FR-9
        self.assertEqual(varselplan(date(2026, 11, 30), self.na(9)), Varselplan.PASSERT)

    def test_i_dag_pluss_10_gir_hent(self):  # FR-10
        dato = date(2026, 12, 1) + timedelta(days=10)
        self.assertEqual(varselplan(dato, self.na(12)), Varselplan.HENT)

    def test_i_dag_pluss_11_gir_for_langt_frem(self):  # FR-10
        dato = date(2026, 12, 1) + timedelta(days=11)
        self.assertEqual(varselplan(dato, self.na(12)), Varselplan.FOR_LANGT_FREM)

    def test_na_i_utc_regnes_om_til_oslo(self):  # FR-9
        # 23.30 UTC 1. desember er 00.30 Oslo 2. desember.
        na = datetime(2026, 12, 1, 23, 30, tzinfo=UTC)
        self.assertEqual(varselplan(date(2026, 12, 1), na), Varselplan.PASSERT)
        self.assertEqual(varselplan(date(2026, 12, 2), na), Varselplan.HENT)

    def test_na_uten_tidssone_gir_valueerror(self):  # FR-9
        with self.assertRaises(ValueError):
            varselplan(date(2026, 12, 1), datetime(2026, 12, 1, 12))
