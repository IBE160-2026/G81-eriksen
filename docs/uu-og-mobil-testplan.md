# Testplan for universell utforming og mobil, del 1 (story 6.6)

Planen er skrevet før testingen (SM-4, UX-DR34). Resultatene står i `docs/uu-og-mobil-resultat.md`. Del 1 gjøres i Chrome på PC. Del 2 (ekte utstyr) er utsatt, se nederst.

**Mål:** WCAG 2.1 AA (NFR-4) og berøringsmål på minst 44 × 44 px (NFR-3). Sjekklisten er Accessibility Floor i `EXPERIENCE.md` (l. 358–376).

## Miljø og verktøy

| Punkt | Verdi |
|---|---|
| Side som testes | `https://your-next-adventure.vercel.app/` (lokal kjøring bare for rettinger før de er publisert) |
| Testbruker | `testbruker@example.com` (passord står i README/seed, ikke i denne filen) |
| Automatisk verktøy | axe-core, fast versjon fra cdnjs (4.10.2), injisert via DevTools/`javascript_tool`. Ikke lagt i repoet eller i `requirements*.txt` |
| Tilleggsmåling | Lighthouse (accessibility) på Søk |
| Nettleser | Chrome på Windows 11. Versjon føres i resultatfilen ved kjøring |
| Modus | Lys modus (story 6.3, mørk modus, er ikke levert) |
| Datoer | Føres per punkt i resultatfilen |

## Skjermer og tilstander (axe)

| Skjerm | Tilstand | Slik nås den |
|---|---|---|
| Søk | første visning | `/` |
| Søk | med feil (ingen varighet) | send skjemaet uten varighet |
| Turforslag | vanlig | søk med varighet, `/forslag/<sok_id>/` |
| Turforslag | `TOPPTUR_ERSTATTET` | topptur med varighet som ikke har topptur |
| Turforslag | fra historikken | `/historikk/<id>/` som testbruker |
| Tilstandspanel | ingen treff | urealistisk kombinasjon av varighet og startpunkt |
| Tilstandspanel | nivåtak | søk som treffer nivåtaket |
| Tilstandspanel | alle vist | «Nytt forslag» til alle er vist |
| Logg inn / Lag konto | med feil | send tomt eller feil skjema |
| Logg inn / Lag konto | krav om konto | via `/registrer/<tur_id>/` uten innlogging |
| Registrer | med feil | `/registrer/<tur_id>/` med ugyldig dato |
| Historikk | tom | egenlaget ny konto |
| Historikk | med rader | testbruker, `/historikk/` |
| Konto | vanlig | `/konto/` |
| Bekreft sletting | vanlig | `/konto/slett/` (ikke bekreft; bruk egenlaget konto om bekreftelse skal prøves) |
| 404 | vanlig | `/finnes-ikke/` |

Forventet i alle: axe 0 brudd. Funn får skjerm, WCAG-kriterium eller NFR-ID, alvorlighet og beskrivelse. Funn som bryter NFR-3/NFR-4 rettes i samme PR. Andre funn begrunnes og føres i `.logs/hannah-eriksen/issues.md`.

## Sjekklisten, punkt for punkt

| # | Punkt | Testmåte i Chrome | Del |
|---|---|---|---|
| 1 | WCAG 2.1 AA, automatisk | axe-core på alle rader over, Lighthouse på Søk | 1 |
| 2 | Reflow ved 320 px | vindu/emulering 320 px bredde; ingen sidelengs rulling bortsett fra kart og historikktabell; skjermbilder | 1 |
| 3 | Tekst: 200 % tekstzoom og tekstavstand (1.4.12) | økt skriftstørrelse i Chrome og injisert stil for tekstavstand; ingenting klippes eller overlapper; skjermbilder | 1 |
| 4 | Tastatur, fokusring, kartbeskrivelse | bare tastatur gjennom hele kjerneflyten; fokusring synlig; kartet holder ikke på fokus; Kartbeskrivelse finnes | 1 |
| 5 | Berøring: minst 44 × 44 px | mål med `getBoundingClientRect` på alle trykkbare elementer (kjent avvik: «Vis passord» 24 px) | 1 (mål), 2 (ekte finger) |
| 6 | Feil koblet til felt (`aria-describedby`) | les DOM på skjemaer med feil | 1 (DOM), 2 (opplesing) |
| 7 | Aldri bare farge | se etter tekst, ikon, understreking, «Valgt», hake | 1 |
| 8 | Skjema: etiketter, fieldset/legend, `autocomplete`, plassholderfarge | les DOM og beregnet farge | 1 |
| 9 | Sidetitler og fokus (`document.title`, h1-fokus, aria-busy, live-region, tilbakeknapp) | les DOM og `document.activeElement` etter navigering og «Nytt forslag» (kjent avvik: h1-fokus ved full innlasting, UX-DR25) | 1 (DOM), 2 (skjermleser) |
| 10 | Meldinger etter navigering får fokus | registrer, logg ut: sjekk `activeElement` | 1 |
| 11 | `prefers-reduced-motion`, også i kartet | emulert i DevTools; sjekk CSS og kartinnstillinger | 1 |
| 12 | Landemerker og overskrifter | les tilgjengelighetstreet: `header`, `nav`, én `main`, kart som `region`, h1/h2 per IA-tabellen | 1 |
| 13 | Kartlenkene på Søk (≥ 1100 px) | bare tastatur: hver prikk nås med Tab, synlig fokusring, Enter setter «Startpunkt» og flytter fokus til nedtrekket; klikk på valgt prikk nullstiller; uten JS laster `?startpunkt=` Søk med valget; mål klikkflate ≥ 24 × 24 px; skjermleser leser «Velg startpunkt <navn>» og kartet som gruppe «Kart over startpunkter» | 1 (tastatur, mål), 2 (skjermleser) |

Andre gamle UU-punkter fra `.logs/hannah-eriksen/issues.md` (Avbryt og feil i sletting, nivåtekster) testes sammen med punktene over.

## Utsatt til del 2 (ikke testet i del 1)

- Ekte mobil (iOS og Android), berøring med finger og mobilvisning i praksis.
- Skjermleser: NVDA, VoiceOver, TalkBack (opplesing av feil, live-region, fokus).
- README-søket på mobil.

Del 1 sier ingenting om disse. Story 6.6 fjernes ikke fra «ikke laget» i README før del 2 er gjort.
