# Registrering frem i tid (brukertest F2)

## 2026-12-01 — Hannah Eriksen

### Oppgave
Hannah ville ta opp «registrere tur frem i tid» (F2 fra brukertesten: T3 søkte for 29. nov, men måtte registrere med dagens dato).

### Plan
- Kartlegging (agent): fremtidige datoer avvises i `RegistreringForm` (forms.py) og med `max` på datofeltet; nivåregler, preferanse, søk og historikk leser alle registreringer uten datofilter. Alternativ A (tydeligere tekst), B (tillate N dager frem med filter og «Planlagt»), C. Hannah valgte A.

### Resultat
- Gren `implementering/registrer-frem-i-tid` fra main 251a990. Feilmelding ved fremtidig dato: «Du kan bare registrere turer du har gått. Velg i dag eller en tidligere dato.» Hint ved datofeltet: «Bare turer du har gått: i dag eller tidligere». `EXPERIENCE.md` og testene oppdatert.
- `tests.web` 514 tester OK, ruff OK. Ingen regler endret (FR-16 står som før).

### Åpne punkter
- Hannah godkjenner de to tekstene ([ASSUMPTION], Mikrotekst).
- B (planlagte turer) er ikke gjort. Skal det gjøres, må nivåregler, utvalg, fremgangslinje og historikk filtrere fremtidige rader ett sted (`domeneregistreringer`) og FR-16 endres.
- Ikke pushet; PR når Hannah ber om det.
