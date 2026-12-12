# Nettlesermatrise for kjerneflyten (story 6.8 del 4, AR-16)

Kravet: kjerneflyten virker i de to nyeste versjonene av Chrome, Edge, Firefox og Safari, også på mobil, uten polyfills. Side som testes: `https://your-next-adventure.vercel.app/` (Chrome og Edge ble kjørt mot bygg fra `main` rundt fb903f6, Firefox mot bygget etter PR #88. Produksjonen er nå bygd fra `00b44cf`, der bare dokumentasjon er endret siden; testen er ikke gjentatt på det bygget).

## Kjerneflyten som testes (9 steg)

1. Søkesiden åpnes som gjest.
2. Søk (Østmarksetra, 4 t) gir et turforslag.
3. Turnavn og begrunnelse vises.
4. Kartet tegnes: kartfliser lastet, rutelinje og markør finnes.
5. «Nytt forslag» gir en annen tur.
6. Innlogging som testbrukeren.
7. Søk som innlogget gir et turforslag.
8. Historikk viser de 5 registreringene.
9. Kontosiden åpnes.

Registrering av tur og sletting av konto er ikke med: de endrer data på produksjon. De er dekket av brukertesten (`docs/brukertest-resultat.md`) og av testsuiten.

## Resultat

| Nettleser | Versjon | OS / enhet | Dato | Steg 1–9 | Konsollfeil | Polyfills |
|---|---|---|---|---|---|---|
| Chrome | 154.0.8037.98 | Windows 11, PC | 29.11.2026 | 9 av 9 OK | bare `favicon.ico` 404 (F1, senere rettet) | ingen |
| Edge | 155.0.4283.45 | Windows 11, PC | 29.11.2026 | 9 av 9 OK | bare `favicon.ico` 404 (F1, senere rettet) | ingen |
| Firefox | 161.0 | Windows 11, PC | 29.11.2026 | 9 av 9 OK (nivåheving «Nøklevann rundt» vist i steg 7) | ingen | ingen |
| WebKit 18.2 (Playwright 1.49.1, ikke Safari) | 18.2 | Windows 11, PC; emulert iPhone 13, 320 px og 1280 px | 04.12.2026 | Steg 1, 2, 3 (bare tittel), 5, 6, 8 og 9 OK; steg 4 bare at kartelementet finnes (fliser ikke kontrollert); steg 7 ikke kjørt | ingen fra appen (se under) | ingen |
| Safari (Mac) | | | | **ikke testet** | | |
| Chrome Android | | | | **ikke testet** | | |
| Safari iOS | versjon ikke notert | iPhone 17, iOS 27.2 | 12.12.2026 | De ni stegene er ikke kjørt etter listen. Vanlig bruk (søk, feilmelding, nytt forslag, innlogging, Historikk, Konto, 404) og berøring og kart: ingen funn. aA-forstørring opptil 200 % ser bra ut. VoiceOver på iPhone: ingen funn | ikke sjekket | ingen |

**WebKit-raden (04.12.2026):** WebKit er motoren i Safari, men dette er ikke Safari, og raden erstatter ikke testen på ekte utstyr (se `iphone-test-howto.md`). Kjørt mot produksjon med Playwright 1.49.1 (installert utenfor repoet) i tre størrelser. I tillegg til stegene: søk uten varighet gir «Velg varighet», «Endre søk» gir forhåndsutfylt skjema, ingen sidelengs rulling på Turforslag, Historikk og Konto, og 404-siden vises. Konsollen hadde én feil, «Refused to apply a stylesheet» (CSP). Den kommer av at Playwright legger inn et stylesheet ved skjermbilde av hele siden, og den forsvinner uten skjermbilde (kontrollert). Den er ikke en feil i appen.

«Uten polyfills»: appen laster ingen polyfill-filer (bare Leaflet i `turforslag/static/vendor/leaflet`, `kart.js` og `forbedring.js`), og begge nettleserne kjørte den som den er.

### Hva som ikke er gjort (gjenstår i 6.8 del 4)

- **Safari på macOS og Chrome på Android** er ikke testet (mangler utstyr). Safari på iOS er testet på en iPhone (se raden over), men ikke med de 9 stegene i rekkefølge. Ønskes de 9 stegene i Safari og Chrome på Android, må de gjøres av Hannah eller en annen. Gjør steg 7 før andre innloggede søk (se «Bivirkning» under).
- **«De to nyeste versjonene»:** bare den nyeste versjonen av Chrome og Edge er testet. Forrige versjon er ikke testet.
- **Fremgangsmåte:** Chrome, Edge og Firefox ble kjørt automatisk (headless, `puppeteer-core` mot Chrome og Edge, og mot en Firefox 161 hentet med `@puppeteer/browsers` til en mappe utenfor repoet; skript utenfor repoet), ikke for hånd. Det viser at flyten og kartet virker, men ikke utseende. Skjermbilder er ikke tatt.
- **Siste runde før innlevering** (alle tester og axe på Søk, Turforslag og Historikk, og kjerneflyten på nytt i alle nettlesere i matrisen) tas på slutten av prosjektet, når alt annet er bygget og merget, og gjøres på den siste commit som leveres. Chrome, Edge og Firefox kjøres da på nytt med samme skript, og Safari og mobil testes samtidig. Resultatene i tabellen over gjelder bare bygget som står i første avsnitt.

## Funn

| Nr | Funn | Alvorlighet | Status |
|---|---|---|---|
| F1 | `/favicon.ico` gir 404 på alle sider, og Chrome og Edge logget det som en konsollfeil. Appen hadde ikke favorittikon. | Lav (ingen funksjon rammes) | **Rettet** (PR #87): `favicon.svg` lenket i `base.html`. Kontrollert på publisert side 29.11.2026: `/static/favicon.svg` gir 200 `image/svg+xml`, og forsiden gir ingen konsollfeil i Chrome 154 og Edge 155. Safari og Firefox er ikke sjekket (Safari kan fortsatt be om `/favicon.ico`). |

## Bivirkning på produksjon

Testbrukerens nivåheving (README: «Søk du på nytt, er hevingen brukt») ble brukt opp av det første innloggede søket i testen. De senere søkene viste derfor ikke «Nøklevann rundt» først, og steg 7 er derfor bare kontrollert som «forslag vises». `lastinn` gjenskaper testbrukeren ved hvert bygg, så hevingen er tilbake etter neste publisering. Det ble ikke opprettet eller slettet noen kontoer, og ingen turer ble registrert.
