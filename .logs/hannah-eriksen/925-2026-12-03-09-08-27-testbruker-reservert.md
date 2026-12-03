# Testbruker reservert

## 2026-12-03 kl. 09:08 — Hannah Eriksen

### Oppgave
Hannah spurte om noe i appen kan forbedres mot sensorveiledningen utover planen. Resultatet ble en samlet sjekkliste (A1–A6), og A1 ble utført: `lastinn` kunne slette en ekte konto med e-posten `testbruker@example.com`.

### Plan
- Sjekkliste lagt til i `notater/sluttspurt-plan.md` (gitignorert, lokal), under «Tillegg 2026-12-03».
- A1: reservere e-posten (ingen migrering) i stedet for et nytt markeringsfelt.

### Resultat
- Gren `implementering/testbruker-reservert` fra `main`, commit `c866894`, PR #125 (pushet).
- `TESTBRUKER_EPOST` i `turforslag/models.py`; `LagKontoForm.lag_bruker` avviser den med samme melding som duplikat; `testbruker.les_og_valider` krever den e-posten.
- Nye tester i `tests/web/test_konto.py` og `tests/web/test_testbruker.py`; én eldre test justert. Hele suiten (1187) og ruff er grønne.
- `deferred-work.md` oppdatert (punktet fra story 3.4 avsluttet).

### Åpne punkter
- A2a–f (CheckConstraint, år i dato, paginering, framtidsdato i endret søk, admin-forsøksgrense, atomisk nivåheving), A3 (JS-test), A4 (correct-course for epics.md, lukke issues, reconcile/PRD §9), A6 (valgfritt) står i sjekklisten og er ikke gjort.
- Merge PR #125, sjekk produksjon (testbrukeren finnes etter bygg) og huk av A1 i sjekklisten.
