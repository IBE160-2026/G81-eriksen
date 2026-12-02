# Sluttspurt: oppfølging av brukertest, opprydding og refleksjonsrapport

## 2026-12-01 — Hannah Eriksen

### Oppgave
Fortsette 6.2 og ta opp oppgaver fra brukertesten og «versjon 2», og så sette opp og gjennomføre en sluttspurt mot 15.12 satt opp mot sensorveiledningen.

### Plan
- Plan i 8 punkter (minne `sluttspurt-plan-g81`, lokal `notater/sluttspurt-plan.md`): 1 README, 2 KI-styring, 3 manuell KI-test, 4 ekte utstyr, 5 sprint-status, 6 åpne punkter, 7 refleksjonsrapport, 8 PRD-avstemming.

### Resultat
- Merget til main (PR-er): #110 og #111 (tur 16–24, 24 turer, alle med ut.no-treff), #112 (kartklikk for startpunkt), #113 (F2: tekst ved registrering frem i tid), #114 (F1: konkrete forslag ved «ingen tur»), #115 (README), #116 (KI-styring, `docs/ki-styring.md`), #117 (kart utvidet vestover), #118 (opprydding: sprint-status, issues, deferred-work), #119 (PRD §9 og endringslogg 1.16).
- Neon-grener ryddet (Hannah ba om det); Vercel-preview for #115 redeployet.
- Refleksjonsrapport: utkast i `docs/refleksjonsrapport.md` på gren `implementering/refleksjon` (6 commits, ikke pushet): faktadelene (1, 2, 3, 8) skrevet fra logger og git, vurderingene (4–7) har belegg og 22 `[DIN REFLEKSJON]`-markører. Svar fra Hannah innarbeidet: Bård Pettersen er faglærer, Oslo valgt fordi hun bor rett utenfor Oslo, Claude i VS Code som utviklingsmiljø, brief-oppfølgingen skrevet med Claude under hennes rammer, testkontoen i prod (usikker på om agenten spurte).

### Åpne punkter
- Refleksjonsrapporten: student-ID/e-post i seksjon 1, alle `[DIN REFLEKSJON]`-markører (4–7, personlig refleksjon 7.4 skrives av Hannah alene), `[MANGLER KILDE]` (ordrette prompter, om agenter har lest `.env`, bruk av bmad-retrospective), ordtelling og fjerning av utkastnotatet. Push + PR når Hannah ber om det.
- `docs/ki-styring.md` eksempel 6 har en uferdig markering `[Hannah: fyll inn …]` som må fylles eller fjernes.
- Punkt 3 i planen: manuell KI-test med nøkkel (Hannah kjører), fyll ut `docs/ki-testplan.md`.
- Punkt 4: ekte mobil og skjermleser (6.6 del 2), Safari og Chrome Android og forrige versjoner (6.8 del 4), README på macOS/Linux, siste test- og axe-runde på endelig commit.
- Hannah godkjenner [ASSUMPTION]-tekstene (inkl. F1/F2-tekster), kartet på bred skjerm (#112, #117), koordinater for Lutvann, Vestmarksetra og Ellingsrud.
- Frist 15.12.2026.
