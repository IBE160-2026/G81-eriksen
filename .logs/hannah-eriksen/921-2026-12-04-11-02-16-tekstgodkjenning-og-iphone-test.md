# Tekstgodkjenning (del B og C), Neon-rydding og iPhone-test

## 2026-12-04 kl. 11:02 — Hannah Eriksen

### Oppgave
Fortsette sluttspurten ([sluttspurt-plan i minnet](../../notater/sluttspurt-plan.md)): få godkjent alle tekster som sto igjen (del B og C i `notater/assumption-liste.md`), rydde Neon og Vercel, og finne en annen vei enn Mac til Safari/VoiceOver-testen.

### Plan
- Del B: ett «godkjent» fra Hannah, så erstatte merkene. Del C: legge frem hver tekst mot det koden faktisk viser, og vente på svar per gruppe.
- Safari/VoiceOver: Hannah har ikke Mac men har iPhone, så skrive en iPhone-test, og kjøre WebKit i Playwright som tilleggssjekk.

### Resultat
- **#142 (del B):** 21 rader i `EXPERIENCE.md` fikk «Godkjent av Hannah 2026-12-04», og merket i `_forslag_innhold.html` ble fjernet. 1207 tester, ruff rent.
- **#143 (del C, gruppe 1–2):** «Kart lastes …» godkjent. «Finner en tur med utsikt …» strøket (ikke levert, story 1.11). «Uventet feil» strøket (500-siden dekker feilen). Rad 133 utvidet med meldingen «Ingen topptur passer søket ditt».
- **#144 (del C, gruppe 3–6):** feilsidene 404/403/500, søkefeil, kontotekstene og kontrollvalgene godkjent. «Endre søk» = Tilbake testet i Chrome mot produksjon (samme verdier fra serveren og fra nettleserens skjemagjenoppretting). Raden i Åpne punkter om `[ASSUMPTION]` lukket. Rad 67 (gjest sendes til innlogging) beholder merket fordi det er atferd, ikke tekst.
- **Neon** ryddet igjen (9 preview-grener, bare `main` igjen). Preview for #144 hadde feilet og ble redeployet Ready på 51 s.
- **#145:** `docs/iphone-test-howto.md` og `docs/iphone-test-resultat.md` (A vanlig bruk, B berøring og kart, C retning/tekststørrelse/mørk modus, D VoiceOver).
- **#146:** WebKit-kjøring (Playwright 1.49.1, WebKit 18.2, utenfor repoet) mot produksjon i tre størrelser. 36 kontroller, ingen feil i appen. To «funn» var feil i mitt eget skript; CSP-meldingen kom fra Playwrights skjermbilde. Raden i `docs/nettlesermatrise.md` sier at dette ikke er Safari og hva som ikke ble kontrollert (berøring, skjermleser, tastatur, kartfliser, steg 7).
- Feil jeg gjorde: la først WebKit-raden bare som lokal commit på #145-grenen, så den kom ikke med i #145 (rettet med #146). Jeg leste også først «kan «kart lastes …» bygges?» som et spørsmål om en ny funksjon, mens teksten allerede var bygd.

### Åpne punkter
- Hannah tar iPhone-testen (`docs/iphone-test-howto.md`) og fyller ut `docs/iphone-test-resultat.md`; deretter må `docs/nettlesermatrise.md`, `docs/uu-og-mobil-resultat.md` og statusnotatene i 6.6 og 6.8 i `epics.md` oppdateres. Mac-testen (Safari og VoiceOver på macOS) er ikke testet og må stå som begrensning.
- Refleksjonsrapporten gjenstår fra 5.3 (deretter 6 og 7); ny gren fra `main`, siden `implementering/refleksjon` bare hadde en logg-commit.
- KI-testen med nøkkel (`docs/ki-testplan.md`), siste axe-runde på sluttcommit, og valgfritt A6.
