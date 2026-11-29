# Story 6.8 del 4: Firefox

## 2026-11-29 — Hannah Eriksen

### Oppgave
Resten av 6.8 del 4: teste kjerneflyten i flere nettlesere.

### Plan
- Hente Firefox (godkjent av Hannah) med `@puppeteer/browsers` til en mappe utenfor repoet og kjøre de samme 9 stegene mot publisert side.

### Resultat
- Firefox 161.0 (Windows 11): 9 av 9 OK, ingen konsollfeil. Første kjøring viste «Nøklevann rundt» i steg 7, så testbrukerens nivåheving er tilbake etter bygget. Matrisen og `deferred-work.md` er oppdatert.
- Neon ryddet (9 preview-grener) og feilet preview-bygg for PR #88 bygd på nytt; PR #88 merget.
- Første kjøring feilet på steg 2 og 6 fordi URL ble lest for tidlig i Firefox (testskriptet, ikke appen). Rettet med ventetid.

### Åpne punkter
- Safari (Mac og iOS) og Chrome på Android med de samme 9 stegene, gjort av Hannah.
- Forrige versjon av Chrome, Edge og Firefox.
- Siste test- og axe-runde etter siste merge.
