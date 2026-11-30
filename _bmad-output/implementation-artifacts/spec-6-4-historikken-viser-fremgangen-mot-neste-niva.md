---
title: 'Story 6.4 (P2): Historikken viser fremgangen mot neste nivå'
type: 'feature'
created: '2026-11-30'
status: 'done'
baseline_commit: '93b413bd71938dc9c3f581f12b94f839462bec3e'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/planning-artifacts/epics.md'
  - '{project-root}/_bmad-output/implementation-artifacts/epic-6-context.md'
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-G81-eriksen-2026-11-06/DESIGN.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Historikk viser tabellen over gjennomførte turer, men ikke at Ola er på vei mot et høyere turnivå. Han vet ikke at tre lette turer på nivået hans gir blå turer neste gang (FR-17.1, FR-19).

**Approach:** En ren funksjon i `domene/niva.py` regner ut fremgangen fra `NivaStatus` og `brukt_heving`: underveis, målet nådd eller ingen linje. En formatter i `domene/tekst.py` lager teksten. `historikk.html` viser den som én vanlig linje under h1 (eller under suksessmeldingen), beregnet fra registreringene ved hver lasting.

## Boundaries & Constraints

**Always:**
- **Domene:** ny ren funksjon (f.eks. `fremgang(status, brukt_heving)` i `domene/niva.py`) uten database, nettverk eller klokke. Den gjenbruker `TURER_PER_HEVING` og `nivaheving`-logikken og gir et utfall med tellerverdi og nivå. Ingen nye felt i `NivaStatus`. Målet nådd: `antall_hevinger > brukt_heving` og ingen sperre; «nivået» i teksten er det nye grunnnivået (blå etter tre lette grønne). Underveis: ingen ubrukt heving, ingen sperre, grunnnivå under svart og teller 1 eller 2. Ingen linje: aktiv sperre, grunnnivå svart, teller 0 uten ubrukt heving, `antall_hevinger < brukt_heving`, eller tom historikk (Tilstandspanel som før). Ved to eller flere ubrukte hevinger vises samme målet nådd-tekst.
- **Tekst** (`domene/tekst.py`, nivåord bøyd med `nivaord` fra 3.3; konstanter etter mønsteret `NIVATAK_TITTEL_GRONN`): målet nådd «Tre grønne turer som føltes lette – godt gått! 🎉 Neste gang kan du få blå turer.» (🎉 i `<span aria-hidden="true">`); underveis teller 2: «Du har gått 2 av 3 grønne turer som føltes lette. Etter én til foreslår jeg blå turer først neste gang du søker.»; teller 1: «… 1 av 3 … Etter to til …». «Etter to til» er [ASSUMPTION] og føres i `EXPERIENCE.md` › Mikrotekst og issues.md til produkteier har godkjent det. Ingen tekst lover lengre eller vanskeligere turer enn søket faktisk gir.
- **Visning:** `<p class="historikk-fremgang body-lg">` i `historikk.html` rett under h1, eller under Melding (suksess) etter registrering, før tabellen. Ingen `aria-live`, ingen `role=status`, ingen fokus (fokus blir på suksessmeldingen). Avstand `spacing.3` fra meldingen og `spacing.5` til tabellen i `side.css` (bare tokens, ingen fargeverdier; mørk modus følger gratis).
- **Beregning:** fra registreringene ved hver lasting (`vurder_bruker`), ikke fra søketilstanden. Historikk-viewet lagrer ikke `brukt_heving`. Linjen forsvinner når hevingen er brukt i et søk (`brukt_heving` oppdateres i søkeflyten) og kommer tilbake som «underveis» etter nye lette turer på det nye grunnnivået.
- **SM-C1:** tredje lette tur → målet nådd → neste søk har `nivaheving=True` og ingen tur over nivåtaket.
- **Testbruker:** etter `lastinn` viser Historikk målet nådd (grønt → blått) før første søk, og linjen er borte etter README-søket. README nevner dette (FR-21). Ingen endring i `testbruker.py` med mindre seedingen ikke gir dette.
- **Tester** (krav-ID FR-17.1 og FR-19 på `def`): `tests/domene/` for hver variant og kanttilfelle (teller 0, 1, 2, målet nådd, to ubrukte hevinger, sperre, svart, `antall_hevinger < brukt_heving`, tom historikk); `tests/web/` for plassering (under h1, under suksessmeldingen, før tabellen), ingen `aria-live`/`role=status`/fokus, aria-hidden på 🎉, ingen linje ved tom historikk (Tilstandspanel), og testbrukeren. Eksisterende Historikk-tester består uendret.
- **Kutt (AR-22):** uten storyen har Historikk ingen linje og ingen tom plass.
- **Dokumentasjon:** README (P2-tabellen og testbrukerens linje), `sprint-status.yaml` (6-4 → in-progress/review), `EXPERIENCE.md` › Mikrotekst («Etter to til» som [ASSUMPTION]), issues.md.

**Never:**
- Ikke endre `vurder_historikk`, `NivaStatus`, `nivaheving`, `_melding.html`, tabellen eller `.historikk-fot`. Ikke lagre noe fra Historikk-viewet. Ikke rør produksjon eller opprett kontoer der.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Målet nådd | `antall_hevinger > brukt_heving`, ingen sperre | «Tre grønne … Neste gang kan du få blå turer.» | N/A |
| Underveis, 2 | teller 2, ingen ubrukt heving | «Du har gått 2 av 3 … Etter én til …» | N/A |
| Underveis, 1 | teller 1 | «… 1 av 3 … Etter to til …» | N/A |
| Sperre / svart | aktiv sperre eller grunnnivå svart | ingen linje, ingen tom plass | N/A |
| Teller 0 | ingen ubrukt heving | ingen linje | N/A |
| Heving brukt | `brukt_heving` = `antall_hevinger` | ingen linje | N/A |
| Tom historikk | ingen registreringer | Tilstandspanel som før | N/A |
| Etter registrering | suksessmelding | linjen under meldingen, fokus på meldingen | N/A |

</frozen-after-approval>

## Code Map

- `domene/niva.py` -- `TURER_PER_HEVING` (l.16), `NivaStatus` (l.38–45), `vurder_historikk` (l.64–103), `nivaheving` (l.106–109); ny `fremgang`
- `domene/tekst.py` -- `nivaord` (l.116), `_NIVAORD` (l.38), konstantmønster `NIVATAK_TITTEL_GRONN` (l.123), `Historikkrad`/`historikkrad` (l.661/677); ny `fremgangstekst`
- `turforslag/views.py` `historikk()` (l.351–358), `turforslag/registrering.py` `historikk` (l.71), `vurder_bruker`/`historikkvisning` (l.103); `models.py:55` `brukt_heving`
- `turforslag/templates/turforslag/historikk.html` (mellom `{% if registrert %}` og `{% if rader %}`), `_melding.html` (uendret)
- `turforslag/static/css/side.css` l.1394–1466 (`.historikk`, `.historikk .melding` margin l.1399, `.historikk-fot`), tokens `--spacing-3`, `--spacing-5`, `--body-lg-*`
- `turforslag/testbruker.py` l.157–193 (`brukt_heving = max(antall_hevinger-1, 0)`), `tests/web/test_testbruker.py`, `tests/web/test_registrering.py` (`HistorikkTest` l.261), `tests/domene/test_niva.py`, `tests/domene/test_tekst.py`
- EXPERIENCE.md l.176–177 (Mikrotekst for fremgang; mockupen `key-historikk.html` er ikke autoritativ)

## Tasks & Acceptance

**Execution:**
- [x] `domene/niva.py` + `domene/tekst.py` + domenetester -- funksjon, utfall og tekster
- [x] `views.py`, `historikk.html`, `side.css` -- visning uten live-region
- [x] `tests/web/`, README, `EXPERIENCE.md`, `sprint-status.yaml`, issues.md

**Acceptance Criteria:**
- Given tre lette turer på grunnnivået uten brukt heving, when Historikk vises, then målet nådd-teksten står under h1
- Given to av tre lette turer, when Historikk vises, then «2 av 3»-teksten står der
- Given sperre, svart grunnnivå eller tom historikk, when Historikk vises, then ingen linje og ingen tom plass

## Implementation Notes

- `fremgang()` gir `Fremgang` (variant, teller, niva, neste_niva); `tekst.fremgangstekst()` gir `Fremgangstekst(foran, pynt, etter)` så 🎉 kan stå i `aria-hidden`. Linjen regnes i `registrering.fremgangstekst(bruker)` ved hver lasting.
- `.melding:has(+ .historikk-fremgang)` gir `spacing.3` fra meldingen. `.historikktabell-region` fikk `position: relative` etter nettlesersjekken, fordi `.skjult-tekst` ga sidelengs rulling ved 360 px (fantes fra før). Resultatene står i `docs/uu-og-mobil-resultat.md` § 6, skjermbilder i `docs/skjermbilder/6-4-*`.
- SM-C1 er dekket gjennom søket i `tests/web/test_niva_sok.py` (`FremgangSokTest`).
- `issues.md` (i `.logs/`) er ikke oppdatert; «Etter to til» er fortsatt [ASSUMPTION].

## Spec Change Log

## Review Triage Log

| Funn | Verdikt | Rute / evidens |
|---|---|---|
| SM-C1 ikke dekket gjennom søket | medium | patch: `FremgangSokTest` |
| Negativ margin i CSS er skjør | low | patch: `:has(+ .historikk-fremgang)` |
| Kommentar «Godkjent» dekker uklarhet om «Etter to til» | low | patch |
| Nettlesersjekk (lys/mørk, 1280/360, axe) mangler | medium | patch: gjort, 0 axe-brudd; avdekket eksisterende sidelengs rulling ved 360 px (skjult tekst i tabellcelle), rettet med `position: relative` på `.historikktabell-region` |
| issues.md-linje mangler | low | føres i sesjonsloggen |
| Dobbel spørring (`historikk` + `vurder_bruker`) / stale `brukt_heving` | low | avvist: lesing ved hver lasting er kravet; ingen skrivning |
| Stille klamping ved inkonsistent tilstand, negativ `brukt_heving` | low | avvist: ikke nåbar via appen |
| Hardkodede tallord, test-detaljer, README-lengde, docstrings | low | avvist (stil) |
| Målet nådd skjuler fremgang etter heving | low | bevisst (acceptansekriteriene) |

## Design Notes

Hullene fra kartleggingen er avgjort etter acceptansekriteriene: bare lette turer på grunnnivået teller (som i `vurder_historikk`), så «Du har gått 2 av 3 grønne turer som føltes lette» er riktig; flere ubrukte hevinger gir samme målet nådd-tekst; svart nevnes i målet nådd; linjen forsvinner helt til neste lette tur på det nye grunnnivået.

## Verification

**Commands:**
- `venv/Scripts/python.exe manage.py test` (i bakgrunn, ~100 s) -- expected: alle tester grønne
- `venv/Scripts/python.exe -m ruff check .` og `ruff format --check .` -- expected: rent

**Manual checks:**
- Lokalt (runserver, SQLite): testbrukeren viser målet nådd før første søk og ingen linje etter README-søket; sjekk mørk og lys modus, 360 px. Ingen kall mot produksjon.
