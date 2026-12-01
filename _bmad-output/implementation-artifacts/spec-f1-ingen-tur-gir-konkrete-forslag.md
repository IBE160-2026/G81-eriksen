---
title: 'Ingen tur: forslagene nevner sted og tid (brukertest F1)'
type: 'feature'
created: '2026-12-01'
status: 'in-review'
baseline_commit: 'db6421f6d70a5eb069589341fb5eeb77532c07f8'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/implementation-artifacts/spec-1-12-ola-far-hjelp-nar-ingen-tur-passer.md'
  - '{project-root}/docs/brukertest-resultat.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Brukertest F1: «Utsikt fra Grorud stasjon, 2,5 t» ga ingen tur, og forslagene hjalp lite. «Velg startpunkt» er en generell lenke som ikke sier at Vettakollen har en utsiktstur på 2 t 10, og «Prøv marka» sier ikke at turen blir flatere (Badedammen, 1 t 20). Turdatabasen har ingen bygbar utsiktstur ≤ 2,5 t som starter ≤ 500 m fra Grorud stasjon (ut.no-søk 2026-12-01), så dataene kan ikke rettes.

**Approach:** Forslagene i panelet «Ingen tur» (FR-8) blir konkrete: startpunktforslaget nevner stedet og kjøres direkte («Prøv fra Vettakollen»), og turtypeforslaget nevner tiden på beste tur («Prøv marka (1 t 20)»). Regler for når et forslag tas med og i hvilken rekkefølge er uendret.

## Boundaries & Constraints

**Always:** `velg_turer` og rangeringen er uendret. Et forslag tas bare med når det endrede søket gir `TREFF` (som i dag), og de tre feltene beholder rekkefølgen varighet, startpunkt, turtype, høyst tre forslag. Startpunktforslaget velges slik: startpunktet til den øverst rangerte turen når startpunktet fjernes («alle startpunkt»); gir det ikke treff, første annet startpunkt (sortert på id) som gir treff. Har det ingen treff, ingen forslag. Er det «alle startpunkt» som gir treff, men turen står på samme startpunkt som er valgt, tas det ikke med. Forslaget kjøres som POST via `endre_sok` med ny verdi `startpunkt` (id; tom = alle). Varighetsforslag («Prøv 3 timer») er uendret. Tid skrives som i resten av appen (`formater_varighet`/tilsvarende i `domene/tekst.py`). Ordlyd: «Prøv fra <startpunktnavn>» (eller «Prøv uten startpunkt» når «alle» foreslås), «Prøv <turtype> (<tid på øverst rangerte tur>)». Alle nye tekster er [ASSUMPTION] i Mikrotekst til Hannah godkjenner dem.

**Never:** Ikke endre turdata, nivåregler eller rangering. Ikke foreslå turer over nivåtaket. Ikke fjerne lenka «Endre søk». Ikke vis forslag ved `bare_over_nivatak` (egen blindvei, utsatt). Ikke bruk fritekst eller KI i forslagene.

## I/O & Edge-Case Matrix

| Scenario | Input / State | Expected Output / Behavior | Error Handling |
|----------|--------------|---------------------------|----------------|
| F1 | utsikt, Grorud, 150 min, grønt tak | Forslag: «Prøv fra Vettakollen» (gir Vettakollen–topp) og «Prøv marka (1 t 20)»; ingen tidsforslag | N/A |
| Klikk på startpunktforslag | POST felt=startpunkt, verdi=vettakollen | Nytt søk med Vettakollen, øvrige valg uendret | Verdi som ikke er et gjeldende forslag ⇒ `endre_sok` gir `None` (som i dag) |
| «Alle startpunkt» foreslås | Valgt startpunkt har ingen tur, alle gir treff | «Prøv uten startpunkt» (verdi tom) | N/A |
| Ingen startpunkt valgt | `startpunkt_id` er None | Ingen startpunktforslag (som i dag) | N/A |
| «Alle vist» | Alle treff vist | Forslag tas bare med når de gir en ny tur (som i dag) | N/A |

</frozen-after-approval>

## Code Map

- `domene/utvalg.py:174-255` -- `Endringsforslag` (felt, verdi, etikett, `er_lenke`) og `foresla_endringer`; startpunktforslaget er i dag en lenke (`FELT_STARTPUNKT`, tom verdi, «Velg startpunkt»). Gjør det til et vanlig forslag med startpunkt-id i `verdi`, fjern `er_lenke`-sondringen om den ikke lenger trengs, og la turtypeforslaget få tid fra øverst rangerte tur.
- `domene/tekst.py` -- tidsformat og startpunktnavn (`Tur.startpunkt_navn`, sjekk feltet i `domene/tur.py`).
- `turforslag/sokflyt.py:164-194` -- `_endringsforslag`/`endre_sok`: legg til gren for `FELT_STARTPUNKT` (`replace(sok, startpunkt_id=verdi or None)`); fjern `forslag.er_lenke`-hoppet.
- `turforslag/templates/turforslag/_tilstandspanel.html:37-55` -- alle forslag er POST-knapper; fjern lenkegrenen og oppdater kommentaren øverst.
- `tests/web/test_forslag.py` (~l. 880–940, 1055) og tester for `foresla_endringer` i `tests/domene/` -- oppdater forventet etikett («Velg startpunkt» → «Prøv fra …», «Prøv marka» → med tid), legg til F1-test med ekte data (`data/turer.geojson`) og tester for hvert matriserad.
- `_bmad-output/planning-artifacts/ux-designs/ux-G81-eriksen-2026-11-06/EXPERIENCE.md` -- Mikrotekst for endringsforslag: marker nye tekster [ASSUMPTION].
- Ikke endre: `velg_turer`, `data/*`, `bare_over_nivatak`-grenen (`sokflyt.py:168`).

## Tasks & Acceptance

**Execution:**
- [ ] `domene/utvalg.py`, `domene/tekst.py` -- startpunktforslag som nevner sted, turtypeforslag med tid
- [ ] `turforslag/sokflyt.py`, `_tilstandspanel.html` -- POST-forslag for startpunkt
- [ ] tester og `EXPERIENCE.md` -- oppdater og utvid; F1-test mot ekte data
- [ ] Kjør hele suiten og ruff; sjekk panelet lokalt i Chrome for F1-søket (utsikt, Grorud, 2,5 t)

**Acceptance Criteria:**
- Given utsikt, Grorud stasjon og 2,5 t, when ingen tur passer, then står det «Prøv fra Vettakollen» og «Prøv marka (1 t 20)», og ingen røde turer foreslås
- Given at brukeren klikker «Prøv fra Vettakollen», when søket kjøres, then vises Vettakollen–topp og andre valg er uendret
- Given hele suiten, when den kjøres, then består den

## Verification

**Commands:**
- `venv/Scripts/python.exe manage.py test` (bakgrunn, ~2 min) -- expected: alle består
- `venv/Scripts/python.exe -m ruff check .` og `ruff format --check .` -- expected: ingen feil

**Manual checks:**
- Hannah ser panelet for F1-søket og godkjenner tekstene.
