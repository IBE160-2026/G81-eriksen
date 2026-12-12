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
| Tilstandspanel | nivåtak (utsikt, Grorud stasjon, 10 t, uinnlogget) | 0 |
| Logg inn | vanlig, med feil, krav om konto | 0 |
| Lag konto | vanlig, med feil | 0 |
| Registrer | vanlig, med feil (ugyldig tid; dato frem i tid) | 0 |
| Historikk | med rader (testbruker) | 0 |
| Historikk | tom (egenlaget konto, slettet etterpå) | 0 |
| Konto | vanlig | 0 |
| Bekreft sletting | vanlig (ikke bekreftet) | 0 |
| 404 | vanlig | 0 |

**Ikke kjørt:** Turforslag `TOPPTUR_ERSTATTET` (en søkning over alle turtyper, startpunkt og varigheter på de publiserte dataene ga ingen treff; komponentene, melding og turmerke, er dekket av de andre turforslagene). Lighthouse på Søk er ikke kjørt (verktøyet er ikke godkjent installert; axe-core er samme motor for tilgjengelighetsregler). Utsatt til en senere runde.

## 2. Sjekklisten

| # | Punkt | Resultat | Merknad |
|---|---|---|---|
| 1 | WCAG 2.1 AA automatisk | Bestått (0 brudd, se 1) | Lighthouse utsatt |
| 2 | Reflow 320 px | Bestått | Ingen sidelengs rulling på Søk, Logg inn, Lag konto, Turforslag. Skjermbilder: `skjermbilder/uu-320-*.png` |
| 3 | 200 % tekst og tekstavstand | Bestått med merknad | Ingenting klippes, ingen sidelengs rulling. Funn F3 (kartknappene over «Kartet i tekst»-lenka) er rettet. Skjermbilder: `skjermbilder/uu-320-200-*.png` |
| 4 | Tastatur, fokusring | Bestått | Gjentatt 28.11 med Tab gjennom Søk og Turforslag: alle kontroller nås, 3 px fokusring på alle, tab-rekkefølgen går rundt uten å sette seg fast i kartet. Kontrollene i kartet: kartet har Vis hele ruten, + og −, Kartbeskrivelse finnes (`Kartet i tekst`). Tabrekkefølgen er logisk |
| 5 | Berøringsmål 44 px | Rettet | F1 og F2 under. Leaflet-kreditering (16 og 34 px høy) er tredjeparts og ikke rettet |
| 6 | Feil koblet til felt | Bestått med merknad | `aria-describedby` peker på eksisterende feilelement i Søk og Registrer (også ved dato frem i tid), og første felt med feil får fokus. Logg inn med feil gir én `role=alert`-melding («Feil e-post eller passord») uten kobling til feltet; det er bevisst, for å ikke avsløre hvilket felt som er feil (F5). Opplesing krever skjermleser (del 2) |
| 7 | Aldri bare farge | Ikke testet i del 1 utover axe | Vurderes i del 2 sammen med visuell gjennomgang |
| 8 | Skjema: etiketter, `autocomplete` | Bestått | Alle felt har etikett; `email`, `current-password`, `new-password` satt |
| 9 | Sidetitler og fokus | Rettet | `document.title` følger siden. «Nytt forslag» flytter fokus til ny h1, setter tittelen og har ingen `aria-busy` igjen etterpå. F4: h1 fikk ikke fokus ved full innlasting, rettet lokalt, men ikke publisert ennå (publisert side har fortsatt fokus på body) |
| 10 | Melding etter navigering får fokus | Delvis | Feltet med feil får fokus (autofocus). «Kontoen din er slettet.» får fokus (egenlaget konto). Meldinger etter registrering og utlogging ikke gjentatt |
| 11 | `prefers-reduced-motion` | Bestått | Ingen overganger eller animasjoner i CSS ved reduce, og `kart.js` slår av kartanimasjon |
| 12 | Landemerker og overskrifter | Bestått | Én `header`, `nav`, `main`; kart og seksjoner som `region`; ett h1 per side |

## 3. Funn

| # | Skjerm | Kriterium | Alvorlighet | Hva skjedde | Status |
|---|---|---|---|---|---|
| F1 | Alle (innlogget) | NFR-3 | Lav | Menypunktet «Konto» var 41 × 44 px | Rettet: `min-width` 44 px i `side.css` |
| F2 | Lag konto | NFR-3 | Lav | Avkrysningsboksen «Vis passord» er 24 × 24 px | Ikke rettet: hele etiketten er trykkbar og minst 44 px høy; boksen er bare ikonet |
| F3 | Turforslag 320 px med 200 % tekst | WCAG 1.4.10/1.4.12 | Lav | Kartknappene dekket delvis lenka «Kartet i tekst» i kartet | Rettet: ved bredde under 40 em står knappene under lenka (`side.css`, test i `test_grunnoppsett.py`). Gjentatt lokalt ved 320 px og 200 % tekst: ingen overlapp, ingen sidelengs rulling (`skjermbilder/uu-320-200-forslag-kart.png`) |
| F4 | Alle sider | UX-DR25 | Lav | h1 fikk ikke fokus ved full sideinnlasting | Rettet i `forbedring.js` (ikke når feltet har autofocus eller adressen har anker) |
| F5 | Logg inn med feil | WCAG 3.3.1 | Lav | Feilmeldingen er ikke koblet til et felt | Ikke rettet: felles melding for e-post og passord er med vilje |

## 4. Merknader

- Fargekontrast er «incomplete» i axe på sider med kartet (axe kan ikke måle tekst over kartfliser). Kartfargene er målt i [kartfarger.md](kartfarger.md).
- Fargekontrast «incomplete» på Turforslag hadde ingen noder ved gjentatt kjøring (flisene lastet), så det er ikke et brudd.
- Rettingene ble sjekket lokalt (h1-fokus på Søk, Logg inn og Lag konto; autofocus beholdt ved feil; «Konto» 60 × 44 px). De må sjekkes igjen på den publiserte siden etter merge.

## 5. Mørk modus (story 6.3)

Testet 30.11.2026 mot lokal `runserver` (SQLite, ingen kall mot produksjon) i Chrome med Puppeteer og `prefers-color-scheme: dark` (`emulateMediaFeatures`), 1280 × 800. axe-core med de samme taggene som i del 1 (testverktøyet slo av CSP bare for å injisere axe). Skjermbilder av begge moduser: `skjermbilder/6-3-dark-*.png` og `skjermbilder/6-3-light-*.png` (Søk, Turforslag med kart, Historikk, Logg inn med feil), og `skjermbilder/6-3-dark-kart-feil.png` (flisene blokkert: `.kart-melding` følger mørk modus).

| Skjerm | Tilstand (mørk) | Brudd |
|---|---|---|
| Søk | første visning og med feil | 0 (fargekontrast «incomplete») |
| Turforslag | vanlig, øverst og nederst | 0 (fargekontrast «incomplete», kartet) |
| Lag konto | med feil | 0 |
| Logg inn | med feil | 0 |
| Konto | vanlig | 0 |
| Historikk | tom (egenlaget konto, slettet etterpå) | 0 |
| Historikk | med to rader (lokal testbruker, slettet etterpå) | 0 |
| Registrer tur | med feil (ugyldig timer) | 0 |
| Bekreft sletting | vanlig | 0 |
| Tilstandspanel | topptur 2 t og utsikt 1 t fra Grorud stasjon (begge ga panelet) | 0 |
| 404 | vanlig | 0 |

**CSP.** Målt separat med CSP på (ingen `setBypassCSP`, ingen axe-injeksjon), mørk modus, med `securitypolicyviolation`-lytter (`evaluateOnNewDocument`) og konsollfeil: Søk, Søk med feil, Turforslag med kart, Lag konto med feil, Logg inn med feil, 404, Historikk med rader og Konto ga **0 brudd** og ingen konsollfeil, bortsett fra den ventede 404-meldingen på «finnes ikke»-siden. Registrer tur med feil, Bekreft sletting og Tilstandspanelet er ikke målt for CSP (bare axe).

**Kontrast i testene.** `test_mork_kontrast_mot_design_md` i `test_grunnoppsett.py` tester disse mørke parene: `text` mot `surface` og `background`; `text-muted`, `primary`, `focus-ring` og `input-border` mot `surface`, `background` og `surface-alt`; `on-primary` mot `primary`; `text` mot `accent-soft` og `surface-alt`; `success`, `info`, `warning` og `error` mot `surface` og `background` (DESIGN.md lover bare `surface`); `primary` mot `profile-fill`; `level-*-on` mot `level-*`; `text-muted` mot `level-svart` (innkanten); og tre avrundede tabelltall. Tallene i tabellen for nivåmerkene er ikke sammenlignet enkeltvis. Lys modus er uendret ved sammenligning av skjermbildene. Ekte enhet med mørk modus er ikke testet.

**Åpent.** Ingen ekte enhet. Registrer tur med feil, Bekreft sletting og Tilstandspanelet mangler CSP-måling i mørk modus.

## 6. Fremgangslinjen i Historikk (story 6.4)

Testet 30.11.2026 mot lokal `runserver` (SQLite, ingen kall mot produksjon) som testbrukeren etter `lastinn`, så siden viser målet nådd-linjen. Chrome med Puppeteer, lys og mørk modus (`emulateMediaFeatures`), 1280 × 800 og 360 px. axe-core med wcag2a, wcag2aa, wcag21a og wcag21aa (CSP slått av bare for å injisere axe). Skjermbilder: `skjermbilder/6-4-historikk-{lys,mork}-{1280,360}.png`.

- Linjen står rett under h1 og før tabellen, 16 px under h1 (margen på h1) og `spacing.5` (24 px) til tabellen. Etter registrering skal den stå `spacing.3` (12 px) fra suksessmeldingen via `.melding:has(+ .historikk-fremgang)`. Det er dekket av CSS og tester av rekkefølge, men ikke målt i nettleser.
- Linjen er 16 px `body-lg` og ligger ikke i en live-region (ingen `aria-live`, `role` eller `tabindex`). 🎉 er `aria-hidden`.
- axe: 0 brudd og ingen «incomplete» i alle fire kombinasjonene.
- **Funn rettet:** ved 360 px ga Historikk sidelengs rulling (dokumentbredde 848 px mot 360 px). Årsaken fantes fra før: `.skjult-tekst` (absolutt posisjonert, `nowrap`) i handlingscellene ble ikke klippet av den rullbare tabellregionen, fordi regionen ikke var en containing block. Rettet med `position: relative` på `.historikktabell-region`. Etter rettingen er det ingen sidelengs rulling ved 360 eller 1280 px i noen av modusene.

## 7. iPhone: Safari og VoiceOver (story 6.6 del 2 og 6.8 del 4)

Fremgangsmåte og skjema: [iphone-test-howto.md](iphone-test-howto.md) og [iphone-test-resultat.md](iphone-test-resultat.md). Testet av Hannah Eriksen på iPhone 17 med iOS 27.2 (meldt 12.12.2026).

| Del | Resultat |
|---|---|
| A: vanlig bruk i Safari | Ingen funn |
| B: berøring og kart (to fingre, sidevelger) | Ingen funn |
| C: tekststørrelse | iOS-innstillingen endrer ikke teksten på nettsiden (forventet for nettsider). Forstørring med aA og knip-zoom opptil 200 % ser bra ut. Liggende retning og mørkt utseende: ingen funn |
| D: VoiceOver på iOS | Ingen funn. Ingen avvikende opplesing er notert |

Safari og VoiceOver på macOS er ikke testet (mangler utstyr).

## 8. Siste axe-runde (2026-12-12)

Kjørt mot den publiserte siden etter at all kode og alle tekster var merget (main på `a86ef5d`, deretter bare dokumentasjon). Verktøy: axe-core 4.10.2 (tagger wcag2a, wcag2aa, wcag21a, wcag21aa) i Chrome via Playwright, med CSP slått av i testnettleseren (`bypassCSP`), så axe kunne legges inn. Ingenting ble endret på serveren. Testskriptet ligger utenfor repoet.

| Oppsett | Skjermer og tilstander | Brudd |
|---|---|---|
| Lys modus, 1280 px | Søk (første visning og med feil), Turforslag, Søk med 1 t og topptur, Logg inn (vanlig og med feil), Lag konto, Historikk (testbruker), Konto, 404 | 0 |
| Lys modus, 360 px | Samme | 0 |
| Mørk modus, 1280 px | Samme | 0 |

Totalt 30 kombinasjoner, 0 brudd. Fargekontrast står som «incomplete» på Søk ved 1280 px (11 elementer, kartet og tekst over kartflaten) og ved 360 px (1 element). axe kan ikke avgjøre kontrasten mot bakgrunnsbilder, og det er den samme merknaden som i seksjon 4.

**Ikke dekket i denne runden:**
- **Skjermleser:** Det dekker ikke axe. Se seksjon 7 for VoiceOver på iPhone. NVDA på PC og TalkBack er ikke testet.

### Sidevelgeren i Historikk (lokalt, 2026-12-12)

Testbrukeren på produksjon har bare 5 registreringer, så sidevelgeren (20 per side) kunne ikke ses der, og jeg la ikke inn data på produksjon. I stedet kjørte jeg appen lokalt (`runserver`) mot en egen midlertidig SQLite-database utenfor repoet, med de 24 turene og en bruker med 45 registreringer (tre sider). Samme axe-oppsett som over.

| Oppsett | Sider | Brudd |
|---|---|---|
| Lys, 1280 px | Historikk side 1, 2 og 3 | 0 |
| Lys, 360 px | Side 1, 2 og 3 | 0 |
| Mørk, 360 px | Side 1, 2 og 3 | 0 |
| Mørk, 1280 px | Side 1, 2 og 3 | 0 |

Totalt 12 kombinasjoner, 0 brudd. Side 1 viser lenken «Neste side», og det ble ingen sidelengs rulling ved 360 px. `?side=999` gir en vanlig Historikk-side uten feil. Den lokale databasen og serveren er slettet og stoppet, og den vanlige `db.sqlite3` ble ikke rørt.

### Mørk modus ved 360 px og tilstandspanelene (2026-12-12)

Samme axe-oppsett, mot den publiserte siden. Dette var det som stod som ikke dekket i første runde (selve søket hadde da gitt et vanlig forslag).

| Oppsett | Skjermer og tilstander | Brudd |
|---|---|---|
| Mørk, 360 px | Søk (første visning og med feil), Turforslag, Logg inn (vanlig og med feil), Lag konto, Historikk, Konto, 404 | 0 |
| Alle fire oppsett (lys og mørk, 360 og 1280 px) | **Ingen treff** (topptur 2 t: «Jeg fant ingen tur som passer søket ditt»), **nivåtak** (utsikt, Grorud stasjon, 10 t, uinnlogget: «Ingen grønne turer passer søket») og **alle vist** (3 t fra Sognsvann etter tre ganger «Nytt forslag»: «Du har sett alle turene som passer søket») | 0 |

Totalt 21 kombinasjoner, 0 brudd. Hvert panel ble bekreftet ved at overskriften på siden var den som er nevnt. Fargekontrast står som «incomplete» på Søk, som tidligere (kartet).

Med dette er alle skjermer og tilstander som listen i seksjon 1 og 5 dekker kjørt i lys og mørk modus.

### Tastatur og kartets prikker (2026-12-12)

Kjørt automatisk mot den publiserte siden i Chrome ved 1280 px, med ekte tastetrykk (Tab og Enter) i Playwright. Dette er ikke en test med en person og et fysisk tastatur.

| Kontroll | Resultat |
|---|---|
| Søk: Tab gjennom hele siden | 19 elementer nås, alle med synlig fokusring |
| Kartets prikker | Alle 9 nås med Tab og heter «Velg startpunkt <navn>». Enter på prikken «Ellingsrud» satte startpunktet til `ellingsrud` |
| Turforslag: Tab gjennom hele siden | 15 elementer nås, alle med synlig fokusring |
| «Nytt forslag» med Enter | Ny tur vises, og fokus flytter til den nye overskriften (h1) |

Ingen funn. Fokusringen ble målt som `outline` eller `box-shadow` på det fokuserte elementet, ikke vurdert på et skjermbilde, så en kontrastvurdering av ringen kommer i tillegg til det som står i seksjon 2 (punkt 4).

### Testsuite og kodestil på sluttcommit (2026-12-12)

`python manage.py test`: 1207 tester, alle OK (141 s). `ruff check` og `ruff format --check`: rene (240 filer). Kjørt på `main` med kun dokumentasjonsendringer ovenpå.
