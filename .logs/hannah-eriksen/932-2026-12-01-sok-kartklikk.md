# Søk: velg startpunkt ved å klikke på kartet

## 2026-12-01 — Hannah Eriksen

### Oppgave
Hannah spurte om noe fra «versjon 2» i briefen kunne tas inn uten mye jobb. Valgt: velge startpunkt ved klikk i kartet (PRD: «kartklikk for startpunkt (senere)»).

### Plan
- Spec: [spec-sok-kartklikk](../../_bmad-output/implementation-artifacts/spec-sok-kartklikk-velg-startpunkt-pa-kartet.md), godkjent av Hannah. Gren `implementering/sok-kartklikk` fra main 251a990.

### Resultat
- Prikk + etikett på Søk-kartet er lenker `?startpunkt=<id>#startpunkt` (virker uten JS); `forbedring.js` (`startpunktKart`) setter nedtrekket, markerer valgt prikk (`aria-current`, klasse `sok-kart-valgt`), nullstiller ved nytt klikk og speiler `change`. `SokForm`/`views.py` leser `?startpunkt=` (ukjent id ignoreres, vinner over `?sok=`). Usynlig treffsirkel r=16, fokus- og hover-stil, SVG har `role="group"`, `aria-hidden` fjernet.
- Testene omskrevet/utvidet (`test_illustrasjon.py`, `test_sok.py`); `EXPERIENCE.md`, `DESIGN.md` og `docs/uu-og-mobil-testplan.md` (nytt punkt 13) oppdatert.
- Hele suiten 1181 tester OK, ruff check og format OK (kjørt av hovedsesjonen). Spec `in-review`.

### Åpne punkter
- Hannah ser kartet på bred skjerm (≥ 1100 px) og godkjenner klikkflate, valgt-stil og fokusring (Chrome-vinduet lot seg ikke gjøre bredt nok; ikke sett visuelt). Mulig dobbel fokusring (global `:focus-visible` på `<a>` + sirkelring).
- Produkteier godkjenner endringen av DESIGN/EXPERIENCE (kartet er ikke lenger bare pynt).
- Tastatur-/skjermlesertest av kartlenkene inngår i UU-runden (testplan punkt 13).
- Ikke pushet; PR når Hannah ber om det.
