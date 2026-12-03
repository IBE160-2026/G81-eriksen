# Status for avstemmingene mot PRD-en

Dato: 2026-12-03. Sluttspurt A4 («PRD §9 og reconcile»). De fire avstemmingene ble skrevet 2026-11-06, da PRD-en var v1.0 og v1.1. PRD-en er siden endret til v1.17. Denne filen sier hva som er lukket, hva som ble rettet i dag, og hva som bevisst står åpent.

**Metode:** hvert funn med alvorlighet middels eller høy, eller markert som mangler eller delvis dekket, ble sjekket mot `prd.md`, `addendum.md` og endringsloggen. Kontrollen ble gjort av en skrivebeskyttet kartlegging, og de påstandene som betyr noe, ble kontrollert i kildene (`prd.md`, `EXPERIENCE.md`, `_forslag_innhold.html`, `tjenester/ki/prompt.py`) før noe ble endret.

## Oversikt

| Avstemming | Funn | Lukket | Åpent da | Lukket nå | Bevisst åpent |
|---|---|---|---|---|---|
| `reconcile-brief.md` | 13 | 13 | 0 | – | 0 |
| `reconcile-research.md` | 13 | 13 | 0 | – | 0 |
| `reconcile-sensorveiledning.md` | 12 | 10 | 2 | 2 | 0 |
| `reconcile-ux.md` | 37 | 32 | 5 | 4 | 1 (se under) |

## De syv som var åpne, og hva som ble gjort

| # | Funn | Avgjørelse | Hvor |
|---|---|---|---|
| 1 | UX §2 punkt 6: gjester får ikke vite at KI ikke får personopplysninger, og forklaringspanelet har bare tre punkter | **Rettet.** Fjerde punkt i forklaringspanelet, hjelpetekst under fritekstfeltet, rettet personverntekst på Konto. Sjekken viste at ønsket sendes ordrett til KI, så teksten på Konto lovet for mye | PR #134, PRD FR-12 og NFR-5, `EXPERIENCE.md` Mikrotekst |
| 2 | UX §3 punkt 7: rekkefølgen i forklaringspanelet er ulik i PRD og `EXPERIENCE.md` | **Rettet.** PRD-en følger `EXPERIENCE.md` og appen: data, tid, KI, hva som sendes | PR #134, FR-12 |
| 3 | UX avvik 15 og §3 punkt 8: tekster merket [ASSUMPTION] er ikke godkjent | **Bevisst åpent.** §10 sier at de ikke blokkerer noe, og de godkjennes av produkteier i én runde. Tekstene som er godkjent underveis (Historikk-datoen, sidevelgeren, KI-åpenhet), er merket som godkjent | `EXPERIENCE.md` Mikrotekst, PRD §10 |
| 4 | UX §2 punkt 7: «finne igjen turer jeg likte» har ingen krav | **Rettet.** §2.1 sier «finne igjen turer jeg har gått». Historikken viser dem med fornøydhet, og de kan åpnes igjen. Sortering etter fornøydhet er et åpent UX-punkt, ikke et krav | PRD §2.1, `EXPERIENCE.md` åpne punkter |
| 5 | Sensorveiledning G3: NFR-2 har ingen verifiseringsmetode | **Rettet.** NFR-2 sier at automatiske tester dekker dobbel innsending og feil input (SM-2). Testene finnes (engangstoken, ugyldig sidenummer, databaseregler) | PRD NFR-2 |
| 6 | Sensorveiledning G10: ikke alle FR-er har «Gjelder UJ-x» | **Lukket med begrunnelse.** Sporbarheten går via sporingstabellen fra briefens suksesskriterier (§9) og NFR-6 (commits og PR-er viser til FR- og NFR-ID) | PRD §9, NFR-6 |
| 7 | Uoverensstemmelse: NFR-3 sier 360 px, NFR-4 sier reflow ved 320 px | **Rettet.** NFR-3 viser til NFR-4 for 320 px | PRD NFR-3 |

## Endringer etter 2026-11-06 som PRD-en ikke hadde

Disse kom til underveis og er ført i PRD-en i dag (v1.17):
- FR-6: turillustrasjonen er en ren høydeprofil (PR #122).
- FR-17: Historikk har 20 turer per side og år i datoen (PR #127, #128).
- NFR-8: forsøksgrensen gjelder også admin-innloggingen (PR #130).
- FR-21: testbrukerens e-post er reservert (PR #125).
- §9: tre nye rader (høydeprofil, Historikk, KI-åpenhet).

Intern robusthet uten synlig atferd (atomisk nivåheving, databaseregler på `Registrering`, passert dato i endringsforslag) står i `deferred-work.md` og i spec-filene, ikke i PRD-en.

## Ikke gjennomgått

- `.memlog.md` i PRD-mappen og `DESIGN.md`, wireframes og mockups er ikke lest i denne gjennomgangen.
- De syv «kvalitative» punktene i `reconcile-ux.md` §4 (persona, tone, nøkternhet om personvern) regnes som UX-nivå, ikke PRD-krav.
