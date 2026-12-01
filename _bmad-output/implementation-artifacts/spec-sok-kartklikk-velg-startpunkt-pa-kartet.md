---
title: 'Søk: velg startpunkt ved å klikke på kartet'
type: 'feature'
created: '2026-12-01'
status: 'in-review'
baseline_commit: '251a990b408108c2fa1537a235400ab47bc8143c'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/implementation-artifacts/spec-sok-pynt-myk-bakgrunnsdekor.md'
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-G81-eriksen-2026-11-06/DESIGN.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Kartet over Oslomarka på Søk (bare ≥ 1100 px) viser startpunktene, men er bare pynt. Briefen/PRD skjøv «velge startpunkt ved klikk i kart» til senere; kartet finnes nå og gjør det billig.

**Approach:** Hver prikk og etikett på kartet blir en ekte lenke `?startpunkt=<id>`. Uten JS laster lenka Søk på nytt med startpunktet valgt; med JS setter den nedtrekksfeltet uten sidelasting og markerer valgt prikk. Nedtrekksfeltet er fortsatt den fullverdige veien (mobil og tastatur).

## Boundaries & Constraints

**Always:** Alt virker uten JS (AR-18). CSP uendret: ingen inline-skript og ingen `style=`; JS i en statisk fil fra `'self'` (utvid `forbedring.js`). Ukjent `?startpunkt=` ignoreres uten feil. Kartet er fortsatt skjult under 1100 px. Klikkflate minst 24 × 24 CSS-px (usynlig sirkel rundt prikken, `pointer-events: all`), synlig `:focus-visible` på sirkelen, hover og `cursor: pointer`. Valgt prikk har egen stil og `aria-current="true"`; endring i nedtrekksfeltet oppdaterer valgt prikk. Hver lenke har `aria-label` «Velg startpunkt <navn>». SVG-en mister `aria-hidden` og får `role="group"` med `aria-label` «Kart over startpunkter». Kartfarger bare via tokens (som i dag).

**Never:** Ikke skjult fokuserbart innhold (ingen `aria-hidden` med lenker i). Ikke flytt kartet eller endre kartdata, `bygg_sokkart.py` eller `sokkart.json`. Ikke start søk ved klikk (bare velg startpunkt). Ikke legg til kart på mobil.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Klikk med JS | Prikk «Lutvann» | Nedtrekk = lutvann, prikken markert, fokus til nedtrekket, andre felt urørt | N/A |
| Klikk uten JS | `GET /?startpunkt=lutvann` | Søk lastes med lutvann valgt, `#startpunkt`-ankeret | N/A |
| Klikk på valgt prikk | Prikken er valgt | Valget nullstilles til «Alle startpunkt» | N/A |
| Ukjent verdi | `?startpunkt=xyz` | Ignoreres, skjema som vanlig | Ingen feilmelding |
| Valg i nedtrekk | Bruker velger «Grorud stasjon» | Tilhørende prikk markeres | Ingen prikk for startpunkt utenfor utsnittet |
| `?sok=` og `?startpunkt=` | Begge satt | `?startpunkt=` vinner for startpunktfeltet, resten fra `?sok=` | N/A |

</frozen-after-approval>

## Code Map

- `turforslag/templates/turforslag/_sokkart.html` -- pakk prikk + etikett i `<a href="?startpunkt={{ p.id }}#startpunkt">`, usynlig treffsirkel, `aria-label`, `role="group"` på SVG, fjern `aria-hidden`.
- `turforslag/forms.py` (`SokForm`, ~l. 44–94) og `turforslag/views.py` (~l. 72–87) -- les `?startpunkt=` til `initial["startpunkt"]` hvis id finnes i `startpunkt_ider`.
- `turforslag/static/forbedring.js` (ES5, defer, lastes overalt) -- fang klikk på `.sok-kart a`, sett `select#startpunkt`, `change`-hendelse, fokus, `aria-current`; lytt på `change` for speiling; `preventDefault` bare når selecten finnes.
- `turforslag/static/css/side.css` (~l. 1562–1640) -- treffflate, hover, `:focus-visible`, valgt-stil. Behold markørene `/* Kart over Oslomarka` og `\n.sok-kart-hav` (test leser CSS med dem).
- `tests/web/test_illustrasjon.py` (~l. 170–270) -- `test_svg_er_pynt_...` forbyr `<a `/`href`/`aria-hidden`-motsatsen i SVG: omskriv til nye regler (lenker tillatt; fortsatt ingen `<script`, `style=`, `#`-farger, `<image`, `<title`). Nye tester for lenker, `aria-label`, `?startpunkt=` og ugyldig verdi (`tests/web/test_sok.py`).
- `EXPERIENCE.md:210` og `DESIGN.md:533,587` (`_bmad-output/planning-artifacts/ux-designs/ux-G81-eriksen-2026-11-06/`) -- «bare pynt, aria-hidden, ingen bildetekst» erstattes med interaktivt kart.
- `docs/uu-og-mobil-testplan.md` -- legg til kontrollpunkt for kartlenkene (tastatur, fokus, skjermleser).

## Tasks & Acceptance

**Execution:**
- [ ] `_sokkart.html`, `forms.py`, `views.py` -- lenker og `?startpunkt=` -- virker uten JS
- [ ] `forbedring.js`, `side.css` -- klikk, speiling, valgt-stil, treffflate, fokus
- [ ] `tests/web/*` -- oppdater og utvid tester
- [ ] `EXPERIENCE.md`, `DESIGN.md`, `docs/uu-og-mobil-testplan.md` -- oppdater regler og testplan
- [ ] Kjør suite og ruff; sjekk på bred skjerm i Chrome lokalt (ikke i prod): klikk, tastatur, fokusring

**Acceptance Criteria:**
- Given Søk ≥ 1100 px, when brukeren klikker en prikk eller etikett, then settes startpunktfeltet uten at andre felt endres
- Given JS er av, when brukeren klikker, then lastes Søk med startpunktet valgt
- Given tastatur, when brukeren tabber gjennom siden, then kan hver prikk nås, har synlig fokus og aktiveres med Enter
- Given hele suiten, when den kjøres, then består den, og CSP er uendret

## Verification

**Commands:**
- `venv/Scripts/python.exe manage.py test` (bakgrunn, ~2 min) -- expected: alle består
- `venv/Scripts/python.exe -m ruff check .` og `ruff format --check .` -- expected: ingen feil

**Manual checks:**
- Hannah ser kartet på bred skjerm: valgt-stil og klikkflate; produkteier godkjenner endringen av DESIGN/EXPERIENCE (kartet er ikke lenger bare pynt).
