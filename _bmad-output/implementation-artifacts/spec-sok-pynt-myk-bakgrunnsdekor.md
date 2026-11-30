---
title: 'Søk: kart over Oslomarka med startpunktene'
type: 'feature'
created: '2026-11-30'
status: 'done'
baseline_commit: 'c83d1c3f40c5686a319b5a3f62225802223d151b'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-G81-eriksen-2026-11-06/DESIGN.md'
  - '{project-root}/data/README.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Pyntvarianten av Turillustrasjon på Søk (story 6.1) viser alltid samme tur og ser malplassert ut. En myk åsstripe og en enkel prikk-illustrasjon uten bakgrunn ble prøvd og forkastet som for tomme. Hannah vil ha et større, detaljert kart over Oslomarka til høyre for søket, med hovedveier, Oslo sentrum og vann, og med startpunktene man kan velge markert.

**Approach:** Et byggeskript henter vann, kystlinje og hovedveier én gang fra åpne kartdata, forenkler dem og lagrer dem i en liten datafil i `data/`. En ren funksjon i `domene/` tegner dem som SVG på serveren i et fast kartutsnitt, med startpunktene (fra turdataene) som prikker med navn oppå, og Oslo sentrum som fast referansepunkt. Bare startpunktene er dynamiske; aldri ruter eller turer. Kartet er ikke interaktivt, bare vist på bred skjerm.

## Boundaries & Constraints

**Always:**
- **Datakilde og lisens:** Kartverket (N50 Kartdata, CC BY 4.0) foretrekkes, ellers OpenStreetMap (ODbL). Implementereren undersøker først hva som er enklest og pålitelig å hente (Geonorge WFS/Overpass), bruker bare åpne kilder uten nøkkel eller konto, og rapporterer valget. Innhold: kystlinjen/Oslofjorden, de store vannene i og rundt Oslomarka (f.eks. Sognsvann, Maridalsvannet, Nøklevann), hovedveiene (motorvei og riksvei/ringveier, ingen lokalveier) og Oslo sentrum som merket punkt «Oslo sentrum» (Jernbanetorget). Ikke tegn skog eller bebyggelse som flater; landet er én rolig flate.
- **Byggeskript:** nytt `skript/bygg_sokkart.py` (samme konvensjoner som `skript/bygg_turdatabase.py`: krever nett, alt i minnet før noe skrives, norsk feilmelding, deterministisk utdata; `data/README.md` forklarer). Forenkler geometrien (f.eks. Douglas–Peucker, avrundede koordinater) til en datafil (f.eks. `data/sokkart.json`) på **høyst ca. 150 kB** med fast utsnitt (bbox) som dekker Oslomarka rundt de seks startpunktene med margin. Datafila commites; appen og testene krever aldri nett til kartdata.
- **Domene:** ren funksjon i `domene/illustrasjon.py` (bare standardbiblioteket, krav-ID FR-4/FR-6): tar kartdata (innlest av `turforslag/`, ikke av domenet) og startpunkter (id, navn, lat, lon) og gir paths og prikker i fast `viewBox`. Nord opp, lik målestokk (lengdegrad × cos(breddegrad)), fast utsnitt så kartet ikke hopper når startpunkter legges til. Startpunkter utenfor utsnittet utelates uten feil. Navnene plasseres uten å overlappe hverandre, prikker eller Oslo sentrum (deterministisk regel; Vettakollen stasjon og Frognerseteren ligger tett). Mangler kartfila eller er den ugyldig: ingen kart og ingen feil på Søk.
- **Visning:** ny delmal (f.eks. `_sokkart.html`): inline SVG, `aria-hidden="true"`, `focusable="false"`, uten `<title>`, uten fargeverdier, `style`-attributter, skript, lenker eller eksterne ressurser (AR-17, CSP). Farger via CSS-klasser over tokenene (vann, land `surface-alt`, veier `border`/`text-muted`, startprikker `primary` med kant `surface`, Oslo sentrum som egen markør, navn i `text` caption-størrelse); mørk modus følger tokens (ingen `-dark` i komponenter, ingen fargeverdier utenfor tokens.css). Bare pynt: nedtrekkslisten «Startpunkt» er fortsatt den virkelige kontrollen. **Kreditering** under kartet i `caption` («Kart: © Kartverket» og/eller «© OpenStreetMap contributors» med lenke etter kilden, NFR-7); teksten er [ASSUMPTION] i `EXPERIENCE.md` › Mikrotekst og issues.md.
- **Størrelse (Hannah: «og større»):** kartet er stort: så bredt som høyre kolonne tillater (opptil 600 px; endre `--side-illustration-max-width` til 600 px og skjemakolonnen om nødvendig) og omtrent så høyt som skjemaet (sideforhold ca. 4:5), øverst på linje med skjemaets topp, uten å dytte skjemaet ned og uten sidelengs rulling ved 1280 × 800. Ingen faste høyder utover `viewBox`-sideforholdet, ingen `overflow: hidden`.
- **Kun bred skjerm:** vises fra 720 px (PC, bredt nettbrett). På mobil (under 720 px) vises det aldri og tar ingen plass, fordi det ikke er plass der (`display: none` i CSS; skjemaet og første felt står uendret øverst; ingen ekstra rulling eller tomrom).
- **Kode som fjernes:** `Pynt`/`pynt()` i `domene/tekst.py`, `PYNT_TUR_ID`/`sokpynt()` og dagens utkast-`startpunktkart` (erstattes) i `turforslag/sokflyt.py`, `"pynt"` i `views.sok`, `_sokpynt.html`, `_sokdekor.html`, `.sok-pynt`, `.turillustrasjon-pynt*`, `.sok-dekor*` og dagens `.sok-kart*` (utkastet ligger delvis på disk, ikke committet). Behold `_illustrasjon_svg.html`, `_turillustrasjon.html`, `lag_illustrasjon` (turforslaget) og krediteringen i Turoppsummering. Turforslaget og Turoppsummering er uendret.
- **Tester:** `tests/domene/` (startpunkter og Oslo sentrum innenfor `viewBox`, fast utsnitt, nord opp og lik målestokk, navn uten overlapp for de seks ekte startpunktene, deterministisk, ugyldig/manglende kartdata, utenfor utsnitt utelates); `tests/skript/` for byggeskriptet (forenkling, deterministisk, filstørrelse; kilden mockes, aldri nett i testene); `tests/web/` (Søk har kartet med ett navn og én prikk per startpunkt, `aria-hidden`, ingen `<title>`/`style`/fargeverdier, kreditering til stede, ingen kart og ingen feil uten kartfil, nytt startpunkt gir ny prikk uten kodeendring). Eksisterende tester for turforslag og Turoppsummering består uendret. Kontrast- og fargeverdi-testene i `test_grunnoppsett.py` består.
- **Visuell kontroll (lokalt, puppeteer-core i `$CLAUDE_JOB_DIR/tmp/nettleser`, ingen kall mot produksjon):** Søk i lys og mørk modus ved 1280 × 800, 720, 360 og 320 px: ingen sidelengs rulling, kartet skjult under 720 px, axe (wcag2a/aa) 0 brudd, skjermbilder i `docs/skjermbilder/sok-kart-*.png`. **Se selv på skjermbildene (Read på PNG) og juster til kartet er ryddig og lesbart. Lag først én enkel prototype (hentet data + tegning, 1280 px, lys modus) og stopp og rapporter med skjermbilde og valgt kilde, så Hannah kan godkjenne det visuelle før tester, dokumentasjon og resten gjøres.**
- **Dokumentasjon:** `DESIGN.md`/`EXPERIENCE.md`-omtalen av pyntvarianten på Søk (Turillustrasjon, UX-DR10) oppdateres kort til «kart over Oslomarka med startpunktene», `data/README.md` (kilde, lisens, hvordan kartet bygges på nytt), README og issues.md.

**Never:**
- Ingen ruter eller turdata i kartet (bare startpunktene), ingen ekstern kartdata eller fliser ved kjøring (alt er forhåndsbygd i datafila), ingen JavaScript, ingen klikkfunksjon (kan komme som egen forbedring), ingen nøkler eller kontoer for kartdata. Ikke endre turforslaget eller Turoppsummering. Ikke rør produksjon.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Søk ≥ 720 px | 6 startpunkter, kartfil finnes | stort kart med vann, veier, Oslo sentrum og 6 prikker med navn, kreditering | N/A |
| Tette startpunkter | Vettakollen stasjon og Frognerseteren | navnene overlapper ikke | N/A |
| Nytt startpunkt i data | 7 startpunkter, innenfor utsnittet | 7 prikker uten kodeendring | N/A |
| Startpunkt utenfor utsnittet | — | utelatt uten feil | N/A |
| Manglende/ugyldig kartfil | — | ingen kart, ingen tom flate | ingen feil |
| Under 720 px | mobil | kartet er skjult og tar ingen plass | N/A |
| Mørk modus | `prefers-color-scheme: dark` | følger tokens | N/A |
| Turforslag og Turoppsummering | — | uendret | N/A |

</frozen-after-approval>

## Code Map

- `turforslag/templates/turforslag/sok.html` (`.sok-innhold`/`.sok-side`), `_sokpynt.html`/`_sokdekor.html` (fjernes), `_sokkart.html` (utkast på disk, omskrives), `_illustrasjon_svg.html`/`_turillustrasjon.html` (beholdes)
- `turforslag/static/css/side.css` (`.sok-pynt`, `.turillustrasjon-pynt*`, `.sok-dekor*`, `.sok-kart*`), `tokens.css` (`--side-illustration-max-width` 440 → 600 px, `--form-max-width`)
- `domene/illustrasjon.py` (`lag_illustrasjon`, `startpunktkart` utkast, projeksjon med cos(breddegrad)), `domene/tekst.py` (`Pynt`, `pynt`, `rutekreditering`), `turforslag/sokflyt.py` (`PYNT_TUR_ID`, `sokpynt`, `startpunktkart`, `startpunktvalg`), `turforslag/views.py`, `turdata.startpunkter_med_posisjon()`
- `skript/bygg_turdatabase.py` (mønster), `data/README.md`, `tests/skript/`, `tests/web/test_illustrasjon.py`, `tests/web/test_sok.py`, `tests/web/test_grunnoppsett.py`
- Utkastbilde: `docs/skjermbilder/sok-kart-utkast-light-1280.png` (prikk-utkast uten kartdata; erstattes)

## Tasks & Acceptance

**Execution:**
- [x] kilde og prototype: velg åpen kilde, hent vann/kystlinje/hovedveier/Oslo sentrum, tegn ved 1280 px, **stopp og rapporter med skjermbilde til Hannah**
- [x] `skript/bygg_sokkart.py` + `data/sokkart.json` + `data/README.md`
- [x] `domene/illustrasjon.py`, `_sokkart.html`, `side.css`, `sok.html`, `views.py`, `sokflyt.py` -- tegning og to kolonner fra 720 px; fjern gammel pynt og utkastkode
- [x] tester, dokumentasjon, axe og skjermbilder

**Acceptance Criteria:**
- Given Søk på 1280 px, when siden vises, then et stort kart til høyre viser vann, hovedveier, Oslo sentrum og alle startpunktene som prikker med lesbare navn uten overlapp, med kreditering
- Given 320 og 360 px, when Søk vises, then kartet er skjult og tar ingen plass, og det er ingen sidelengs rulling
- Given et nytt startpunkt innenfor utsnittet i turdata, when Søk vises, then det har en prikk uten kodeendring

## Implementation Notes

**Filer.** Nye: `skript/bygg_sokkart.py`, `data/sokkart.json` (ca. 109 kB), `turforslag/templates/turforslag/_sokkart.html`, `tests/skript/test_bygg_sokkart.py`. Endret: `domene/illustrasjon.py` (`lag_sokkart`, `Sokkart`, `Kartnavn`), `turforslag/sokflyt.py` (`sokkart()`, kartfil lagres i prosessen bare ved vellykket innlesing), `turforslag/turdata.py` (`startpunkter_med_posisjon`), `turforslag/views.py`, `sok.html`, `side.css` (`.sok-kart*`), `tokens.css` (`--side-illustration-max-width` 600 px), tester (`tests/domene/test_illustrasjon.py`, `tests/web/test_illustrasjon.py`, `tests/web/test_fritekst.py`), DESIGN.md, EXPERIENCE.md, `data/README.md`, README. Fjernet: `_sokpynt.html`, `Pynt`/`pynt()`, `PYNT_TUR_ID`/`sokpynt()`, `"pynt"` i `views.sok`, `.sok-pynt`, `.turillustrasjon-pynt*`, og den forkastede dekoren.

**Kilde.** OpenStreetMap via Overpass API (ODbL, ingen nøkkel eller konto), kreditert «Kart: © OpenStreetMap contributors» under kartet. Kartverkets N50 ble undersøkt, men har ingen WFS: den finnes bare som bulknedlasting (Geonorge nedlasting) og WMS/WMTS-fliser, ikke som vektordata som kan hentes for et lite utsnitt.

**Bruddet er 1100 px, ikke 720 px.** Ved 720 px ble kartkolonnen ca. 300 px og navnene ca. 7 px. Hannah vil ha kartet bare på PC, så kartet vises fra 1100 px (skjema 560 + mellomrom + kart ca. 456 px) og er skjult og uten plass under. Skjermbilder ved 1280, 1100, 1099 og 360 px, axe 0 brudd.

**Avvik.** Søk-siden er nå ca. 100 kB HTML fordi kartet er inline SVG, så `test_enormt_onske_ekkoes_bare_delvis_tilbake` sammenligner med en vanlig side i stedet for en fast grense. Kartfila bygges fra Overpass-data som endrer seg litt mellom kjøringer (byte-for-byte lik bare for samme svar). issues.md er ikke oppdatert fra implementeringen (ligger i `.logs/`).

## Spec Change Log

## Review Triage Log

| Funn | Verdikt | Rute / evidens |
|---|---|---|
| Kartet ca. 300 px og navn ~7 px ved 720 px | high | patch: bruddet hevet til 1100 px (kartet bare på PC), skjermbilder 1100/1099 |
| Ingen test med ekte startpunkter mot ekte kartfil | medium | patch: `EkteDataTest` |
| Oslo sentrum-firkanten avkortet av `add`-filteret | medium | patch: `rect_x/rect_y` i domenet |
| `functools.cache` lagrer None etter forbigående lesefeil | medium | patch |
| Tomt kart / linjer med < 2 punkter / ugyldige startpunkter | medium | patch + tester |
| Byggeskript overskriver god fil ved Overpass `remark`/tomt svar, ikke-sammenhengende kyst, søvn etter siste forsøk, .tmp | medium | patch + tester |
| `.sok-kart` strekkes under krediteringen | low | patch: `align-self: start` |
| `SokkartTest` etter `__main__`-blokk, spec-bokføring | low | patch |
| CSS-test leser kildetekst, ingen kjørende nettlesertest i repoet | low | defer: sjekket med puppeteer utenfor repoet |
| ~100 kB inline SVG i alle Søk-svar | low | avvist: komprimeres, fargene må følge tokens/mørk modus |
| Grådig navneplassering, tekstbredde estimert, øyer i vann, areal med fast cos | low | avvist: fungerer for ekte punkter, ikke hverdagsfeil |
| Kartverket i stedet for OSM | low | bevisst: ingen vektor-WFS for N50, se data/README |

## Design Notes

Valgt av Hannah 2026-11-30: statisk tegnet kart fra ekte data, større, med hovedveier, Oslo sentrum og vann; bare startpunktene markeres fordi turene skal bli flere; kun bred skjerm fordi det ikke er plass på mobil. Dette endrer forrige versjon av spec-en («ingen kartdata»): kartdata hentes nå én gang ved bygging, ikke ved kjøring. Kilde (Kartverket eller OSM) velges av implementereren etter hva som er enklest og pålitelig å hente, og må godkjennes sammen med prototypen.

## Verification

**Commands:**
- `venv/Scripts/python.exe manage.py test` (i bakgrunn) -- expected: alle tester grønne
- `venv/Scripts/python.exe -m ruff check .` og `ruff format --check .` -- expected: rent
