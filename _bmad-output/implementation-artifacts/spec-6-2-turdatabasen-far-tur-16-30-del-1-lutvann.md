---
title: 'Turdatabasen får tur 16–30, del 1: Lutvann og Sognsvann-midtpunktet'
type: 'feature'
created: '2026-11-30'
status: 'in-review'
baseline_commit: 'e9f802b514335161a000c6211343f9fbb820e68f'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-6-context.md'
  - '{project-root}/data/README.md'
  - '{project-root}/docs/kontroll-turdatabasen.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Turdatabasen har 15 turer. Story 6.2 (P2) skal gi flere, og hver ny tur MÅ stemme med et ut.no-turforslag og ha `ut_no_url` (Hannahs krav). Av 38 målte ut.no-turer dekkes bare noen få av Turrutebasen; ingen av de fem 1.7-kandidatene har ut.no-treff.

**Approach:** Første omgang legger til tre turer (nr 16–18): Fottur rundt Lutvann (ut.no 115659), Fottur til Lutvann (115716) og Oslos geografiske midtpunkt fra Sognsvann (1112172880). Lutvann blir nytt startpunkt med to turer i samme commit. Byggeskriptet får grense på 30 turer, og tester som forutsetter 15 turer eller 5 ut.no-lenker leses fra dataene. Flere turer tas i senere omganger, opptil 30.

## Boundaries & Constraints

**Always:** Eksisterende tur-ID-er endres aldri, og `turer.geojson` endres bare med de nye turene (sjekk `git diff`). Navn skrives for hånd. Hver ny tur har ≥ 90 % av linja innen 30 m av ut.no-linja og omvendt (målt 2026-11-30) og lengde innen ±15 %. Kartkontroll og høydesammenligning føres med dato i `docs/kontroll-turdatabasen.md`. Sammensetningstesten består. Lutvann-turene legges til sammen i én commit (nytt startpunkt, minst to turer); midtpunktet i egen commit. Startpunktkoordinaten for Lutvann sjekkes mot kartet før merge.

**Never:** Ingen tur uten ut.no-treff. Ingen koblinger over 10 m. Ikke `lastinn`-endringer. Ikke tur 117052387 (Haukåsen): Turrutebasen har 36 m hull midt mellom segmenter. Ikke Sognsvann rundt (115076), Vettakollen-turene (1112212346, 118737) eller Sæteren Gård (1112157278, bare én tur der).

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Nye turer | Tre oppføringer i lista | Bare de tre kommer til i `turer.geojson`; `lastinn` oppretter dem og startpunktet Lutvann | N/A |
| Over 30 turer | Lista har > 30 `[[tur]]` | Byggeskriptet stopper, fila urørt | Exit 1 |
| Startpunkt | Lutvann på Søk | Står i lista og på kartet uten kodeendring | Sjekk `BBOX` i `skript/bygg_sokkart.py` |

</frozen-after-approval>

## Code Map

- `data/kurateringsliste.toml` -- nye `[[tur]]`: `# --- Lutvann ---` (nytt) og under Sognsvann; oppdater «15 turer»-kommentaren øverst.
- `skript/bygg_turdatabase.py` -- `MAKS_TURER = 30`, stopp i `bygg()` (~l. 512); bygger alle turer på nytt.
- `tests/skript/test_sammensetning.py` -- `UtNoLenkeTest`: fast dict med 5 adresser og `assertEqual(...,5)`/`10` leses fra dataene; formatkravet beholdes.
- `tests/skript/test_bygg_turdatabase.py` -- test for grensen på 30.
- `data/README.md`, `README.md` (l. 15, 47, 53), `docs/rent-miljo-test.md:15`, `docs/historikk-og-sporbarhet.md:80`, `docs/kontroll-turdatabasen.md` -- tall, tabeller, kontrollrader.
- `skript/bygg_sokkart.py` + `data/sokkart.json` -- sjekk at Lutvann ligger innenfor kartutsnittet (regenerer bare om nødvendig).
- Ikke endre: `turforslag/management/commands/lastinn.py`.

Prøvebygd (job-tmp `lut\forslag.toml`, ikke lagt inn):
- `lutvann-rundt` (115659): rundtur, rutenr `F_20170614_01`, fra `[59.92036, 10.87555]`, via `[[59.91756, 10.88274], [59.90129, 10.87674], [59.90361, 10.87458], [59.91288, 10.87193]]`; 4,97 km (ut.no 5,31, −6 %), 216/216 m, grønn, 140 min, overlapp 100/94,5 %, 0 % to ganger.
- `lutvann-fottur` (115716): tur-retur, `F_20170614_01`, fra `[59.92438, 10.87143]` til `[59.91815, 10.88247]`; 1,08 km én vei (ut.no 1,06), grønn, 50 min, overlapp 100 %.
- `sognsvann-midtpunkt` (1112172880): tur-retur, `["F_20170630_01","osl"]`, fra `[59.969176, 10.731676]` til `[59.982029, 10.740419]`; 1,55 km (ut.no 1,44, +7 %), grønn, 65 min, overlapp 93/100 %.
- Startpunkt `{ id = "lutvann", navn = "Lutvann", lat = 59.9207, lon = 10.8750 }` (gjettet fra rutenoder; 49 m til første punkt på rundturen, 455 m til fotturen).
- Alle tre er `marka`, ingen topp/utsikt, så `UNNTAK_GRONN_UNDER_2_T` er uendret. Lutvann får akkurat to turer, uten margin.

## Tasks & Acceptance

**Execution:**
- [ ] `skript/bygg_turdatabase.py` + test -- grense på 30 turer
- [ ] `tests/skript/test_sammensetning.py` -- les ut.no-adresser og antall fra dataene
- [ ] `data/kurateringsliste.toml` -- Lutvann-turene i én commit, midtpunktet i en annen
- [ ] `data/turer.geojson` -- bygg på nytt (krever nett); diff bare tillegg
- [ ] `docs/kontroll-turdatabasen.md` -- kartkontroll, høyder og ut.no-overlapp med dato
- [ ] `README.md`, `data/README.md`, `docs/*` -- oppdater tall; sjekk README-søket etter `lastinn`

**Acceptance Criteria:**
- Given de nye turene, when byggeskriptet kjøres, then endres `turer.geojson` bare med dem
- Given hele suiten, when den kjøres, then består den og ingen test forutsetter 15 turer
- Given Søk, when Lutvann velges, then gis en Lutvann-tur med kart og ut.no-lenke
- Given README-søket og testbrukeren, when `lastinn` er kjørt, then er Nøklevann rundt fortsatt først, og 3.4-testene består

## Verification

**Commands:**
- `venv/Scripts/python.exe -m skript.bygg_turdatabase` -- expected: ok, diff bare tillegg
- `venv/Scripts/python.exe manage.py test` (bakgrunn, ~100 s) -- expected: alle består
- `venv/Scripts/python.exe -m ruff check .` -- expected: ingen feil

**Manual checks:**
- Lutvann-koordinaten og rutene sammenlignes med Kartverkets kart og ut.no; Hannah bekrefter i PR-en.
