# Resultat: universell utforming og mobil, del 1 (story 6.6)

Testplan: [uu-og-mobil-testplan.md](uu-og-mobil-testplan.md). Testet 28.11.2026 mot `https://your-next-adventure.vercel.app/` (lys modus). Verktøy: axe-core 4.10.x (tagger wcag2a, wcag2aa, wcag21a, wcag21aa) kjørt med Puppeteer i Chrome 154 på Windows 11. Testverktøyet slo av appens CSP (`setBypassCSP`) bare for å kunne injisere axe; appen er ikke endret for det, og verktøyet ligger utenfor repoet. Lighthouse er ikke kjørt (utsatt, se under). Ekte mobil, NVDA, VoiceOver og TalkBack er **ikke** testet (del 2).

## 1. axe-core per skjerm og tilstand

| Skjerm | Tilstand | Brudd |
|---|---|---|
| Søk | første visning | 0 |
| Søk | med feil (ingen varighet) | 0 |
| Turforslag | vanlig (Vettakollen–Fuglemyrhytta) | 0 (fargekontrast «incomplete», se 4) |
| Turforslag | innlogget testbruker, 4 t fra Østmarksetra | 0 (fargekontrast «incomplete») |
| Turforslag | fra historikken (`/historikk/118/`) | 0 (fargekontrast «incomplete») |
| Tilstandspanel | ingen treff (topptur 2 t) | 0 |
| Tilstandspanel | alle vist (3 t fra Sognsvann) | 0 |
| Logg inn | vanlig, med feil, krav om konto | 0 |
| Lag konto | vanlig, med feil | 0 |
| Registrer | vanlig, med feil (ugyldig tid) | 0 |
| Historikk | med rader (testbruker) | 0 |
| Konto | vanlig | 0 |
| Bekreft sletting | vanlig (ikke bekreftet) | 0 |
| 404 | vanlig | 0 |

**Ikke kjørt:** Turforslag `TOPPTUR_ERSTATTET` (fant ingen søk som utløser den på de publiserte dataene), Tilstandspanel nivåtak, Historikk tom (krever ny konto; ikke laget for å unngå testdata i produksjon). Utsatt til del 2 eller en senere runde. Lighthouse på Søk er heller ikke kjørt.

## 2. Sjekklisten

| # | Punkt | Resultat | Merknad |
|---|---|---|---|
| 1 | WCAG 2.1 AA automatisk | Bestått (0 brudd, se 1) | Lighthouse utsatt |
| 2 | Reflow 320 px | Bestått | Ingen sidelengs rulling på Søk, Logg inn, Lag konto, Turforslag. Skjermbilder: `skjermbilder/uu-320-*.png` |
| 3 | 200 % tekst og tekstavstand | Bestått med merknad | Ingenting klippes, ingen sidelengs rulling. Funn F3: kartknappene overlapper «Kartet i tekst»-lenka. Skjermbilder: `skjermbilder/uu-320-200-*.png` |
| 4 | Tastatur, fokusring | Bestått | Alle kontroller nås med Tab, 3 px fokusring på alle, kartet har Vis hele ruten, + og −, Kartbeskrivelse finnes (`Kartet i tekst`). Tabrekkefølgen er logisk |
| 5 | Berøringsmål 44 px | Rettet | F1 og F2 under. Leaflet-kreditering (16 og 34 px høy) er tredjeparts og ikke rettet |
| 6 | Feil koblet til felt | Bestått | `aria-describedby` peker på eksisterende element i Registrer. Opplesing krever skjermleser (del 2) |
| 7 | Aldri bare farge | Ikke testet i del 1 utover axe | Vurderes i del 2 sammen med visuell gjennomgang |
| 8 | Skjema: etiketter, `autocomplete` | Bestått | Alle felt har etikett; `email`, `current-password`, `new-password` satt |
| 9 | Sidetitler og fokus | Rettet | `document.title` følger siden. F4: h1 fikk ikke fokus ved full innlasting, rettet |
| 10 | Melding etter navigering får fokus | Delvis | Feltet med feil får fokus (autofocus). Meldinger etter registrering og utlogging ikke gjentatt |
| 11 | `prefers-reduced-motion` | Bestått | Ingen overganger eller animasjoner i CSS ved reduce, og `kart.js` slår av kartanimasjon |
| 12 | Landemerker og overskrifter | Bestått | Én `header`, `nav`, `main`; kart og seksjoner som `region`; ett h1 per side |

## 3. Funn

| # | Skjerm | Kriterium | Alvorlighet | Hva skjedde | Status |
|---|---|---|---|---|---|
| F1 | Alle (innlogget) | NFR-3 | Lav | Menypunktet «Konto» var 41 × 44 px | Rettet: `min-width` 44 px i `side.css` |
| F2 | Lag konto | NFR-3 | Lav | Avkrysningsboksen «Vis passord» er 24 × 24 px | Ikke rettet: hele etiketten er trykkbar og minst 44 px høy; boksen er bare ikonet |
| F3 | Turforslag 320 px med 200 % tekst | WCAG 1.4.10/1.4.12 | Lav | Kartknappene dekker delvis lenka «Kartet i tekst» i kartet | Ikke rettet, ført i issues.md |
| F4 | Alle sider | UX-DR25 | Lav | h1 fikk ikke fokus ved full sideinnlasting | Rettet i `forbedring.js` (ikke når feltet har autofocus eller adressen har anker) |

## 4. Merknader

- Fargekontrast er «incomplete» i axe på sider med kartet (axe kan ikke måle tekst over kartfliser). Kartfargene er målt i [kartfarger.md](kartfarger.md).
- Rettingene ble sjekket lokalt (h1-fokus på Søk, Logg inn og Lag konto; autofocus beholdt ved feil; «Konto» 60 × 44 px). De må sjekkes igjen på den publiserte siden etter merge.
