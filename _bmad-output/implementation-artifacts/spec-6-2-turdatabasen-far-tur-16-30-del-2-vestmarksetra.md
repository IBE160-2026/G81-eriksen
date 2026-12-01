---
title: 'Turdatabasen får tur 16–30, del 2: Vestmarksetra, Ellingsrud og Lauvtjern'
type: 'feature'
created: '2026-11-30'
status: 'in-review'
baseline_commit: '17a4d114061e3838627bd5019cf6f5018e9fbb70'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/implementation-artifacts/epic-6-context.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-6-2-turdatabasen-far-tur-16-30-del-1-lutvann.md'
  - '{project-root}/data/README.md'
  - '{project-root}/docs/kontroll-turdatabasen.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Turdatabasen har 18 turer etter del 1 (PR #110). Story 6.2 (P2) skal gi opptil 30, og hver ny tur MÅ stemme med et ut.no-turforslag og ha `ut_no_url`.

**Approach:** Legg til seks turer (nr 19–24), prøvebygd mot ut.no-linja (≥ 93 % overlapp begge veier, lengde innen ±8 %): to nye startpunkter (Vestmarksetra med tre turer, Ellingsrud med to) og Lauvtjern fra eksisterende Lutvann. Hvert nytt startpunkt legges til med alle sine turer i samme commit. Flere turer (opptil 30) tas senere hvis det finnes flere bygbare ut.no-turer.

## Boundaries & Constraints

**Always:** Eksisterende tur-ID-er og turer endres ikke; `turer.geojson` endres bare med tillegg (sjekk `git diff`). Navn skrives for hånd. Oppføringene under brukes slik de står, med ut.no-adressen som `ut_no_url`. Første punkt ≤ 500 m fra startpunktet. Kontrollrader og ut.no-overlapp føres med dato i `docs/kontroll-turdatabasen.md`. Sammensetningstesten består. Tall i README, `data/README.md` og dokumentene oppdateres (24 turer).

**Never:** Ingen tur uten ut.no-treff. Ikke Sæteren Gård (1112157278 og 115932 er nesten samme rute), Skar (bare én bygbar tur), Alna (start 1,07 km fra Grorud stasjon), Skar–Tømtehyttene (120 m hull) eller Haukåsen. Ingen koblinger over 10 m. Ikke endre `lastinn`.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Nye turer | Seks oppføringer | `turer.geojson` får bare disse seks; `lastinn` oppretter dem og startpunktene | N/A |
| Startpunkt på kartet | Vestmarksetra (lon 10.434) og Ellingsrud | Ligger innenfor `BBOX` (vestkant 10.43) og står i Søk uten kodeendring | Utenfor `BBOX` ⇒ regenerer `sokkart.json` |

</frozen-after-approval>

## Code Map

- `data/kurateringsliste.toml` -- nye `[[tur]]` under `# --- Vestmarksetra ---` og `# --- Ellingsrud ---`; Lauvtjern under Lutvann; oppdater kommentaren øverst.
- `tests/skript/test_sammensetning.py` -- ut.no-sjekkene leser fra data (del 1); kjør og se at sammensetningen (flertall grønn/blå, unntakslista) fortsatt stemmer.
- `tests/domene/test_illustrasjon.py` -- startpunktantall (nå «minst 6»).
- `data/README.md`, `README.md` (turantall, «8 av 18 med ut.no»), `docs/kontroll-turdatabasen.md`, `docs/rent-miljo-test.md`, `docs/historikk-og-sporbarhet.md` -- tall og kontrollrader.
- `data/turer.geojson` -- `python -m skript.bygg_turdatabase` (krever nett).
- `skript/bygg_sokkart.py` -- `BBOX` (10.43, 59.78, 10.95, 60.10); Vestmarksetra ligger 220 m fra vestkanten.

Prøvebygde oppføringer (job-tmp `del2a`/`del2b`):

```toml
[[tur]]
id = "furuholmen-gupu"
navn = "Furuholmen og Gupu"
form = "rundtur"
turtyper = ["marka"]
rutenummer = ["osl", "30251701", "30251702", "F_20170323_01", "F_20190823_01"]
ut_no_url = "https://ut.no/turforslag/1112322"
startpunkt = { id = "vestmarksetra", navn = "Vestmarksetra", lat = 59.8884, lon = 10.4340 }

[tur.rutepunkter]
fra = [59.88582, 10.42770]
via = [[59.880275, 10.437316], [59.878324, 10.426738], [59.868427, 10.410423], [59.880168, 10.40381], [59.883094, 10.410466], [59.882033, 10.421383]]

[[tur]]
id = "vestmarksetra-skaugumsasen"
navn = "Vestmarksetra–Skaugumsåsen"
form = "tur-retur"
turtyper = ["marka"]
rutenummer = ["osl"]
ut_no_url = "https://ut.no/turforslag/1112202090"
startpunkt = { id = "vestmarksetra", navn = "Vestmarksetra", lat = 59.8884, lon = 10.4340 }

[tur.rutepunkter]
fra = [59.88621, 10.42782]
via = [[59.87173, 10.44488]]
til = [59.86146, 10.44404]

[[tur]]
id = "kattas-haugsvollen"
navn = "Kattås og Haugsvollen"
form = "rundtur"
turtyper = ["marka"]
rutenummer = ["osl", "os1", "F_20180828_01", "F_20230926_03"]
ut_no_url = "https://ut.no/turforslag/115217"
startpunkt = { id = "vestmarksetra", navn = "Vestmarksetra", lat = 59.8884, lon = 10.4340 }

[tur.rutepunkter]
fra = [59.89065, 10.44035]
via = [[59.894708, 10.427649], [59.894106, 10.41905], [59.90111, 10.41661], [59.90134, 10.39897], [59.89060, 10.41946]]

[[tur]]
id = "lauvtjern"
navn = "Lauvtjern"
form = "tur-retur"
turtyper = ["marka"]
rutenummer = ["F_20170614_01"]
ut_no_url = "https://ut.no/turforslag/115856"
startpunkt = { id = "lutvann", navn = "Lutvann", lat = 59.9207, lon = 10.8750 }

[tur.rutepunkter]
fra = [59.92438, 10.87143]
via = [[59.91321, 10.89194]]
til = [59.91232, 10.89722]

[[tur]]
id = "ellingsrud-mariholtet"
navn = "Mariholtet fra Ellingsrud"
form = "tur-retur"
turtyper = ["marka"]
rutenummer = ["F_20170614_01"]
ut_no_url = "https://ut.no/turforslag/116809"
startpunkt = { id = "ellingsrud", navn = "Ellingsrud", lat = 59.9327, lon = 10.9115 }

[tur.rutepunkter]
fra = [59.93106, 10.91075]
via = [[59.90889, 10.91392]]
til = [59.89146, 10.90777]

[[tur]]
id = "ellingsrud-prekestol"
navn = "Djevelens prekestol fra Ellingsrud"
form = "tur-retur"
turtyper = ["marka"]
rutenummer = ["F_20170614_01", "F_20210730_01", "F_20170717_01", "osl"]
ut_no_url = "https://ut.no/turforslag/1112261690"
startpunkt = { id = "ellingsrud", navn = "Ellingsrud", lat = 59.9327, lon = 10.9115 }

[tur.rutepunkter]
fra = [59.93438, 10.91209]
via = [[59.91937, 10.91731], [59.91218, 10.89753], [59.92627, 10.89293]]
til = [59.93274, 10.88252]
```

| Tur | Lengde vår / ut.no | Overlapp vår/ut.no | Opp/ned | Nivå | Tid | Start→første punkt |
|---|---|---|---|---|---|---|
| `furuholmen-gupu` | 7,14 / 7,19 km | 100 / 99,8 % | 180/180 | blå | 170 min | 453 m |
| `vestmarksetra-skaugumsasen` | 3,36 / 3,30 km | 99,5 / 99,4 % | 165/43 | grønn | 170 min | 422 m |
| `kattas-haugsvollen` | 8,20 / 7,72 km | 99,2 / 100 % | 288/288 | blå | 215 min | 433 m |
| `lauvtjern` | 2,53 / 2,51 km | 100 / 100 % | 150/24 | grønn | 130 min | 455 m |
| `ellingsrud-mariholtet` | 4,76 / 4,73 km | 100 / 100 % | 90/56 | grønn | 200 min | 188 m |
| `ellingsrud-prekestol` | 7,39 / 7,32 km | 100 / 100 % | 233/254 | blå | 380 min | 189 m |

Lengdene er én vei mot ut.no-linja (som er enveis for tur-retur). Alle er `marka`. Startpunkt `vestmarksetra` (59.8884, 10.4340) er et punkt midt mellom de tre startene, gjettet fra rutenoder.

## Tasks & Acceptance

**Execution:**
- [ ] `data/kurateringsliste.toml` -- Vestmarksetra-turene i én commit, Ellingsrud-turene i én, Lauvtjern i én -- AR-4
- [ ] `data/turer.geojson` -- bygg på nytt; diff bare tillegg
- [ ] `docs/kontroll-turdatabasen.md` -- kontrollrader og ut.no-overlapp med dato
- [ ] `README.md`, `data/README.md`, `docs/*` -- tall (24 turer, ut.no-antall, startpunkt per tur)
- [ ] Kjør hele suiten og ruff

**Acceptance Criteria:**
- Given de seks turene, when byggeskriptet kjøres, then endres `turer.geojson` bare med dem
- Given hele suiten, when den kjøres, then består den
- Given Søk, when Vestmarksetra eller Ellingsrud velges, then gis en tur fra det startpunktet med ut.no-lenke
- Given README-søket og testbrukeren, when `lastinn` er kjørt, then er Nøklevann rundt fortsatt først

## Verification

**Commands:**
- `venv/Scripts/python.exe -m skript.bygg_turdatabase` -- expected: ok, diff bare tillegg
- `venv/Scripts/python.exe manage.py test` (bakgrunn, ~2 min) -- expected: alle består
- `venv/Scripts/python.exe -m ruff check .` -- expected: ingen feil

**Manual checks:**
- Hannah sjekker koordinatene for Vestmarksetra og Ellingsrud og rutene mot Kartverket og ut.no i PR-en.
