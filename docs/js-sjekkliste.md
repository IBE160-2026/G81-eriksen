# Sjekkliste for JavaScript (`forbedring.js` og `kart.js`)

Repoet har ingen JS-avhengigheter og ingen JS-testkjører utenom Nodes innebygde (AR-18). Det som kan testes uten nettleser, er testet automatisk: tegntellingen i `forbedring.js` har felles tilfeller med serveren (`tests/js/forbedring.test.cjs`, `tests/fixtures/onske_tegn.json` og `tests/domene/test_onske.py`). Alt som trenger en ekte side (fokus, fragmentbytte, kart), er samlet her som en fast sjekkliste som kan kjøres på nytt etter hver endring i `turforslag/static/*.js`.

Alle sider virker fullt uten JavaScript. Det er dekket av de vanlige Django-testene, som sender skjemaene uten skript.

## Slik kjører du den

Åpne den publiserte siden (adressen står øverst i README) eller `python manage.py runserver` i en bred nettleser (minst 1100 px, så kartet på Søk vises). Gå gjennom stegene under, og føre resultatet i tabellen nederst med dato, nettleser og versjon.

| # | Hva | Steg | Forventet |
|---|---|---|---|
| J1 | Sperre mot dobbeltinnsending (`vedInnsending`) | På Søk: velg varighet og trykk «Finn tur» to ganger raskt (eller `requestSubmit()` to ganger i konsollen) | Skjemaet får `data-sendes`, knappen får `aria-disabled="true"`, og den andre innsendingen stoppes |
| J2 | «Vis passord» (`visPassord`) | På Logg inn: kryss av «Vis passord» under passordfeltet | Feltet bytter mellom `type="password"` og `type="text"`. Uten JavaScript finnes ingen avkrysningsboks |
| J3 | Tegnteller (`onskeTeller`, `antallTegn`) | På Søk: skriv i Fritekstønske | Teller viser «0 / 200 tegn», og et emoji er ett tegn. Ved 201 tegn leses «Ønsket kan ha høyst 200 tegn.» opp én gang i live-regionen, og meldingen forsvinner ved 200. Feltet har `aria-describedby` til hjelpeteksten og telleren |
| J4 | Startpunkt i kartet på Søk (`startpunktKart`) | Klikk en prikk, klikk den samme igjen, og velg så et annet startpunkt i nedtrekkslisten | Første klikk setter feltet, markerer prikken (`aria-current="true"`) og gir feltet fokus. Andre klikk nullstiller til «Alle startpunkt». Endring i lista flytter markeringen. Uten JavaScript er prikkene vanlige lenker (`?startpunkt=`) |
| J5 | «Nytt forslag» som fragmentbytte (`hentForslag`) | På et turforslag: trykk «Nytt forslag» | Under hentingen står `aria-busy="true"` på forslaget og «Finner et nytt forslag …» i live-regionen. Etterpå er tittel, `document.title` og kart byttet uten sidelasting, fokus står på ny h1, `aria-busy` og lasteteksten er borte, og det finnes ingen full sidelasting |
| J6 | Reserve når hentingen feiler | Overstyr `window.fetch` til å avvise, og trykk «Nytt forslag» | Skjemaet sendes som vanlig: full sidelasting, og et nytt turforslag vises |
| J7 | Fokus ved full sideinnlasting (`giFokus`) | Last Søk, Logg inn og et turforslag på nytt | `h1` har fokus, med mindre et felt har `autofocus`, adressen har et anker eller en melding har `data-fokus` |
| J8 | Sperren slippes ved Tilbake (`vedVisning`) | Send `pageshow` med `persisted: true` på en side der skjemaet har `data-sendes`, og på Logg inn med «Vis passord» avkrysset | Sperren og `aria-disabled` fjernes, og passordfeltets type følger avkrysningsboksen. Med `persisted: false` skjer ingenting |
| J9 | Kartet på Turforslag (`kart.js`) | Åpne et turforslag | Kartet viser Kartverket-fliser, rutelinja (klasse `kart-rute-kant`), «Vis hele ruten», «Zoom inn» og «Zoom ut», og kreditering. «Kart lastes …» og `aria-busy` er borte når første flisrunde er ferdig. «Kartet i tekst» finnes som tekstalternativ |

## Resultater

| Dato | Nettleser og versjon | Side | J1 | J2 | J3 | J4 | J5 | J6 | J7 | J8 | J9 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 2026-12-04 | Chrome 154.0 på Windows, 1536 × 864 | `https://your-next-adventure.vercel.app/` (produksjon) | ok | ok | ok | ok | ok | ok | ok | ok | ok |

**Slik ble det kjørt 2026-12-04:** hendelser og klikk ble sendt fra konsollen (`requestSubmit()`, `dispatchEvent` for `input`, `change`, `click` og `pageshow`), ikke med ekte mus og tastatur. Resultatene ble lest av fra DOM-en. Detaljene som ble målt:

- **J1:** første `submit`-hendelse har `defaultPrevented = false`, den andre `true`. Skjemaet har `data-sendes` og knappen `aria-disabled="true"` etter første.
- **J3:** «0 / 200 tegn» ved start, tre emoji gir «3 / 200 tegn», 201 tegn gir «201 / 200 tegn» og opplesningen, 200 tegn gir «200 / 200 tegn» og tom region.
- **J4:** 9 prikker. Klikk setter feltet og `aria-current="true"` og flytter fokus til lista. Andre klikk nullstiller. Endring i lista flytter markeringen.
- **J5:** under lasting `aria-busy="true"` og «Finner et nytt forslag …». Etter ca. 3 s er tittelen byttet fra «Vestmarksetra–Skaugumsåsen» til «Vettakollen stasjon–Fuglemyrhytta», fokus står på `h1`, en markør på `window` finnes fortsatt (ingen sidelasting), `aria-busy` og lasteteksten er borte, og kartet er tegnet på nytt.
- **J6:** markøren på `window` er borte etter innsendingen (full sidelasting), og et nytt turforslag («Rundt Lutvann») vises med kart.
- **J9:** 16 innlastede fliser, rutelinje, tre kartknapper og kreditering.

## Ikke testet

- **Ekte mus, tastatur, berøring og skjermleser.** Berøring med to fingre på kartet, tastaturnavigasjon i kartet og opplesning av live-regionene krever ekte utstyr og hører til story 6.6 del 2 (`docs/uu-og-mobil-resultat.md`).
- **Andre nettlesere.** Kjerneflyten er kjørt i Chrome, Edge og Firefox (`docs/nettlesermatrise.md`), men denne sjekklisten er bare kjørt i Chrome. Safari og Chrome på Android gjenstår.
- **Flisfeil i kartet** («Kartet kunne ikke lastes» og «Prøv igjen») er ikke utløst. «Prøv igjen» finnes i DOM-en og er skjult.
- **Ekte Tilbake-knapp.** J8 simulerer `pageshow` med `persisted: true`. Nettleserens hurtigbuffer er ikke brukt.
