# A4, KI-åpenhet og tekstgodkjenning

## 2026-12-04 kl. 09:00 — Hannah Eriksen

### Oppgave
Fortsette sjekklisten fra [a2-robusthet](924-2026-12-03-12-00-00-a2-robusthet.md): A4 (plan–kode-samsvar, `epics.md`, PRD §9 og reconcile), rette hullet i KI-åpenhet, og få godkjent tekstene som sto igjen som [ASSUMPTION]. Neon ble også ryddet to ganger (9 preview-grener hver gang) fordi gratisgrensen på 10 grener stoppet preview-byggene.

### Plan
- `bmad-correct-course` i inkrementell modus: en hjelpeagent kartla avvik mellom `epics.md` og koden, jeg kontrollerte funnene i kildene, og Hannah godkjente hvert forslag.
- KI-åpenhet som egen kodeendring (A6), med ordlyd godkjent av Hannah før noe ble skrevet.
- PRD §9 og de fire reconcile-filene gjennomgått av en hjelpeagent, og påstandene kontrollert før PRD-en ble endret.
- Liste over alle tekster som venter på produkteier (`notater/assumption-liste.md`, lokal), og del A (8 tekster) godkjent og ført inn.
- Dælivann (ut.no 1111493523): høydemeterne analysert, overlappen forsøkt målt, avgjort uten lenke.

### Resultat
- **PR #133:** `epics.md` rettet via correct-course (12 forslag): story 1.5, 1.12, 2.2, 2.3, 4.5, 6.1, 6.2, 6.6, 6.8, FR-6, UX-DR10, UX-DR18, AR-1, AR-18, AR-23, kuttføringsmerknaden og ny seksjon «Tillegg utenfor planen»; spinen (`httpx2` 2.16.2); fire spec-filer til `done` etter bevist merge; nytt `sprint-change-proposal-2026-12-03.md`. Kartleggingen hadde to feil som ble fanget ved kontroll (tidsformatet «1 t 20 min», og at 6.1 var mer utdatert enn antatt).
- **PR #134:** KI-åpenhet. Hjelpetekst under fritekstfeltet, fjerde punkt i forklaringspanelet og rettet personverntekst på Konto, siden ønsket sendes ordrett til KI. FR-12 (også rekkefølgen), NFR-5, `EXPERIENCE.md` og README oppdatert.
- **PR #135:** PRD v1.17 og `reconcile-status-2026-12-03.md`: 68 av 75 funn var lukket, de 7 som var åpne er rettet eller lukket med begrunnelse.
- **PR #136:** de 8 tekstene i del A er markert som godkjent i `EXPERIENCE.md` og koden.
- **PR #137:** Dælivann får ikke ut.no-lenke. Vår rå sum av stigning er 86 m (54 m med 5 m-terskel) mot ut.no sine 164 m, mot et høydespenn på bare 21,6 m; trolig støy i ut.no sine tall, ikke bevist. Overlappen mot ut.no-linja er ikke målt (linja ligger i vektorfliser, og GPX-knappen lot seg ikke bruke automatisk).
- **Neon:** preview-grenene slettet to ganger, `main` urørt. Preview for PR #125 og #134 ble bygget på nytt med `vercel redeploy`.
- `issues.md`: punktene for 6.1, 6.4, ut.no-lenker, sok-kart, F1 og F2 er lukket; 4.7 og det store [ASSUMPTION]-punktet har fått notat om hva som gjenstår.

### Åpne punkter
- Tekster i del B (11 grupper med trolig foreldede merker, blant annet setning 3 med fritekst) og del C (uten godkjenningsspor, som feilsidene) venter på Hannah. Listen ligger i `notater/assumption-liste.md`.
- A3 (JS-test eller manuell sjekkliste for `kart.js` og `forbedring.js`) er ikke gjort.
- A5: KI-test med nøkkel, README på 2. OS (Mac-testen), siste axe-runde på sluttcommit.
- Sidevelgeren i Historikk er ikke sett på 360 px eller kjørt gjennom axe.
- Statusnotatene i 6.6 og 6.8 i `epics.md` må oppdateres når del 2 og del 4 er gjort.
- Overlappen for Dælivann kan måles hvis noen laster ned GPX-en fra ut.no.
