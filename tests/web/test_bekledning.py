"""Bekledningstips på Turforslag (FR-9, FR-10, FR-17, NFR-7). MET byttes med lagrede svar."""

import re
from datetime import date, datetime
from unittest import mock
from zoneinfo import ZoneInfo

import httpx2
from django.test import TestCase, override_settings

from tests.tjenester.falsk_met import UA, FalskMet, les, ok
from tests.web.testturer import lagre_testturer
from tjenester import met
from tjenester.models import Vaerbuffer
from turforslag.models import Bruker, Registrering, Tur

UTC = ZoneInfo("UTC")
I_DAG = date(2026, 12, 1)  # tirsdag; samme dato som fixturene i tests/fixtures/met/
NA = datetime(2026, 12, 1, 8, 0, tzinfo=UTC)  # 09.00 i Oslo
KREDITERING = "Data fra MET Norge"
GRUNNLAG = "Etter værvarselet for startpunktet kl. 10–16."
NEDBOR = "Fare for nedbør – husk regntøy"
KALDT = "Kaldt – ta med lue, votter og et varmt mellomlag"
SKO = "Gode sko og litt mat og drikke"


class BekledningTestBase(TestCase):
    """Dato og klokke er faste, og `hent_varsel` bruker en falsk transport som teller kallene."""

    met: FalskMet
    na = NA

    @classmethod
    def setUpTestData(cls):
        lagre_testturer()

    def bruk_met(self, *svar):
        self.met = FalskMet(*svar)
        self.addCleanup(mock.patch.stopall)
        mock.patch("django.utils.timezone.localdate", return_value=I_DAG).start()
        mock.patch("turforslag.bekledning.timezone.now", side_effect=lambda: self.na).start()
        mock.patch(
            "turforslag.bekledning.hent_varsel",
            side_effect=lambda *a, **k: met.hent_varsel(*a, klient=self.met.klient(), na=self.na),
        ).start()

    def sok(self, varighet="180", dato="2026-12-01", turtype="", startpunkt=""):
        data = {"varighet": varighet, "dato": dato, "turtype": turtype, "startpunkt": startpunkt}
        svar = self.client.post("/", data)
        self.assertEqual(svar.status_code, 302)
        return svar["Location"]

    def side(self, adresse, fragment=False):
        headers = {"X-Fragment": "1"} if fragment else {}
        svar = self.client.get(adresse, headers=headers)
        self.assertEqual(svar.status_code, 200)
        return svar.content.decode()

    def seksjon(self, html):
        funn = re.search(r'<section class="bekledningstips".*?</section>', html, re.S)
        return funn.group(0) if funn else ""


@override_settings(MET_USER_AGENT=UA, MET_VENTETID_ETTER_FEIL_S=60)
class TipsTest(BekledningTestBase):
    def test_tips_vises_med_overskrift_grunnlag_og_liste(self):  # FR-9
        self.bruk_met(ok())
        html = self.side(self.sok())
        seksjon = self.seksjon(html)
        self.assertIn(">Bekledningstips for tirsdag</h2>", seksjon)
        self.assertIn(GRUNNLAG, seksjon)
        # Fixturen: laveste 3,8 °C kl. 10–16, 0,6 mm nedbør kl. 10–15, vind 4 m/s.
        self.assertEqual(re.findall(r"<li>(.*?)</li>", seksjon), [NEDBOR, KALDT, SKO])

    def test_seksjonen_star_etter_forklaringspanelet_og_for_knappene(self):  # FR-9, UX-DR12
        self.bruk_met(ok())
        html = self.side(self.sok())
        panel = html.index('class="forklaringspanel"')
        tips = html.index('class="bekledningstips"')
        knapper = html.index('class="forslag-handlinger"')
        self.assertLess(panel, tips)
        self.assertLess(tips, knapper)

    def test_prikkene_kommer_fra_css_uten_style(self):  # AR-17
        self.bruk_met(ok())
        seksjon = self.seksjon(self.side(self.sok()))
        self.assertNotIn("style=", seksjon)
        self.assertIn('class="bekledningsliste', seksjon)
        self.assertIn('<p class="caption">', seksjon)
        self.assertIn('rel="noopener"', seksjon)

    def test_kreditering_er_en_lenke_rett_etter_grunnlaget_og_star_en_gang(self):  # NFR-7
        self.bruk_met(ok())
        html = self.side(self.sok())
        self.assertEqual(html.count(KREDITERING), 1)
        seksjon = self.seksjon(html)
        self.assertRegex(
            seksjon, re.escape(GRUNNLAG) + r' <a href="https://www\.met\.no/"[^>]*>' + KREDITERING
        )
        self.assertIn("Kartverket", html)  # kartkrediteringen er uendret

    def test_fragmentet_har_seksjonen(self):  # FR-9, UX-DR24
        self.bruk_met(ok())
        adresse = self.sok()
        fragment = self.side(adresse, fragment=True)
        self.assertIn(">Bekledningstips for tirsdag</h2>", fragment)
        self.assertEqual(fragment.count(KREDITERING), 1)

    def test_ny_innlasting_for_expires_gir_samme_tips_uten_nytt_kall(self):  # FR-9, FR-7
        self.bruk_met(ok())
        adresse = self.sok()
        forste = self.seksjon(self.side(adresse))
        andre = self.seksjon(self.side(adresse))
        self.assertEqual(forste, andre)
        self.assertEqual(self.met.antall, 1)

    def test_nytt_forslag_gir_tips_i_fragment_og_vanlig_side(self):  # FR-9, UX-DR24
        self.bruk_met(ok())
        adresse = self.sok(varighet="300")
        tur_id = re.search(r'name="tur" value="([^"]+)"', self.side(adresse)).group(1)
        for fragment in (False, True):
            with self.subTest(fragment=fragment):
                headers = {"X-Fragment": "1"} if fragment else {}
                svar = self.client.post(adresse + "nytt/", {"tur": tur_id}, headers=headers)
                self.assertEqual(svar.status_code, 302)
                html = self.side(svar["Location"], fragment=fragment)
                self.assertIn(">Bekledningstips for tirsdag</h2>", html)
                self.assertEqual(html.count(KREDITERING), 1)
                tur_id = re.search(r'name="tur" value="([^"]+)"', html).group(1)

    def test_nytt_forslag_henter_for_startpunktet_til_den_nye_turen(self):  # FR-9
        self.bruk_met(ok())
        adresse = self.sok(varighet="300")
        vist = [re.search(r'name="tur" value="([^"]+)"', self.side(adresse)).group(1)]
        svar = self.client.post(adresse + "nytt/", {"tur": vist[0]})
        vist.append(re.search(r'name="tur" value="([^"]+)"', self.side(svar["Location"])).group(1))
        hoyder = {Tur.objects.get(id=tur_id).startpunkt.hoyde_m for tur_id in vist}
        kalt = {int(f.url.params["altitude"]) for f in self.met.foresporsler}
        self.assertEqual(kalt, hoyder)

    def test_koordinat_og_hoyde_kommer_fra_turens_startpunkt(self):  # FR-9
        self.bruk_met(ok())
        self.side(self.sok(startpunkt="brate"))
        url = self.met.foresporsler[0].url
        self.assertEqual(
            (url.params["lat"], url.params["lon"], url.params["altitude"]),
            ("59.9500", "10.7000", "200"),
        )

    def test_topptur_erstattet_far_ogsa_tips(self):  # FR-9
        self.bruk_met(ok())
        html = self.side(self.sok(turtype="topptur", varighet="150"))
        self.assertIn("Utsikt i stedet for topptur", html)  # turen er TOPPTUR_ERSTATTET
        self.assertIn("Bekledningstips for tirsdag", html)


@override_settings(MET_USER_AGENT=UA, MET_VENTETID_ETTER_FEIL_S=60)
class UtenVarselTest(BekledningTestBase):
    def melding(self, html):
        seksjon = self.seksjon(html)
        self.assertIn('role="status"', seksjon)
        self.assertNotIn("data-fokus", seksjon)
        self.assertNotIn("<li>", seksjon)
        self.assertNotIn(GRUNNLAG, seksjon)
        self.assertNotIn(KREDITERING, html)
        return seksjon

    def test_for_langt_frem_gir_melding_uten_kall(self):  # FR-10
        self.bruk_met(ok())
        html = self.side(self.sok(dato="2026-12-12"))  # 11 dager frem
        seksjon = self.melding(html)
        self.assertIn(">Bekledningstips for lørdag</h2>", seksjon)
        self.assertIn(
            "Jeg har ikke værvarsel for lørdag 12. desember ennå, så jeg kan ikke gi "
            "bekledningstips. Varselet kommer omtrent 9–10 dager før.",
            seksjon,
        )
        self.assertEqual(self.met.antall, 0)
        self.assertIn("<h1", html)

    def test_met_uten_verdier_for_datoen_gir_samme_melding(self):  # FR-10
        self.bruk_met(ok())
        html = self.side(self.sok(dato="2026-12-10"))  # innenfor 10 dager, men ikke i serien
        seksjon = self.melding(html)
        self.assertIn("Jeg har ikke værvarsel for torsdag 10. desember ennå", seksjon)
        self.assertEqual(self.met.antall, 1)

    def test_met_som_ikke_svarer_gir_melding_og_resten_av_forslaget(self):  # FR-10
        feil = (
            httpx2.Response(500, content=les("500.json")),
            httpx2.Response(429, content=les("429.json")),
            httpx2.ReadTimeout("for sent"),
            httpx2.Response(200, content=les("ugyldig.json")),
        )
        for svar in feil:
            with self.subTest(svar=repr(svar)[:40]):
                Vaerbuffer.objects.all().delete()
                self.client.cookies.clear()
                self.bruk_met(svar)
                html = self.side(self.sok())
                seksjon = self.melding(html)
                self.assertIn(
                    "Jeg får ikke hentet værvarselet akkurat nå, så jeg kan ikke gi "
                    "bekledningstips.",
                    seksjon,
                )
                self.assertIn("<h1", html)
                self.assertIn("Begrunnelse", html)
                self.assertIn("forslag-handlinger", html)
                mock.patch.stopall()

    @override_settings(MET_USER_AGENT="")
    def test_uten_user_agent_gir_melding_uten_kall(self):  # FR-10
        self.bruk_met(ok())
        html = self.side(self.sok())
        self.melding(html)
        self.assertEqual(self.met.antall, 0)


@override_settings(MET_USER_AGENT=UA, MET_VENTETID_ETTER_FEIL_S=60)
class SkalIkkeViseTest(BekledningTestBase):
    def test_passert_i_dag_etter_16_gir_ingen_seksjon_og_ingen_kall(self):  # FR-9
        self.bruk_met(ok())
        self.na = datetime(2026, 12, 1, 15, 0, tzinfo=UTC)  # 16.00 i Oslo
        html = self.side(self.sok())
        self.assertNotIn("Bekledningstips", html)
        self.assertNotIn("bekledningstips", html)
        self.assertNotIn(KREDITERING, html)
        self.assertEqual(self.met.antall, 0)
        self.assertIn("forslag-handlinger", html)

    def test_lagret_sok_med_passert_dato_gir_ingen_seksjon(self):  # FR-9
        self.bruk_met(ok())
        adresse = self.sok()
        self.na = datetime(2026, 12, 2, 8, 0, tzinfo=UTC)  # dagen etter
        html = self.side(adresse)
        self.assertNotIn("Bekledningstips", html)
        self.assertEqual(self.met.antall, 0)

    def test_kl_1559_gir_fortsatt_tips(self):  # FR-9
        self.bruk_met(ok())
        self.na = datetime(2026, 12, 1, 14, 59, tzinfo=UTC)  # 15.59 i Oslo
        self.assertIn("Bekledningstips for tirsdag", self.side(self.sok()))

    def test_alle_vist_har_ingen_tips_og_ingen_nye_kall(self):  # UX-DR22
        self.bruk_met(ok())
        adresse = self.sok()  # to turer passer
        vist = re.search(r'name="tur" value="([^"]+)"', self.side(adresse)).group(1)
        for _ in range(2):
            svar = self.client.post(adresse + "nytt/", {"tur": vist})
            html = self.side(svar["Location"])
            vist = (re.search(r'name="tur" value="([^"]+)"', html) or [None, vist])[1]
        self.assertNotIn("Bekledningstips", html)
        self.assertNotIn(KREDITERING, html)
        self.assertLessEqual(self.met.antall, 2)

    def test_tilstandspanel_har_ingen_tips_og_ingen_kall(self):  # UX-DR22
        self.bruk_met(ok())
        html = self.side(self.sok(turtype="topptur", varighet="120"))  # ingen treff
        self.assertNotIn("Bekledningstips", html)
        self.assertNotIn(KREDITERING, html)
        self.assertEqual(self.met.antall, 0)


@override_settings(MET_USER_AGENT=UA, MET_VENTETID_ETTER_FEIL_S=60)
class HistorikkTest(BekledningTestBase):
    def setUp(self):
        self.ola = Bruker.objects.create_user("ola@eksempel.no", "Passord2026!")
        self.client.force_login(self.ola)
        self.registrering = Registrering.objects.create(
            bruker=self.ola,
            tur_id="marka-lang",
            dato=date(2026, 11, 7),
            brukt_tid_min=110,
            vanskelighet="lett",
            fornoydhet=5,
        )

    def adresse(self):
        return f"/historikk/{self.registrering.id}/"

    def test_turforslag_fra_historikken_har_tips_for_i_dag(self):  # FR-17, FR-9
        self.bruk_met(ok())
        html = self.side(self.adresse())
        seksjon = self.seksjon(html)
        self.assertIn(
            ">Bekledningstips for tirsdag</h2>", seksjon
        )  # i dag, ikke registreringsdatoen
        self.assertEqual(re.findall(r"<li>(.*?)</li>", seksjon), [NEDBOR, KALDT, SKO])
        self.assertEqual(html.count(KREDITERING), 1)
        self.assertEqual(self.met.antall, 1)
        self.assertLess(html.index('class="forklaringspanel"'), html.index("bekledningstips"))
        self.assertLess(html.index("bekledningstips"), html.index("forslag-handlinger"))

    def test_tur_over_nivataket_har_ogsa_tips(self):  # FR-17, FR-9
        blaa = Registrering.objects.create(
            bruker=self.ola,
            tur_id="bla-marka",
            dato=date(2026, 11, 8),
            brukt_tid_min=200,
            vanskelighet="moderat",
            fornoydhet=3,
        )
        self.bruk_met(ok())
        html = self.side(f"/historikk/{blaa.id}/")
        self.assertIn("over nivået", html)
        self.assertEqual(html.count(KREDITERING), 1)
        self.assertIn(">Bekledningstips for tirsdag</h2>", html)

    def test_apning_rorer_ikke_soketilstanden_og_kaller_ikke_ki(self):  # FR-7, FR-17
        self.bruk_met(ok())
        with mock.patch("turforslag.sokflyt.hent_ki") as ki:
            self.side(self.adresse())
        ki.assert_not_called()
        self.assertFalse([n for n in self.client.session.keys() if n.startswith("sok")])

    def test_historikk_etter_16_har_ingen_seksjon(self):  # FR-9
        self.bruk_met(ok())
        self.na = datetime(2026, 12, 1, 15, 30, tzinfo=UTC)
        html = self.side(self.adresse())
        self.assertNotIn("Bekledningstips", html)
        self.assertEqual(self.met.antall, 0)

    def test_historikk_uten_varsel_har_melding_og_ingen_kreditering(self):  # FR-10, FR-17
        self.bruk_met(httpx2.Response(500, content=les("500.json")))
        html = self.side(self.adresse())
        self.assertIn("Jeg får ikke hentet værvarselet akkurat nå", html)
        self.assertNotIn(KREDITERING, html)
