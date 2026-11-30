---
title: 'Story 6.3 (P2): Siden følger mørk modus på enheten'
type: 'feature'
created: '2026-11-30'
status: 'done'
baseline_commit: 'cb769a1df4aeb57e5b38c9e48e1fef1c88b359dc'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/planning-artifacts/epics.md'
  - '{project-root}/_bmad-output/implementation-artifacts/epic-6-context.md'
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-G81-eriksen-2026-11-06/DESIGN.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Siden er alltid lys. Ola som har mørk modus på enheten får en skarp lys side, selv om `-dark`-tokenene allerede står definert og ubrukt i `tokens.css` (NFR-9, UX-DR1, UX-DR32).

**Approach:** Koble `-dark`-tokenene til de vanlige tokenene i én `@media (prefers-color-scheme: dark)`-blokk i `tokens.css` og sett `color-scheme: light dark`. Ingen komponent får egne mørke verdier, ingen bryter, ingen JavaScript, ingen lagring. Kartet er unntaket: fliser og alt oppå dem følger `map-*`-tokens og er likt i begge modi.

## Boundaries & Constraints

**Always:**
- **tokens.css:** `:root { color-scheme: light dark }` og én mørk blokk `@media (prefers-color-scheme: dark) { :root { --x: var(--x-dark); … } }` for hvert token som har et `-dark`-par (bakgrunner, tekst, primary, accent, kanter, status, profile-fill, sun, gradient, `level-*` med `level-*-on-dark`). `map-*`-tokenene får **ikke** par og er uendret. Oppdater toppkommentaren («er bare definert»). Lys modus ser ut som før (NFR-9).
- **Alle sider** får mørk modus via `base.html`, også 404, 500 og CSRF-feil. `<meta name="color-scheme" content="light dark">` i `<head>` (ingen lys blink ved første innlasting). Ingen inline `<style>`, `style=`, skript eller `style-src` (AR-17, CSP). Endring av enhetsinnstilling følger live uten innlasting.
- **Nivåmerke:** Svart får `box-shadow: inset 0 0 0 1.5px var(--text-muted)` i den mørke blokken i `side.css` (`.nivamerke-svart`, bruker `text-muted` som er koblet til `text-muted-dark`; ingen fargeverdi). Øvrige nivåmerker bytter via tokens.
- **Kart:** fliser uendret (ingen `filter`, ingen invertering, Leaflet uendret). Alt oppå fliser bruker `map-*`: rutelinje, startmarkør, «Kartet i tekst»-lenke, «Vis hele ruten», zoom, målestokk, Kreditering, fokusring og `.kart-hint`. Lasteflaten `.kart-lastes` og meldingen `.kart-melding` («flisene lastes ikke») ligger ikke oppå fliser og bruker vanlige tokens (`surface`/`text`) så de følger mørk modus. `.kart`/`.kart-flate` (flaten bak fliser) bruker vanlige tokens. Ingen `-dark`-token oppå fliser. `kart.js` endres ikke.
- **Turillustrasjon, logomerke, Turtypekort, Bekledningstips:** følger tokens via eksisterende klasser uten egne mørke regler. Legg til mørk regel bare hvis en test eller kontrastmåling viser at tokenbyttet ikke holder.
- **Kontrast (DESIGN.md › Colors, kolonnen Mørk):** tekst minst 4,5:1, fokusring, feltkanter og profillinje minst 3:1, på Søk, Turforslag, Tilstandspanel, Logg inn/Lag konto med feil, Registrer tur med feil, Historikk og Konto. Rett tokenverdier i `tokens.css` bare hvis målingen viser brudd og DESIGN.md›Colors-tabellen er fasit.
- **Tester:** `tests/web/test_grunnoppsett.py` `test_tokens_css_har_bare_root` oppdateres til å tillate nøyaktig én `prefers-color-scheme: dark`-blokk i tillegg til `:root`. Nye tester: hvert `-dark`-par er koblet i den mørke blokken; ingen `map-*` er koblet; `color-scheme` er satt i `:root` og i `<meta>` på alle sider (inkl. feilsider); kontrast for mørke par mot DESIGN.md-tabellen (gjenbruk `mal.kontrast` fra `tests/skript/`); `#…`, `rgb(…)`, `hsl(…)` finnes bare i tokens.css (finnes allerede, behold). Krav-ID NFR-9 på `def`. Eksisterende tester for lys modus består uendret.
- **Kutt (AR-22):** uten storyen er siden alltid lys og `-dark`-tokenene står ubrukt.
- **Dokumentasjon:** README (P2-tabellen), `sprint-status.yaml` (6-3 → in-progress/review), skjermbilder av begge moduser i `docs/skjermbilder/` (Søk, Turforslag med kart, Historikk, en feilvisning; lokal runserver og puppeteer med `emulateMediaFeatures` utenfor repoet, ingen kall mot produksjon), UU-sjekk med axe i mørk modus (axe-core via npm utenfor repoet, som i 6.6 del 1) og resultat i `docs/uu-og-mobil-resultat.md`.

**Never:**
- Ingen manuell bryter, ingen JavaScript, ingen lagret innstilling, ingen `theme-color`, ingen endring av `favicon.svg` (fast i begge modi). Ikke endre `kart.js`, Leaflet, turdata eller byggeskript. Ikke rør produksjon eller opprett kontoer der.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Mørk enhet | `prefers-color-scheme: dark` | alle sider bruker `-dark`-verdiene | N/A |
| Lys enhet | `light` eller ingen preferanse | uendret fra i dag | N/A |
| Bytte underveis | enhetsinnstilling endres | siden følger live uten innlasting | N/A |
| Kart, mørk | fliser lastet | fliser uendret, `map-*` oppå dem | N/A |
| Fliser lastes ikke | feil/tidsavbrudd | `.kart-melding` følger mørk modus og er lesbar | N/A |
| Feilside | 404/500/CSRF | mørk modus som øvrige sider | N/A |
| Nivåmerke Svart | mørk modus | synlig innkant i `text-muted` | N/A |

</frozen-after-approval>

## Code Map

- `turforslag/static/css/tokens.css` (167 linjer, ett `:root`; `-dark`-par for background, surface, surface-alt, text, text-muted, primary, on-primary, accent, accent-2, accent-soft, border, input-border, focus-ring, success, info, warning, error, profile-fill, sun, gradient-1–4 og `level-*`; `map-*` uten par ca. l.77–82)
- `turforslag/static/css/side.css` -- `.nivamerke-*` (l.665–683), `.kart`/`.kart-flate` (l.850–862), `.kart-melding` (1051–1090), `.kart-lastes` (1097–1111), `.kart-hint` (1117–1136), `.illu-*`/`.turillustrasjon*` (1456–1570); ingen harde fargeverdier (0 treff)
- `turforslag/templates/base.html` l.4–13 (`<head>`, ingen color-scheme-meta); `404.html`, `500.html`, `403_csrf.html` arver fra den
- `tests/web/test_grunnoppsett.py` -- `TokensTest.test_tokens_css_har_bare_root` (l.312–316, MÅ endres), `test_farger_og_turniva_har_dark_par` (323), `test_kartlag_har_ikke_dark_par` (329), `test_ingen_fargeverdier_utenfor_tokens_css` (345), `deklarasjoner_for`/`regler`
- `tests/skript/test_mal_kartfarger.py` -- `mal.kontrast`, `mal.kontrasttabell` (kontrastfunksjoner å gjenbruke)
- `config/settings.py:99–106` CSP (`default-src 'self'`, `img-src 'self' cache.kartverket.no`, ingen `style-src`)
- DESIGN.md › Colors (kontrasttabell, linje ~453–487), `docs/uu-og-mobil-testplan.md` og `docs/uu-og-mobil-resultat.md`

## Tasks & Acceptance

**Execution:**
- [x] `turforslag/static/css/tokens.css` + `base.html` -- mørk blokk, `color-scheme`, meta
- [x] `turforslag/static/css/side.css` -- Svart-innkant, kartflater som følger tokens (`.kart-lastes`, `.kart-melding`, bak fliser), `.kart-hint` uendret på `map-*`
- [x] `tests/web/test_grunnoppsett.py` og nye tester -- se Always
- [x] kontrast- og axe-måling i mørk modus, skjermbilder, README, `sprint-status.yaml`, `docs/uu-og-mobil-resultat.md`, issues.md

**Acceptance Criteria:**
- Given mørk enhet, when en side vises, then bakgrunn, tekst og komponenter bruker `-dark`-verdiene uten egne fargeverdier i komponenter
- Given mørk enhet og kartet, when kartet vises, then fliser og alt oppå dem er likt som i lys modus
- Given lys enhet, when en side vises, then den er uendret fra før

## Implementation Notes

- Filer: `tokens.css` (`color-scheme` og én mørk blokk med 31 par), `base.html` (meta), `side.css` (Svart-innkant, `.kart-melding`/`.kart-lastes` på `surface`/`text`, `primary` på lenken, `focus-ring`/`surface` på fokus i meldingen), `tests/web/test_grunnoppsett.py`, README, `sprint-status.yaml` (review), `docs/uu-og-mobil-resultat.md`, `docs/skjermbilder/6-3-*`.
- Verifisert: hele testsuiten og ruff grønne; axe i mørk modus uten brudd på alle skjermene i resultatdokumentet; CSP målt separat med CSP på uten brudd (Søk, Turforslag, Lag konto og Logg inn med feil, 404, Historikk, Konto); lys modus uendret.
- Avvik: ingen tokenverdier rettet (alle mørke kontrastpar holder). `.logs/` og `issues.md` føres av koordinatoren. CSP ikke målt for Registrer med feil, Bekreft sletting og Tilstandspanelet. Ingen ekte enhet testet.

## Spec Change Log

## Review Triage Log

| Funn | Verdikt | Rute / evidens |
|---|---|---|
| Lenkefarge/fokusring i kartmelding ikke testet | medium | patch: test |
| Statusfarger (success/info/warning/error) uten kontrasttest | medium | patch: test, alle 8 par holder |
| 403-test sjekker ikke statuskode | low | patch |
| «Ingen CSP-brudd» målt med CSP av | medium | patch: målt på nytt med CSP på, 0 brudd; dokumentet rettet |
| Axe ikke kjørt på Registrer tur med feil, Historikk med rader, Tilstandspanel, Bekreft sletting | medium | patch: kjørt, 0 brudd |
| Oppgaver/notater i spec tomme | low | patch |
| Kartmelding/lasteflate kan ligge over delvis lastede fliser | low | avvist: acceptansekriteriet sier ikke oppå fliser; melding vises ved feil uten fliser |
| Hardkodede kontrasttall, runding | low | avvist: DESIGN.md er fasit |
| Lys modus ikke piksel-lik (#fff → #fffefa i overlegg) | low | avvist: innenfor intensjonen, følger surface-token |
| Utskrift/forced-colors/prefers-contrast i mørk modus | low | avvist: utenfor scope |
| Gradient/sun/accent uten kontrasttest | low | avvist: ikke i DESIGN.md-tabellen |
| Safari/Firefox/ekte enhet ikke testet | low | åpent punkt (6.6 del 2, 6.8 del 4) |
| Skjermbildesett ujevnt, Svart-merke på andre flater, filnavn | low | avvist |

## Design Notes

Avgjort uten produkteier fordi Ola ikke merker det: `.kart-hint` er oppå fliser og blir på `map-*`, mens `.kart-lastes` og `.kart-melding` følger acceptansekriteriet («ikke oppå fliser») og bruker vanlige tokens; flaten bak fliser følger mørk modus; `favicon.svg` og `theme-color` er utenfor (ingen krav). Kontrastkrav er tabellen i DESIGN.md, ikke alle tenkelige kombinasjoner.

## Verification

**Commands:**
- `venv/Scripts/python.exe manage.py test` (i bakgrunn, ~100 s) -- expected: alle tester grønne
- `venv/Scripts/python.exe -m ruff check .` og `ruff format --check .` -- expected: rent

**Manual checks:**
- Puppeteer lokalt med `prefers-color-scheme: dark`: skjermbilder, axe uten feil, ingen CSP-brudd; lys modus uendret (sammenlign skjermbilder).
