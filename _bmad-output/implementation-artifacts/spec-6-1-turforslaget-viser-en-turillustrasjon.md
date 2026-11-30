---
title: 'Story 6.1 (P2): Turforslaget viser en turillustrasjon'
type: 'feature'
created: '2026-11-30'
status: 'done'
baseline_commit: 'e97cb845f2aba082011e86fc624e5ccfa622066b'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/planning-artifacts/epics.md'
  - '{project-root}/_bmad-output/implementation-artifacts/epic-6-context.md'
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-G81-eriksen-2026-11-06/DESIGN.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Turforslaget viser kart og «Kartet i tekst», men ingen enkel tegning av ruten og høydeprofilen som viser formen på turen før Ola går (FR-6, UX-DR12). Søk og Turoppsummering har heller ingen illustrasjon.

**Approach:** En ren funksjon i `domene/` regner ut en fast `viewBox` med rute og høydeprofil fra turdataene. Malene tegner den som inline SVG på serveren: som `figure` med `figcaption` på turforslaget, som pyntvariant på Søk (≥ 720 px) og som liten variant i Turoppsummering. Alle farger kommer fra CSS-klasser over tokenene.

## Boundaries & Constraints

**Always:**
- **Domene:** ny `domene/illustrasjon.py` (bare standardbiblioteket, krav-ID FR-6 i docstring), ren og deterministisk: samme tur gir samme tegning, uten database, nettverk eller klokke. Gir to flater som i mockupen `mockups/key-turforslag.html`: rute (`viewBox` 96×72) og profil (`viewBox` 300×76). Ruten: nord opp, lik målestokk på begge akser (lengdegraden × cos(breddegrad)), sentrert og tilpasset flaten, med startpunktet som prikk. Profilen: avstand på x, høyde på y innenfor flaten. Høyst 200 punkter per linje; første og siste punkt og profilens laveste og høyeste punkt er alltid med (nedsampling jevnt over indeks). Flat profil, tur-retur langs samme vei og ren nord–sør gir ingen deling på null og ligger innenfor `viewBox`. Færre enn to punkter i rute eller profil gir `None` (ingen figur, ingen tom flate).
- **Bildetekst:** «{Rundtur|Tur-retur}. Laveste punkt {l} moh, høyeste {h} moh.», bygget av `formater_form` og `laveste_og_hoyeste` i `domene/tekst.py` (samme tall som «Kartet i tekst», ingen ny avrunding). Formatet føres inn i `EXPERIENCE.md` › Mikrotekst som [ASSUMPTION] til produkteier godkjenner det (UX-DR31), og i `.logs/hannah-eriksen/issues.md`.
- **Visning:** nytt felt `illustrasjon` på `Turvisning` (`domene/tekst.py`, `None` = ingen figur), så turforslag, fragmentet etter «Nytt forslag» og turforslag fra historikken får den fra samme `_turvisning`. Ny delmal for tegningen. Plass 5 i `_forslag_innhold.html`: etter Formmerke, «Start: …», Faktarute og ut.no-lenke, før kartet. `<figure>` med `<figcaption>` og to SVG-er med `aria-hidden="true"` og `focusable="false"`, uten `<title>`, uten fargeverdier, `style`-attributter, skript, lenker eller eksterne ressurser (AR-17, CSP uten `style-src`). Dekor i profilens SVG: solen (`sun`) og åsene (`gradient-2`, `fill-opacity` .28 i CSS) er faste former; profilen har fyll `profile-fill` og en 3 px linje i `primary`; ruten er 3 px `primary`; startprikken `primary` med kant `surface`. Flaten er `surface-alt` med 1 px `border` og `rounded.md`. Tur-retur: ruten tegnes én gang og profilen viser den lagrede ene veien.
- **CSS:** klasser i `side.css` som bruker tokenene (mønster `.kart`, `.faktarute`); ingen faste høyder, ingen `overflow: hidden`; SVG-ene skalerer med bredden (`width: 100%`, `height: auto`) og beholder sideforholdet ved 320 og 360 px uten sidelengs rulling. Ved 1280 × 800 og 100 % zoom synes turnavn, Turtype-treff, Faktarute, Turillustrasjon og kartet uten rulling (DESIGN.md › folden); skjermbilder 1280 × 800 og 360 × 640 tas lokalt i Chrome (les DOM der skjermbilde på Leaflet-sider timer ut) og legges i `docs/`.
- **Søk:** pyntvariant til høyre for skjemaet (≥ 720 px, skjult under uten å ta plass), høyst `side-illustration-max-width` (440 px), `rounded.xl`, `aria-hidden="true"`, uten bildetekst. Tegner én fast tur, tur-ID i én konstant (velg en tur med rik rute og profil, f.eks. Nøklevann rundt). Finnes ikke turen, vises ingen pynt og ingen feil.
- **Turoppsummering** (Registrer gjennomført tur, Logg inn / Lag konto ved krav om konto): liten variant, uten bildetekst, `aria-hidden`. Der illustrasjonen står uten kart (Søk og Turoppsummering) står en krediteringslinje i `caption` etter turens `kilde`: «Rute: © Kartverket» eller «Rute: © OpenStreetMap contributors» med lenke (ikke-interaktiv SVG, lenken ligger i HTML utenfor SVG). Teksten er [ASSUMPTION] i Mikrotekst.
- **Kutt (AR-22):** uten illustrasjonen viser turforslaget kart og «Kartet i tekst» uten tomrom, Søk og Turoppsummering uten illustrasjon, og testene fra tidligere stories består uendret. Ingen endring i `Tur`, `data/turer.geojson`, byggeskriptet, `_kart.html` eller `kart.js`.
- **Tester** (krav-ID FR-6 på `def`): `tests/domene/test_illustrasjon.py` (punktene, lik målestokk, nedsampling ≤ 200 med min/maks/første/siste, flat profil, tur-retur, rett nord–sør, < 2 punkter gir `None`, determinisme); `tests/web/` (`figure`, `figcaption`, `aria-hidden`, `focusable`, ingen `<title>`/`style`/fargeverdier i SVG-en, plass 5 i `test_dom_rekkefolgen`, fragmentet, historikk, Søk og Turoppsummering, ingen figur for tur med < 2 punkter, ukjent pynt-tur gir ingen feil, CSP uten brudd). `tests/web/testturer.py` kan få en tur med nok punkter.
- **Dokumentasjon:** README (P2-tabellen), `sprint-status.yaml` (6-1 → in-progress/review), `epic-6-context.md` om den nevner 6.1 som planlagt, `[ASSUMPTION]`-linjer i issues.md.

**Never:**
- Ingen interaktivitet, ingen JavaScript for tegningen, ingen bilder eller eksterne ressurser. Ikke endre `laveste_og_hoyeste`/`kartbeskrivelse`. Ikke rør produksjon eller opprett kontoer der. Ikke bygg mørk modus (6.3); bruk bare klasser over tokenene.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| Vanlig tur | rute og profil med mange punkter | begge flater innenfor `viewBox`, ≤ 200 punkter, min/maks og ender med | N/A |
| Flat profil | laveste = høyeste | vannrett linje midt i flaten | ingen deling på null |
| Tur-retur / rett nord–sør | samme vei tilbake / ingen bredde | tegnes innenfor `viewBox` | ingen deling på null |
| For få punkter | rute eller profil < 2 punkter | ingen illustrasjon, ingen tom flate | resten av forslaget vises |
| Forslag, fragment, historikk | samme tur | samme figur på plass 5 | N/A |
| Søk, pyntvariant | ≥ 720 px / < 720 px / ukjent tur-ID | vist uten bildetekst / skjult / ingen pynt og ingen feil | N/A |
| Uten JS eller kartfliser | — | figuren vises (serverlaget) | N/A |

</frozen-after-approval>

## Code Map

- `domene/tekst.py` -- `laveste_og_hoyeste` (l.158), `formater_form` (~l.174), `kartbeskrivelse` (l.332), `Turvisning` (l.364), `_turvisning` (~l.440), `historikkvisning` (l.528): nytt felt og felles bruk
- `domene/tur.py` -- `Tur` (l.38: `geometry` (lon, lat[, høyde]), `hoydeprofil` (avstand_m, høyde_m), `form`, `startpunkt_lat/lon`, `kilde`), `Form`
- `turforslag/templates/turforslag/_forslag_innhold.html` -- plass 5, etter `a.ut-no`, før `_kart.html`; `_turoppsummering.html` finnes; `sok.html` får pynt
- `turforslag/static/css/tokens.css` (`--profile-fill`, `--sun`, `--gradient-2`, `--primary`, `--surface`, `--surface-alt`, `--border`, `--rounded-md`, `-dark`-par finnes) og `side.css` (`.kart` l.847, `.faktarute` l.734, `.infokolonne > * + *` l.614)
- `config/settings.py:98` `SECURE_CSP` (`default-src 'self'`, ingen inline style)
- `tests/domene/test_bare_standardbibliotek.py` (dekker ny modul), `tests/web/test_forslag.py` (`Rekkefolge`, `test_dom_rekkefolgen`), `tests/web/testturer.py` (testturer med 2 punkter)
- Mockup: `_bmad-output/planning-artifacts/ux-designs/ux-G81-eriksen-2026-11-06/mockups/key-turforslag.html` l.107–111 og 209–225 (dekorformer og klasser), `key-sok.html`

## Tasks & Acceptance

**Execution:**
- [x] `domene/illustrasjon.py` + `tests/domene/test_illustrasjon.py` -- ren funksjon, nedsampling, målestokk, kanttilfeller
- [x] `domene/tekst.py` -- `illustrasjon` og bildetekst på `Turvisning`
- [x] maler og `side.css` -- figur på plass 5, Søk-pynt, Turoppsummering, kreditering, ingen faste høyder
- [x] `tests/web/`, README, `sprint-status.yaml`, `EXPERIENCE.md` › Mikrotekst, issues.md, skjermbilder i `docs/`

**Acceptance Criteria:**
- Given en tur med rute og profil, when forslaget vises, then figuren står på plass 5 med bildetekst med samme tall som «Kartet i tekst»
- Given en tur med færre enn to punkter, when forslaget vises, then ingen figur og ingen tomrom
- Given 360 px bredde, when forslaget vises, then ingen sidelengs rulling og illustrasjonen skalerer

## Implementation Notes

- Gjort: `domene/illustrasjon.py`, felt og bildetekst i `domene/tekst.py`, maler (`_illustrasjon_svg`, `_turillustrasjon`, `_sokpynt`, `_illustrasjon_kreditering`), CSS i `side.css`, tester (`tests/domene/test_illustrasjon.py`, `tests/web/test_illustrasjon.py`, plass 5 i `test_dom_rekkefolgen`), README, sprint-status (review), EXPERIENCE.md › Mikrotekst og issues.md.
- Avvik: `PYNT_TUR_ID` og `sokpynt()` ligger i `turforslag/sokflyt.py`, ikke i `views.py`, fordi `ViewsLagdelingTest` forbyr domene-import i views. Figuren ligger i `.infokolonne-topp` (DOM før kartet).
- Verifisert: hele testsuiten (1092) grønn, `ruff check` og `ruff format --check` rene. Test mot ekte turdata sjekker at pynt-turen finnes og gir illustrasjon.
- Chrome 1280 x 800 (lokal runserver): figuren synes uten rulling, ingen CSP-brudd i konsollen, ingen `style=`. Skjermbilder i `docs/skjermbilder/6-1-*`.
- puppeteer-core mot lokal runserver, 360 x 640 og 320 x 568: scrollWidth = innerWidth på Søk, turforslag og Turoppsummering (ingen sidelengs rulling). Pynten er skjult (`display: none`) under 720 px. SVG-sideforhold 1,334 og 3,948 (viewBox 1,333 og 3,947). Figurbredde 324 px (360) og 288 px (320) på turforslaget, 290 og 254 px i Turoppsummering.

## Spec Change Log

## Review Triage Log

| Funn | Verdikt | Rute / evidens |
|---|---|---|
| Kommentar i `_sokpynt.html` peker til views.py | low | patch (rettet) |
| Ingen test binder `PYNT_TUR_ID` til ekte turdata | medium | patch: test med `lastinn` |
| Rutens første/siste punkt etter nedsampling testes tautologisk | medium | patch: skjerpet test |
| Skjermbilde/måling 360 × 640 mangler | medium | patch: puppeteer, ingen sidelengs rulling ved 360/320 |
| Spec-status/Implementation Notes tomme | low | patch |
| `rutekreditering` faller tilbake til Kartverket | low | avvist: `kilde` er alltid `turrutebasen` (Kartverket) |
| `:has()` uten fallback | low | avvist: støttet i alle nettlesere i matrisen |
| NaN/inf i geometri eller profil | false | data kommer fra byggeskriptet, ikke fra bruker |
| `sokpynt()` kan feile og ta ned Søk | low | avvist: ren oppslag i lastet turdata |
| Duplisert SVG-geometri, `dict`-kwargs, CSS-literaler, re-indent, issues.md-lenke | low | avvist (stil) / lenke legges inn i loggen |
| Kreditering uten figur for skjermleser | low | avvist: kreditering er lenketekst, pynt er bevisst `aria-hidden` |

## Design Notes

Hullene fra kartleggingen er avgjort etter mockupen: to SVG-er side om side (rute 96×72, profil 300×76) med solen og åsene som faste dekorformer bak profilen; én vei i profilen ved tur-retur; Søk og Turoppsummering hører med fordi acceptansekriteriene i epics.md krever dem (samme komponent, én mål).

## Verification

**Commands:**
- `venv/Scripts/python.exe manage.py test` (i bakgrunn, ~100 s) -- expected: alle tester grønne
- `venv/Scripts/python.exe -m ruff check .` og `ruff format --check .` -- expected: rent

**Manual checks:**
- Lokal Chrome-sjekk 1280 × 800 og 360 × 640: figuren synes uten rulling (les DOM om skjermbilde timer ut), ingen CSP-brudd i konsollen.
