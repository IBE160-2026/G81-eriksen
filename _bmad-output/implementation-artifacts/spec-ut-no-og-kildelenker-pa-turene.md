---
title: 'Lenke til ut.no eller kilden på alle turer'
type: 'feature'
created: '2026-11-30'
status: 'done'
baseline_commit: '129828034ee07c42f116a7599f5022a2c045ea3c'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/data/README.md'
  - '{project-root}/docs/kontroll-turdatabasen.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Bare 4 av 15 turer har «Se turen på ut.no», fordi story 1.7 tok bort lenker der ut.no-forslaget ikke følger samme rute. Hannah vil at hver tur har en lenke til ut.no, eller til der ruten er hentet fra (FR-6, deferred-work).

**Approach:** Fyll inn `ut_no_url` for turer der et ut.no-forslag er funnet og kontrollert (research 2026-11-30: `rundtur-ulsrudvann` → `https://ut.no/turforslag/114629161` SAMME; `dalivann-rundt` → `https://ut.no/turforslag/1111493523` TROLIG SAMME, krever rutekontroll). Turer uten ut.no-lenke (alle øvrige) får en lenke til kilden: Turrutebasen hos Kartverket/Geonorge.

## Boundaries & Constraints

**Always:**
- **ut.no-lenker:** `rundtur-ulsrudvann` legges inn. `dalivann-rundt` legges inn bare hvis implementereren åpner `https://ut.no/turforslag/1111493523` i Chrome (skillen claude-in-chrome, egen fane, bare lesing) og bekrefter at ruten følger samme start (Gjettum) og runde som vår linje (kontrollmåte som i `docs/kontroll-turdatabasen.md`: lengde ±15 %, samme start og hovedpunkter); avviker den, står `ut_no_url` tom og det føres i kontrolldokumentet. Ingen andre ut.no-adresser (ikke gjett). `data/kurateringsliste.toml` og `data/turer.geojson` oppdateres likt (felt `ut_no_url`), byggeskriptet kjøres ikke mot nettet; en test sikrer at toml og geojson er enige om `ut_no_url`. `data/README.md` og `docs/kontroll-turdatabasen.md` oppdateres (hvem, når, vurdering SAMME/TROLIG SAMME, ± lengde).
- **Kildelenke:** for turer uten `ut_no_url` viser turforslaget en lenke på samme plass som ut.no-lenken (etter Faktarute, før Turillustrasjon): «Se rutedataene hos Kartverket ↗» (med skjult tekst « (åpnes hos Kartverket)») til Turrutebasen på Geonorge. Implementereren åpner Geonorges side for Turrutebasen i Chrome og bruker adressen som faktisk viser datasettet; finnes den ikke eller er usikker, brukes `https://www.kartverket.no/api-og-data/vilkar-for-bruk` fra `rutekreditering` i `domene/tekst.py`. Lenken følger turens `kilde` (`rutekreditering(kilde)`: Kartverket eller OpenStreetMap contributors) og bruker samme CSS-klasse som `.ut-no` (ingen nye fargeverdier, mørk modus følger tokens). Turer med `ut_no_url` får bare ut.no-lenken. Teksten er [ASSUMPTION] i `EXPERIENCE.md` › Mikrotekst og issues.md.
- **Visning:** gjelder turforslag, fragment etter «Nytt forslag» og turforslag fra historikk (felles `_forslag_innhold.html` og `Turvisning`). Felt for kilde-URL og tekst ferdig formatert i `domene/tekst.py`. Lenkene er vanlige `<a>` med `rel="noopener"`, ≥ 44 px høyde som ut.no-lenken.
- **Tester:** `tests/domene/test_tekst.py` (kildelenke etter `kilde`, ingen kildelenke når `ut_no_url` er satt), `tests/web/` (ut.no-lenke for tur med url; kildelenke for tur uten; ikke begge; fragmentet og historikk; plass 5 uendret), toml/geojson-samsvar. Eksisterende tester består (rett kun forventninger som hevdet «ingen lenke» for turer uten url).
- **Dokumentasjon:** `README.md` ved behov, `.logs/hannah-eriksen/issues.md` ([ASSUMPTION]), fjern/avslutt punktet i `deferred-work.md` ved å legge til en avsluttende linje (ikke slett).

**Never:**
- Ikke legg inn ut.no-adresser som ikke er åpnet og lest. Ikke endre ruter, geometri, nivå, tid eller tur-ID-er. Ikke kjør `bygg_turdatabase` mot nettet. Ikke rør produksjon.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Tur med ut.no-url | `ut_no_url` satt | «Se turen på ut.no» som før, ingen kildelenke | N/A |
| Tur uten ut.no-url | tom `ut_no_url`, `kilde` turrutebasen | «Se rutedataene hos Kartverket» på samme plass | N/A |
| Tur fra OSM | tom `ut_no_url`, `kilde` osm | kildelenke til OpenStreetMap | N/A |
| Dælivann | rutekontroll bestått / ikke bestått | ut.no-lenke / ingen ut.no-lenke og kildelenke | begrunnelse i kontrolldokumentet |
| Fragment og historikk | samme tur | samme lenke | N/A |

</frozen-after-approval>

## Code Map

- `data/kurateringsliste.toml` (`ut_no_url`, l.18/31/46 …), `data/turer.geojson` (`properties.ut_no_url`), `data/README.md`, `docs/kontroll-turdatabasen.md` (l.8, 26–44)
- `domene/tekst.py` -- `Turvisning` (`ut_no_url` l.397/498), `rutekreditering` (l.361–365: «Kartverket» / «OpenStreetMap contributors» med URL)
- `turforslag/templates/turforslag/_forslag_innhold.html` l.48–50 (`.ut-no`-lenken), `side.css` (`.ut-no`)
- `skript/bygg_turdatabase.py` (leser `ut_no_url` fra toml; ikke kjør mot nett), `tests/skript/test_bygg_turdatabase.py`, `tests/domene/test_tur.py`, `tests/web/testturer.py`, `tests/web/test_forslag.py`

## Tasks & Acceptance

**Execution:**
- [x] `data/` + `docs/kontroll-turdatabasen.md` -- ut.no-lenker (Ulsrudvann, Dælivann etter kontroll) og samsvarstest
- [x] `domene/tekst.py` + `_forslag_innhold.html` + `side.css` -- kildelenke for turer uten ut.no-url
- [x] tester, `EXPERIENCE.md`, issues.md, `deferred-work.md`-avslutning

**Acceptance Criteria:**
- Given en tur med `ut_no_url`, when turforslaget vises, then «Se turen på ut.no» står der og ingen kildelenke
- Given en tur uten `ut_no_url`, when turforslaget vises, then en lenke til kilden (Kartverket) står på samme plass
- Given alle 15 turer, when et forslag vises, then hver tur har nøyaktig én slik lenke

## Implementation Notes

Filer: se git diff (data, docs, README, domene/tekst.py, mal, tester, EXPERIENCE.md, deferred-work.md). issues.md ikke skrevet.

Chrome-sjekk 2026-11-30: ut.no 1111493523 åpnet og lest (5,0 km rundtur, Gjettum, 164 mot 54 hm). Lokal sjekk desktop, lys modus.

Geonorge-adresse (åpnet): `https://kartkatalog.geonorge.no/metadata/d1422d17-6d95-4ef1-96ab-8af31744dd63`.

Dælivann ble tatt ut etter review: TROLIG SAMME, men ikke lagt inn (høydeforskjell uavklart). 5 ut.no-lenker, 10 kildelenker.

## Spec Change Log

## Review Triage Log

| Funn | Verdikt | Rute / evidens |
|---|---|---|
| Dælivann-lenke hviler på skjønn (164 mot 54 hm) | medium | patch: tatt ut, kan legges inn senere |
| «Nøyaktig én lenke»-test sjekker bare en alltid sann verdi | medium | patch: Turvisning for alle 15 ekte turer, 5 ut.no + 10 kilde |
| URL-format og Geonorge-host ikke testet | low | patch: `test_adresseformat` |
| Spec/oppgaver/notater tomme | low | patch |
| OSM-lenke peker til /copyright, ukjent `kilde` faller til OSM/Kartverket | low | avvist: ingen tur har OSM som kilde |
| Blank/ugyldig `ut_no_url` i data | low | avvist: data styres av oss og testes |
| `rel="noopener"`, fixture-antakelser, lengde ±15 % vs. tidligere ±2 %, tellefeil i deferred-work | low | avvist (stil) / dokumentert |
| Kildelenken peker til datasettet, ikke ruten | low | bevisst, står i spec og Mikrotekst [ASSUMPTION] |

## Design Notes

Research (Chrome, 2026-11-30): 11 turer sjekket. SAMME: Ulsrudvann (114629161, 1,7 km mot vår 1,65). TROLIG SAMME: Dælivann (1111493523, 5,0 km mot 4,93, men 164 hm mot våre 54, derfor rutekontroll). Grorud–Badedammen (115654) er +28 % (går også til Steinbruvann) og legges ikke inn. Ingen treff: Nordmarksrunden, Frognervassdraget, Sognsvann–Brekke, Grorud–Grefsenkollen. Annen rute: Frognerseteren–Skjennungstua (ski/Skådalen), Østmarksetra–Mariholtet (Ellingsrud), Kolsåstoppen (Steinskogen), Vettakollen-rundtur. Kildelenken peker til datasettet, ikke til den enkelte ruten.

## Verification

**Commands:**
- `venv/Scripts/python.exe manage.py test` (i bakgrunn) -- expected: alle tester grønne
- `venv/Scripts/python.exe -m ruff check .` og `ruff format --check .` -- expected: rent

**Manual checks:**
- Lokal Chrome-sjekk av ett turforslag med og ett uten ut.no-lenke (lys og mørk, 360 px), uten kall mot produksjon.
