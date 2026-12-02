"""Grunnoppsett: tokens, stilark, Toppmeny, knapper, fokusring og Melding.

UX-DR1–5, UX-DR21, UX-DR33, NFR-3, NFR-4, AR-18.
"""

import re
from html.parser import HTMLParser
from pathlib import Path

from django.test import Client, SimpleTestCase, TestCase, override_settings

from skript import mal_kartfarger as kartfarger

ROT = Path(__file__).resolve().parents[2]
STATIC = ROT / "turforslag" / "static"
TOKENS_CSS = STATIC / "css" / "tokens.css"
SIDE_CSS = STATIC / "css" / "side.css"
FORBEDRING_JS = STATIC / "forbedring.js"
KART_JS = STATIC / "kart.js"
# Leaflet 1.9.4 ligger uendret her (AR-10). Testene for farger og overflow hopper over mappen.
VENDOR = STATIC / "vendor"
LEAFLET = VENDOR / "leaflet"
MALMAPPER = [ROT / "turforslag" / "templates", ROT / "tests" / "web" / "maler"]

# Faste lister over tokens fra DESIGN.md (frontmatter). UX-DR1.
FARGER_MED_DARK = [
    "background",
    "surface",
    "surface-alt",
    "text",
    "text-muted",
    "primary",
    "on-primary",
    "accent",
    "accent-2",
    "accent-soft",
    "header-bg",
    "border",
    "input-border",
    "focus-ring",
    "success",
    "info",
    "warning",
    "error",
    "profile-fill",
    "sun",
    "gradient-1",
    "gradient-2",
    "gradient-3",
    "gradient-4",
]
NIVA_MED_DARK = [
    f"level-{niva}{del_}" for niva in ("gronn", "bla", "rod", "svart") for del_ in ("", "-on")
]
KARTLAG_UTEN_DARK = [
    "map-overlay-surface",
    "map-overlay-text",
    "map-overlay-link",
    "map-marker-start",
    "map-route",
    "map-focus-ring",
]
TYPOGRAFIROLLER = [
    "display",
    "headline-lg",
    "headline-md",
    "headline-sm",
    "brand",
    "body-lg",
    "body-md",
    "label",
    "button",
    "fact-value",
    "eyebrow",
    "caption",
]
TYPOGRAFI = [
    f"{rolle}-{egenskap}"
    for rolle in TYPOGRAFIROLLER
    for egenskap in ("font-family", "font-size", "font-weight", "line-height")
] + ["eyebrow-letter-spacing"]
ROUNDED = [f"rounded-{navn}" for navn in ("sm", "md", "lg", "xl", "full")]
SPACING = [f"spacing-{trinn}" for trinn in range(1, 9)]
LAYOUT = [
    "page-margin",
    "breakpoint-stack",
    "touch-target-min",
    "header-min-height",
    "info-column-max-width",
    "info-column-padding",
    "form-max-width",
    "content-max-width",
    "side-illustration-max-width",
    "map-control-size",
]

# CSS-fargenavn (CSS Color 4). `currentColor` og `transparent` er lov.
NAVNGITTE_FARGER = set(
    """aliceblue antiquewhite aqua aquamarine azure beige bisque black blanchedalmond blue
    blueviolet brown burlywood cadetblue chartreuse chocolate coral cornflowerblue cornsilk
    crimson cyan darkblue darkcyan darkgoldenrod darkgray darkgreen darkgrey darkkhaki
    darkmagenta darkolivegreen darkorange darkorchid darkred darksalmon darkseagreen
    darkslateblue darkslategray darkslategrey darkturquoise darkviolet deeppink deepskyblue
    dimgray dimgrey dodgerblue firebrick floralwhite forestgreen fuchsia gainsboro ghostwhite
    gold goldenrod gray green greenyellow grey honeydew hotpink indianred indigo ivory khaki
    lavender lavenderblush lawngreen lemonchiffon lightblue lightcoral lightcyan
    lightgoldenrodyellow lightgray lightgreen lightgrey lightpink lightsalmon lightseagreen
    lightskyblue lightslategray lightslategrey lightsteelblue lightyellow lime limegreen linen
    magenta maroon mediumaquamarine mediumblue mediumorchid mediumpurple mediumseagreen
    mediumslateblue mediumspringgreen mediumturquoise mediumvioletred midnightblue mintcream
    mistyrose moccasin navajowhite navy oldlace olive olivedrab orange orangered orchid
    palegoldenrod palegreen paleturquoise palevioletred papayawhip peachpuff peru pink plum
    powderblue purple rebeccapurple red rosybrown royalblue saddlebrown salmon sandybrown
    seagreen seashell sienna silver skyblue slateblue slategray slategrey snow springgreen
    steelblue tan teal thistle tomato turquoise violet wheat white whitesmoke yellow
    yellowgreen""".split()
)
HEX = re.compile(r"(?<!&)#[0-9a-fA-F]{3,8}\b")  # ikke HTML-entiteter som &#8211;
FARGEFUNKSJON = re.compile(r"\b(rgba?|hsla?|hwb|lab|lch|oklab|oklch|color)\(", re.IGNORECASE)
SVG_FARGEATTRIBUTT = re.compile(
    r"\s(fill|stroke|stop-color|color|flood-color|lighting-color)\s*=\s*([\"'])(.*?)\2",
    re.IGNORECASE,
)


MORK_MEDIA = "@media (prefers-color-scheme: dark)"


def mork_blokk():
    return deklarasjoner_for(TOKENS_CSS.read_text(encoding="utf-8"), ":root", MORK_MEDIA)


def uten_kommentarer(css):
    return re.sub(r"/\*.*?\*/", "", css, flags=re.DOTALL)


def regler(css):
    """Enkel CSS-leser: liste over (media, selektorer, deklarasjoner). Tåler ett nivå @media."""
    resultat = []

    def les_blokk(tekst, media):
        pos = 0
        while True:
            start = tekst.find("{", pos)
            if start == -1:
                return
            hode = tekst[pos:start].strip()
            dybde, slutt = 1, start + 1
            while dybde:
                dybde += {"{": 1, "}": -1}.get(tekst[slutt], 0)
                slutt += 1
            kropp = tekst[start + 1 : slutt - 1]
            if hode.startswith("@media"):
                les_blokk(kropp, hode)
            else:
                deklarasjoner = {}
                for linje in kropp.split(";"):
                    navn, kolon, verdi = linje.partition(":")
                    if kolon:
                        deklarasjoner[navn.strip()] = " ".join(verdi.split())
                selektorer = [s.strip() for s in hode.split(",")]
                resultat.append((media, selektorer, deklarasjoner))
            pos = slutt

    les_blokk(uten_kommentarer(css), None)
    return resultat


def deklarasjoner_for(css, selektor, media=None):
    samlet = {}
    for regel_media, selektorer, deklarasjoner in regler(css):
        if regel_media == media and selektor in selektorer:
            samlet.update(deklarasjoner)
    return samlet


class Tagger(HTMLParser):
    """Samler alle starttagger med attributter, og teksten i Melding-titlene."""

    def __init__(self):
        super().__init__()
        self.tagger = []
        self.meldinger = []
        self._venter_tittel = False

    def handle_starttag(self, tag, attrs):
        attributter = dict(attrs)
        self.tagger.append((tag, attributter))
        klasser = (attributter.get("class") or "").split()
        if tag == "div" and "melding" in klasser:
            self.meldinger.append({"attrs": attributter, "svg": None, "tittel": ""})
        elif tag == "svg" and self.meldinger and self.meldinger[-1]["svg"] is None:
            self.meldinger[-1]["svg"] = attributter
        elif tag == "p" and "melding-tittel" in klasser:
            self._venter_tittel = True

    def handle_data(self, data):
        if self._venter_tittel:
            self.meldinger[-1]["tittel"] += data
            self._venter_tittel = False

    def finn(self, tag, **krav):
        return [
            attrs
            for navn, attrs in self.tagger
            if navn == tag and all(attrs.get(k.replace("_", "-")) == v for k, v in krav.items())
        ]


def les_html(svar):
    tagger = Tagger()
    tagger.feed(svar.content.decode())
    return tagger


class SideTest(TestCase):  # Søk leser startpunktene fra databasen (story 1.9).
    def assert_toppmeny(self, svar):
        tagger = les_html(svar)
        self.assertEqual(len(tagger.finn("header")), 1)
        self.assertEqual(len(tagger.finn("nav", aria_label="Hovedmeny")), 1)
        logo = tagger.finn("a", **{"class": "logo"})
        self.assertEqual(len(logo), 1)
        self.assertEqual(logo[0]["href"], "/")
        stilark = [attrs["href"] for attrs in tagger.finn("link", rel="stylesheet")]
        self.assertEqual(len(stilark), 2)
        self.assertTrue(stilark[0].endswith("css/tokens.css"))
        self.assertTrue(stilark[1].endswith("css/side.css"))
        return tagger

    def test_sok_har_toppmeny_og_aktiv_logo(self):  # UX-DR2, UX-DR3
        svar = self.client.get("/")
        tagger = self.assert_toppmeny(svar)
        logo = tagger.finn("a", **{"class": "logo"})[0]
        self.assertEqual(logo.get("aria-current"), "page")
        self.assertContains(svar, "<main>", count=1)
        self.assertContains(svar, "Your Next Adventure</span>")

    def test_forbedring_lastes_med_defer(self):  # AR-18
        skript = les_html(self.client.get("/")).finn("script")
        self.assertEqual(len(skript), 1)
        self.assertTrue(skript[0]["src"].endswith("forbedring.js"))
        self.assertIn("defer", skript[0])

    def test_404_har_toppmeny_uten_aria_current(self):  # UX-DR3
        svar = self.client.get("/finnes-ikke/")
        self.assertEqual(svar.status_code, 404)
        self.assert_toppmeny(svar)
        self.assertNotContains(svar, "aria-current", status_code=404)

    def test_403_har_toppmeny_uten_aria_current(self):  # UX-DR3
        svar = Client(enforce_csrf_checks=True).post("/")
        self.assertEqual(svar.status_code, 403)
        self.assert_toppmeny(svar)
        self.assertNotContains(svar, "aria-current", status_code=403)

    @override_settings(ROOT_URLCONF="tests.web.urls_feil")
    def test_500_har_toppmeny_uten_aria_current(self):  # UX-DR3
        with self.assertLogs("django.request", "ERROR"):
            svar = Client(raise_request_exception=False).get("/feil/")
        self.assertEqual(svar.status_code, 500)
        self.assert_toppmeny(svar)
        self.assertNotContains(svar, "aria-current", status_code=500)

    def assert_color_scheme_meta(self, svar):
        metaer = les_html(svar).finn("meta", name="color-scheme")
        self.assertEqual(len(metaer), 1)
        self.assertEqual(metaer[0]["content"], "light dark")

    def test_color_scheme_meta_pa_alle_sider(self):  # NFR-9, UX-DR32
        self.assert_color_scheme_meta(self.client.get("/"))
        self.assert_color_scheme_meta(self.client.get("/finnes-ikke/"))
        svar = Client(enforce_csrf_checks=True).post("/")
        self.assertEqual(svar.status_code, 403)
        self.assert_color_scheme_meta(svar)

    @override_settings(ROOT_URLCONF="tests.web.urls_feil")
    def test_color_scheme_meta_pa_500(self):  # NFR-9
        with self.assertLogs("django.request", "ERROR"):
            svar = Client(raise_request_exception=False).get("/feil/")
        self.assertEqual(svar.status_code, 500)
        self.assert_color_scheme_meta(svar)

    def test_basismalen_bruker_ikke_url_oppslag(self):  # 500-siden skal virke uten oppslag
        base = (ROT / "turforslag" / "templates" / "base.html").read_text(encoding="utf-8")
        self.assertNotIn("{% url", base)


@override_settings(ROOT_URLCONF="tests.web.urls_komponenter")
class KomponenterTest(SimpleTestCase):
    def meldinger(self):
        svar = self.client.get("/komponenter/")
        self.assertEqual(svar.status_code, 200)
        return {melding["tittel"]: melding for melding in les_html(svar).meldinger}

    def test_knapper(self):  # UX-DR4
        tagger = les_html(self.client.get("/komponenter/"))
        self.assertEqual(len(tagger.finn("button", **{"class": "knapp-primaer"})), 1)
        self.assertEqual(len(tagger.finn("button", **{"class": "knapp-sekundaer"})), 1)
        self.assertEqual(tagger.finn("a", **{"class": "logo"})[0].get("aria-current"), None)

    def test_post_sender_videre(self):  # PRG
        svar = self.client.post("/komponenter/", {"handling": "primaer"})
        self.assertRedirects(svar, "/komponenter/", fetch_redirect_response=False)

    def test_melding_pa_samme_side(self):  # UX-DR21
        meldinger = self.meldinger()
        for type_, rolle in (
            ("Info", "status"),
            ("Advarsel", "alert"),
            ("Feil", "alert"),
            ("Suksess", "status"),
        ):
            with self.subTest(type=type_):
                melding = meldinger[f"{type_} på siden"]
                self.assertEqual(melding["attrs"].get("role"), rolle)
                self.assertIn(f"melding-{type_.lower()}", melding["attrs"]["class"].split())
                self.assertNotIn("tabindex", melding["attrs"])
                self.assertNotIn("data-fokus", melding["attrs"])
                self.assertEqual(melding["svg"].get("aria-hidden"), "true")

    def test_melding_etter_navigering(self):  # UX-DR21
        meldinger = self.meldinger()
        for type_ in ("Info", "Advarsel", "Feil", "Suksess"):
            with self.subTest(type=type_):
                melding = meldinger[f"{type_} etter navigering"]
                self.assertNotIn("role", melding["attrs"])
                self.assertEqual(melding["attrs"].get("tabindex"), "-1")
                self.assertIn("data-fokus", melding["attrs"])
                self.assertEqual(melding["svg"].get("aria-hidden"), "true")

    def test_melding_har_tekst_bare_nar_den_er_gitt(self):  # UX-DR21
        svar = self.client.get("/komponenter/")
        self.assertContains(svar, '<p class="melding-tekst">Brødtekst til feil.</p>', html=True)
        self.assertContains(svar, 'class="melding-tekst"', count=3)


class TokensTest(SimpleTestCase):
    def setUp(self):
        self.tokens = deklarasjoner_for(TOKENS_CSS.read_text(encoding="utf-8"), ":root")

    def test_tokens_css_har_bare_root_og_en_mork_blokk(self):  # UX-DR1, NFR-9
        alle = regler(TOKENS_CSS.read_text(encoding="utf-8"))
        self.assertEqual(
            [(media, selektorer) for media, selektorer, _ in alle],
            [(None, [":root"]), (MORK_MEDIA, [":root"])],
        )

    def test_color_scheme_er_satt_i_root(self):  # NFR-9
        self.assertEqual(self.tokens["color-scheme"], "light dark")

    def test_hvert_dark_par_er_koblet_i_den_morke_blokken(self):  # NFR-9, UX-DR32
        mork = mork_blokk()
        navn = FARGER_MED_DARK + NIVA_MED_DARK
        for token in navn:
            with self.subTest(token=token):
                self.assertEqual(mork[f"--{token}"], f"var(--{token}-dark)")
        self.assertEqual(sorted(mork), sorted(f"--{token}" for token in navn))
        # Hvert -dark-token i :root er koblet, ingen -dark-token mangler en kobling.
        dark = {k[: -len("-dark")] for k in self.tokens if k.endswith("-dark")}
        self.assertEqual(dark, set(mork))

    def test_ingen_kartlag_er_koblet_i_den_morke_blokken(self):  # NFR-9, DESIGN.md › Kartlag
        mork = mork_blokk()
        for token in KARTLAG_UTEN_DARK:
            with self.subTest(token=token):
                self.assertNotIn(f"--{token}", mork)
        self.assertFalse([k for k in mork if k.startswith("--map-")])

    def test_mork_kontrast_mot_design_md(self):  # NFR-9, DESIGN.md › Kontrastmål (kolonnen Mørk)
        verdi = {}
        for token in FARGER_MED_DARK + NIVA_MED_DARK:
            verdi[token] = kartfarger.hex_til_rgb(self.tokens[f"--{token}-dark"].upper())

        def k(a, b):
            return kartfarger.kontrast(verdi[a], verdi[b])

        for flate in ("surface", "background"):
            self.assertGreaterEqual(k("text", flate), 4.5)
        for flate in ("surface", "background", "surface-alt"):
            self.assertGreaterEqual(k("text-muted", flate), 4.5)
            self.assertGreaterEqual(k("primary", flate), 4.5)
            self.assertGreaterEqual(k("focus-ring", flate), 3.0)
            self.assertGreaterEqual(k("input-border", flate), 3.0)
        self.assertGreaterEqual(k("on-primary", "primary"), 4.5)
        # primary er tekst på surface-alt i lys og mørk, men i mørk er on-primary på primary lyst.
        self.assertGreaterEqual(k("text", "accent-soft"), 4.5)
        self.assertGreaterEqual(k("text", "header-bg"), 4.5)  # toppmenyen
        self.assertGreaterEqual(k("text", "surface-alt"), 4.5)
        for farge in ("success", "info", "warning", "error"):
            for flate in ("surface", "background"):  # DESIGN.md lover bare surface
                with self.subTest(farge=farge, flate=flate):
                    self.assertGreaterEqual(k(farge, flate), 4.5)
        self.assertGreaterEqual(k("primary", "profile-fill"), 3.0)
        for niva in ("gronn", "bla", "rod", "svart"):
            self.assertGreaterEqual(k(f"level-{niva}-on", f"level-{niva}"), 4.5)
        # Svart ligger nesten i flatens tone og får innkant i text-muted (DESIGN.md › Kontrastmål).
        self.assertGreaterEqual(k("text-muted", "level-svart"), 4.5)
        # Tabellverdiene i DESIGN.md (avrundet).
        self.assertEqual(round(k("text", "surface"), 1), 13.4)
        self.assertEqual(round(k("text-muted", "background"), 1), 8.2)
        self.assertEqual(round(k("focus-ring", "surface"), 1), 9.1)

    def test_alle_tokens_finnes(self):  # UX-DR1
        for navn in TYPOGRAFI + ROUNDED + SPACING + LAYOUT + KARTLAG_UTEN_DARK:
            with self.subTest(token=navn):
                self.assertIn(f"--{navn}", self.tokens)

    def test_farger_og_turniva_har_dark_par(self):  # UX-DR1
        for navn in FARGER_MED_DARK + NIVA_MED_DARK:
            with self.subTest(token=navn):
                self.assertIn(f"--{navn}", self.tokens)
                self.assertIn(f"--{navn}-dark", self.tokens)

    def test_kartlag_har_ikke_dark_par(self):  # UX-DR1, DESIGN.md › Kartlag
        for navn in KARTLAG_UTEN_DARK:
            with self.subTest(token=navn):
                self.assertNotIn(f"--{navn}-dark", self.tokens)

    def test_utvalgte_verdier(self):  # UX-DR1
        self.assertEqual(self.tokens["--focus-ring"].lower(), "#b0624a")
        self.assertEqual(self.tokens["--touch-target-min"], "44px")
        self.assertEqual(self.tokens["--rounded-md"], "8px")
        self.assertEqual(self.tokens["--page-margin"], "clamp(16px, 5vw, 64px)")


class StilarkTest(SimpleTestCase):
    def setUp(self):
        self.css = SIDE_CSS.read_text(encoding="utf-8")

    def test_ingen_fargeverdier_utenfor_tokens_css(self):  # UX-DR1
        css_filer = egne_css_filer()
        self.assertIn(SIDE_CSS, css_filer)
        for fil in css_filer:
            tekst = uten_kommentarer(fil.read_text(encoding="utf-8"))
            with self.subTest(fil=fil.name):
                self.assertIsNone(HEX.search(tekst))
                self.assertIsNone(FARGEFUNKSJON.search(tekst))
                for _, _, deklarasjoner in regler(tekst):
                    for verdi in deklarasjoner.values():
                        ord_ = re.findall(
                            r"(?<![\w-])[a-z]+(?![\w-])", re.sub(r"var\([^)]*\)", "", verdi.lower())
                        )
                        self.assertFalse(NAVNGITTE_FARGER & set(ord_), verdi)

    def test_ingen_fargeverdier_i_malene(self):  # UX-DR1
        maler = [mal for mappe in MALMAPPER for mal in sorted(mappe.rglob("*.html"))]
        self.assertTrue(maler)
        for mal in maler:
            tekst = mal.read_text(encoding="utf-8")
            with self.subTest(mal=mal.name):
                self.assertIsNone(HEX.search(tekst))
                self.assertIsNone(FARGEFUNKSJON.search(tekst))
                for _, _, verdi in SVG_FARGEATTRIBUTT.findall(tekst):
                    self.assertRegex(verdi, r"^(currentColor|none|url\(#[\w-]+\))$")

    def test_fokusring(self):  # UX-DR5
        fokus = deklarasjoner_for(self.css, ":focus-visible")
        self.assertEqual(fokus["outline"], "3px solid var(--focus-ring)")
        self.assertEqual(fokus["outline-offset"], "2px")

    def test_fokusringen_fjernes_aldri(self):  # UX-DR5
        for _, selektorer, deklarasjoner in regler(self.css):
            with self.subTest(selektorer=selektorer):
                for navn in ("outline", "outline-style", "outline-width"):
                    verdi = deklarasjoner.get(navn, "").replace("!important", "").strip()
                    self.assertNotRegex(verdi, r"^(none|0(px)?)\b")

    def test_reduced_motion_slar_av_bevegelse(self):  # UX-DR33
        media = "@media (prefers-reduced-motion: reduce)"
        bevegelse = deklarasjoner_for(self.css, "*", media)
        self.assertEqual(bevegelse["animation"], "none !important")
        self.assertEqual(bevegelse["transition"], "none !important")

    def test_knapper_er_minst_44_px_med_8_px_hjorner(self):  # UX-DR4, NFR-3
        for knapp in (".knapp-primaer", ".knapp-sekundaer"):
            with self.subTest(knapp=knapp):
                regel = deklarasjoner_for(self.css, knapp)
                self.assertEqual(regel["min-height"], "var(--touch-target-min)")
                self.assertEqual(regel["min-width"], "var(--touch-target-min)")
                self.assertEqual(regel["border-radius"], "var(--rounded-md)")

    def test_kartknappene_flyttes_under_lenka_pa_smal_skjerm(self):  # WCAG 1.4.10, 6.6 F3
        media = "@media (max-width: 40em)"
        regel = deklarasjoner_for(self.css, ".kart-knapper", media)
        self.assertIn("var(--map-control-size)", regel["top"])

    def test_trykkflatene_pa_sok_og_turforslag_er_minst_44_px(self):  # NFR-3 (story 1.9)
        for selektor in (
            ".skjemafelt select",
            ".turtypekort",
            ".sokeoppsummering a",
            ".ut-no",
            ".handlingslenke",
            ".forklaringspanel summary",
            ".bekledningstips .caption a",
        ):
            with self.subTest(selektor=selektor):
                regel = deklarasjoner_for(self.css, selektor)
                self.assertEqual(regel["min-height"], "var(--touch-target-min)")
        for selektor in (
            ".turtypekort",
            ".sokeoppsummering a",
            ".ut-no",
            ".handlingslenke",
            ".bekledningstips .caption a",
        ):
            with self.subTest(selektor=selektor):
                self.assertEqual(
                    deklarasjoner_for(self.css, selektor)["min-width"], "var(--touch-target-min)"
                )

    def test_display_og_headline_lg_er_28_px_under_720_px(self):  # UX-DR2, DESIGN.md › Typography
        for selektor in ("h1", ".display", ".headline-lg"):
            with self.subTest(selektor=selektor):
                regel = deklarasjoner_for(self.css, selektor, "@media (max-width: 719.98px)")
                self.assertEqual(regel["font-size"], "28px")

    def test_ingen_overflow_hidden(self):  # NFR-4, WCAG 1.4.10 og 1.4.12
        # leaflet.css har Leaflets egen overflow: hidden på kartflaten og hoppes over.
        for fil in egne_css_filer():
            for _, selektorer, deklarasjoner in regler(fil.read_text(encoding="utf-8")):
                for navn in ("overflow", "overflow-x", "overflow-y"):
                    with self.subTest(fil=fil.name, selektorer=selektorer, egenskap=navn):
                        verdi = deklarasjoner.get(navn, "").replace("!important", "")
                        self.assertNotRegex(verdi, r"\b(hidden|clip)\b")

    def test_kartknappene_er_minst_44_px(self):  # NFR-3, UX-DR13 (story 1.10)
        tokens = deklarasjoner_for(TOKENS_CSS.read_text(encoding="utf-8"), ":root")
        self.assertEqual(tokens["--map-control-size"], "44px")
        for selektor in (".kart-tekstlenke", ".kart-knapp"):
            with self.subTest(selektor=selektor):
                regel = deklarasjoner_for(self.css, selektor)
                self.assertEqual(regel["min-height"], "var(--map-control-size)")
                self.assertEqual(regel["min-width"], "var(--map-control-size)")

    def test_svart_nivamerke_far_innkant_i_mork_modus(self):  # NFR-9, DESIGN.md › Kontrastmål
        regel = deklarasjoner_for(self.css, ".nivamerke-svart", MORK_MEDIA)
        self.assertEqual(regel, {"box-shadow": "inset 0 0 0 1.5px var(--text-muted)"})
        self.assertNotIn("box-shadow", deklarasjoner_for(self.css, ".nivamerke-svart"))

    def test_kartmelding_og_lasteflate_ligger_ikke_pa_fliser(self):  # NFR-9
        for selektor in (".kart-melding", ".kart-lastes"):
            with self.subTest(selektor=selektor):
                regel = deklarasjoner_for(self.css, selektor)
                self.assertEqual(regel["background"], "var(--surface)")
                self.assertEqual(regel["color"], "var(--text)")
        self.assertEqual(
            deklarasjoner_for(self.css, ".kart-melding .melding-tittel a")["color"],
            "var(--primary)",
        )
        for selektor in (".kart-melding a:focus-visible", ".kart-melding button:focus-visible"):
            with self.subTest(selektor=selektor):
                regel = deklarasjoner_for(self.css, selektor)
                self.assertEqual(regel["outline"], "3px solid var(--focus-ring)")
                self.assertEqual(regel["box-shadow"], "0 0 0 6px var(--surface)")
                self.assertNotIn("map-", " ".join(regel.values()))
        hint = deklarasjoner_for(self.css, ".kart-hint")
        self.assertEqual(hint["background"], "var(--map-overlay-surface)")
        self.assertEqual(hint["color"], "var(--map-overlay-text)")

    def test_ingen_dark_tokens_i_komponentene(self):  # NFR-9: bare tokens.css kobler -dark
        self.assertNotIn("-dark)", uten_kommentarer(self.css))

    def test_kartet_uten_js_og_ved_feil(self):  # UX-DR13, AR-18
        for selektor, visning in (
            (".kart.no-js .kart-knapper", "none"),
            (".kart.no-js .kart-melding", "flex"),
            (".kart.kart-feil .kart-melding", "flex"),
            (".kart.no-js .kart-prov-igjen-lenke", "inline-flex"),
            (".kart.kart-feil .kart-prov-igjen-knapp", "inline-flex"),
            (".kart-prov-igjen-knapp", "none"),
        ):
            with self.subTest(selektor=selektor):
                self.assertEqual(deklarasjoner_for(self.css, selektor)["display"], visning)

    def test_kartlagene_bruker_kart_tokenene(self):  # UX-DR13, DESIGN.md › Kartlag
        for selektor, egenskap, verdi in (
            (".kart .kart-rute", "stroke", "var(--map-route)"),
            (".kart .kart-rute", "stroke-width", "5px"),
            (".kart .kart-rute-kant", "stroke", "var(--map-overlay-surface)"),
            (".kart .kart-rute-kant", "stroke-width", "9px"),
            (".kart .kart-start", "background", "var(--map-marker-start)"),
            (".kart .kart-start", "border", "2px solid var(--map-overlay-surface)"),
            (".kreditering", "background", "var(--map-overlay-surface)"),
            (".kreditering a", "text-decoration", "underline"),
            (".kartlag", "background", "var(--map-overlay-surface)"),
            (".kart .kart-flate:focus-visible", "outline", "3px solid var(--map-focus-ring)"),
        ):
            with self.subTest(selektor=selektor, egenskap=egenskap):
                self.assertEqual(deklarasjoner_for(self.css, selektor)[egenskap], verdi)

    def test_to_kolonner_fra_720_px_og_60vh_under(self):  # UX-DR12, DESIGN.md › Layout
        kart = deklarasjoner_for(self.css, ".kart")
        self.assertEqual(kart["height"], "60vh")
        self.assertEqual(kart["border"], "1px solid var(--border)")
        bred = "@media (min-width: 720px)"
        forslag = deklarasjoner_for(self.css, ".forslag", bred)
        self.assertEqual(forslag["display"], "grid")
        self.assertEqual(
            forslag["grid-template-columns"],
            "minmax(0, 1fr) clamp(340px, 40%, var(--info-column-max-width))",
        )
        kart_bred = deklarasjoner_for(self.css, ".kart", bred)
        self.assertEqual(kart_bred["position"], "sticky")
        self.assertEqual(kart_bred["grid-column"], "1")
        self.assertRegex(kart_bred["height"], r"^calc\(100vh\b")
        # Kartbeskrivelsen står i høyre kolonne, ellers glir det sticky kartet over teksten.
        self.assertEqual(deklarasjoner_for(self.css, ".kartbeskrivelse", bred)["grid-column"], "2")
        self.assertEqual(kart_bred["grid-row"], "1 / 4")
        self.assertEqual(deklarasjoner_for(self.css, ".infokolonne", bred)["grid-column"], "2")

    def test_ingen_fast_hoyde_utenom_kartet_og_ikoner(self):  # NFR-4, WCAG 1.4.12 (story 1.10)
        for media, selektorer, deklarasjoner in regler(self.css):
            hoyde = deklarasjoner.get("height", "")
            if not hoyde or hoyde in ("100%", "auto"):
                continue
            with self.subTest(media=media, selektorer=selektorer):
                if selektorer == [".kart"]:
                    self.assertIn("vh", hoyde)
                else:
                    navn = " ".join(selektorer)
                    self.assertRegex(navn, r"ikon|logo-merke|skjult-tekst", hoyde)

    def test_logomerket_far_gradient_fra_tokens(self):  # UX-DR3
        for trinn in range(1, 5):
            regel = deklarasjoner_for(self.css, f".logo-stopp-{trinn}")
            self.assertEqual(regel["stop-color"], f"var(--gradient-{trinn})")


def egne_css_filer():
    """Alle egne CSS-filer utenom tokens.css. Vendret kode i static/vendor/ er ikke med."""
    return [
        fil
        for fil in sorted(STATIC.rglob("*.css"))
        if fil != TOKENS_CSS and VENDOR not in fil.parents
    ]


class LeafletTest(SimpleTestCase):
    def test_leaflet_1_9_4_er_vendret_uten_bilder(self):  # AR-10
        self.assertEqual(
            sorted(fil.name for fil in LEAFLET.iterdir()), ["LICENSE", "leaflet.css", "leaflet.js"]
        )
        self.assertIn("Leaflet 1.9.4", (LEAFLET / "leaflet.js").read_text(encoding="utf-8")[:200])
        lisens = (LEAFLET / "LICENSE").read_text(encoding="utf-8")
        self.assertTrue(lisens.startswith("BSD 2-Clause License"))


class KartJsTest(SimpleTestCase):
    """Statisk sjekk av kart.js (AR-10, UX-DR13, NFR-4). Oppførselen sjekkes manuelt i Chrome."""

    def setUp(self):
        self.js = KART_JS.read_text(encoding="utf-8")

    def test_es5_i_iife_med_try_catch(self):  # AD-1, AR-18
        self.assertIn("(function () {", self.js)
        self.assertTrue(self.js.rstrip().endswith("})();"))
        self.assertIn('"use strict";', self.js)
        self.assertIn("try {", self.js)
        self.assertIn("} catch (feil) {", self.js)
        self.assertNotIn("import ", self.js)
        self.assertIsNone(re.search(r"\b(let|const|class)\s|=>|`", self.js))
        self.assertIn("window.YNAKart = { start: start };", self.js)

    def test_henter_ingenting_annet_enn_fliser(self):  # AR-10, AD-8
        self.assertIn(
            '"https://cache.kartverket.no/v1/wmts/1.0.0/topo/default/webmercator/{z}/{y}/{x}.png"',
            self.js,
        )
        self.assertEqual(self.js.count("https://"), 1)
        for forbudt in ("fetch(", "XMLHttpRequest", "http://", "innerHTML", ".style"):
            with self.subTest(forbudt=forbudt):
                self.assertNotIn(forbudt, self.js)
        self.assertIn('getAttribute("data-kart-geojson")', self.js)
        self.assertIn("JSON.parse(", self.js)

    def test_ingen_fargeverdier(self):  # UX-DR1: fargene står bare i side.css
        self.assertIsNone(HEX.search(self.js))
        self.assertIsNone(FARGEFUNKSJON.search(self.js))
        self.assertNotRegex(self.js, r"\b(color|fillColor|weight|opacity)\s*:")

    def test_kartvalg(self):  # UX-DR13, NFR-4
        self.assertIn("var MAKS_ZOOM = 18;", self.js)
        for valg in (
            "attributionControl: false",
            "zoomControl: false",
            "maxZoom: MAKS_ZOOM",
            "scrollWheelZoom: false",
            "keyboard: true",
            "touchZoom: true",
            "zoomAnimation: !stille",
            "fadeAnimation: !stille",
            "markerZoomAnimation: !stille",
            "animate: !stille",
            '"(prefers-reduced-motion: reduce)"',
            "interactive: false",
            "keyboard: false",
            'className: "kart-rute-kant"',
            'className: "kart-rute"',
            'className: "kart-start"',
        ):
            with self.subTest(valg=valg):
                self.assertIn(valg, self.js)

    def test_utsnitt_for_markoren(self):  # UX-DR13: getElement() finnes først etter utsnittet
        self.assertLess(self.js.index("kart.fitBounds("), self.js.index("L.marker("))
        self.assertIn("if (markor.getElement()) {", self.js)

    def test_prov_igjen_virker_ogsa_nar_kartet_feiler(self):  # UX-DR13, NFR-2
        # Klikklytteren registreres før L.map, og «Prøv igjen» laster siden på nytt til
        # kartet er klart. Etterpå laster den bare flisene på nytt.
        klikk = self.js.index('lytt(element, element, "click"')
        self.assertLess(klikk, self.js.index("L.map("))
        self.assertLess(self.js.index("window.location.reload();"), klikk)
        self.assertLess(self.js.index("L.map("), self.js.index("fliser.redraw();"))

    def test_hjul_og_beroring(self):  # UX-DR13, beslutning 2026-11-26 (1A)
        self.assertIn("!hendelse.ctrlKey && !hendelse.metaKey", self.js)
        self.assertIn('lytt(element, element, "wheel"', self.js)  # også over kontrollene
        self.assertIn("hendelse.preventDefault();", self.js)
        self.assertIn('lytt(element, flate, "touchstart"', self.js)
        self.assertIn("hendelse.touches.length > 1", self.js)
        self.assertIn("kart.dragging.disable();", self.js)
        # To fingre flytter med touchZoom. Bare musa slår dragging på.
        self.assertEqual(self.js.count("kart.dragging.enable();"), 1)
        self.assertIn('hendelse.pointerType === "mouse"', self.js)
        self.assertIn("var HINT_MS = 1500;", self.js)


class ForbedringTest(SimpleTestCase):
    def test_sperre_og_fokus(self):  # AR-18, UX-DR21. Oppførselen sjekkes manuelt i Chrome.
        js = FORBEDRING_JS.read_text(encoding="utf-8")
        self.assertIn('addEventListener("submit"', js)
        self.assertIn('setAttribute("aria-disabled", "true")', js)
        self.assertIn("preventDefault()", js)
        self.assertIn('querySelector("[data-fokus]")', js)
        self.assertNotIn("import ", js)


class NyttForslagJsTest(SimpleTestCase):
    """Statisk sjekk av «Nytt forslag» i forbedring.js og «Kart lastes …» i kart.js (1.11).

    FR-7, AR-7, UX-DR22–25, beslutning 1A. Oppførselen sjekkes manuelt i Chrome.
    """

    def setUp(self):
        self.js = FORBEDRING_JS.read_text(encoding="utf-8")
        self.kart = KART_JS.read_text(encoding="utf-8")
        self.css = SIDE_CSS.read_text(encoding="utf-8")

    def test_es5_uten_avhengigheter(self):  # AD-1, AR-18
        self.assertTrue(self.js.rstrip().endswith("})();"))
        self.assertIsNone(re.search(r"\b(let|const|class)\s|=>|`", self.js))
        for forbudt in ("import ", "innerHTML", ".style", "JSON.parse", "XMLHttpRequest"):
            with self.subTest(forbudt=forbudt):
                self.assertNotIn(forbudt, self.js)

    def test_fragmentbytte(self):  # FR-7, AR-7
        self.assertIn('hasAttribute("data-nytt-forslag")', self.js)
        self.assertIn('headers: { "X-Fragment": "1" }', self.js)
        self.assertIn('method: "POST"', self.js)
        self.assertIn('credentials: "same-origin"', self.js)
        self.assertIn("new FormData(skjema)", self.js)
        self.assertIn('new DOMParser().parseFromString(html, "text/html")', self.js)
        self.assertIn('querySelector("[data-tittel]")', self.js)
        self.assertIn('document.title = ny.getAttribute("data-tittel");', self.js)
        self.assertIn("window.YNAKart.start(kart);", self.js)
        self.assertIn('ny.querySelector("h1")', self.js)
        self.assertIn("overskrift.focus();", self.js)
        # Feiler hentingen før byttet, sendes skjemaet vanlig.
        self.assertIn("if (!byttet) {", self.js)
        self.assertIn("skjema.submit();", self.js)
        # Kaster hentForslag etter preventDefault, sendes skjemaet i catch-grenen.
        self.assertLess(self.js.index("stoppet = true;"), self.js.index("hentForslag(skjema);"))
        self.assertIn("if (stoppet) {", self.js)
        self.assertIn("hendelse.target.submit();", self.js)
        # Det gamle elementet med json_script-id-en er fjernet før kartet startes.
        self.assertLess(
            self.js.index("replaceChild(ny, gammel)"), self.js.index("YNAKart.start(kart)")
        )

    def test_aria_busy_live_region_og_sperre(self):  # UX-DR22–25, AR-18
        self.assertIn('gammel.setAttribute("aria-busy", "true");', self.js)
        self.assertIn('querySelector("[data-lastestatus]")', self.js)
        self.assertIn('skjema.getAttribute("data-lastetekst")', self.js)
        self.assertIn('status.textContent = "";', self.js)
        # Samme sperre mot dobbeltklikk: data-sendes settes før fragmentet hentes.
        self.assertLess(
            self.js.index('skjema.setAttribute("data-sendes", "")'),
            self.js.index("hentForslag(skjema);"),
        )

    def test_dempet_tilstand_i_css(self):  # UX-DR22, UX-DR33
        regel = deklarasjoner_for(self.css, '.forslag[aria-busy="true"]')
        self.assertEqual(regel["opacity"], "var(--busy-opacity)")
        stille = deklarasjoner_for(self.css, ".forslag", "@media (prefers-reduced-motion: reduce)")
        self.assertEqual(stille["transition"], "none")
        tokens = deklarasjoner_for(TOKENS_CSS.read_text(encoding="utf-8"), ":root")
        self.assertIn("--busy-opacity", tokens)

    def test_kart_lastes(self):  # beslutning 1A, UX-DR33
        self.assertIn('querySelector(".kart-lastes")', self.kart)
        self.assertIn('flate.setAttribute("aria-busy", "true");', self.kart)
        self.assertIn('flate.removeAttribute("aria-busy");', self.kart)
        self.assertIn('lastes.removeAttribute("hidden");', self.kart)
        self.assertIn('lastes.setAttribute("hidden", "");', self.kart)
        # Skjules ved første load (også når flisene feiler).
        load = self.kart.index('fliser.on("load", function () {')
        self.assertLess(load, self.kart.index("visLasting(flate, lastes, false);\n        element"))
        self.assertEqual(deklarasjoner_for(self.css, ".kart-lastes[hidden]")["display"], "none")
        self.assertNotIn("animation", deklarasjoner_for(self.css, ".kart-lastes"))
