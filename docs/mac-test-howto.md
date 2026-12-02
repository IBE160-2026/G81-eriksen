# Test av «Your Next Adventure» på Mac (ca. 30–40 min)

Utdrag av `uu-og-mobil-testplan.md`, tilpasset Safari og VoiceOver. Dekker deler av del 2 (skjermleser). Resultatene føres i `mac-test-resultat.md`.

**Du trenger:** en Mac med Safari, lenken `https://your-next-adventure.vercel.app/`, og testbrukeren: e-post `testbruker@example.com`, passord `Testbruker2026` (en åpen testbruker, ingen hemmelighet). Du trenger ikke installere noe.

## Før du starter (2 min)
1. Åpne Safari, og velg **Safari → Innstillinger → Avansert**.
2. Huk av **«Vis funksjoner for nettutviklere»**. Da får du menyen *Utvikle*.
3. Huk av **«Trykk på Tab for å utheve hvert objekt på en nettside»**. Uten dette hopper Tab bare mellom skjemafelt, og tastaturtesten blir feil.
4. Noter **macOS-versjon** (Apple-menyen → Om denne Macen) og **Safari-versjon** (Safari → Om Safari).

## Test A: Vanlig bruk i Safari
Gå gjennom flyten og se etter ting som er ødelagt, avklippet eller rart:
1. Søk uten varighet. Du skal få en feilmelding.
2. Søk med varighet. Du skal få et turforslag.
3. Trykk «Nytt forslag» og se at det kommer et nytt.
4. Logg inn som testbruker, og åpne Historikk og Konto.
5. Gå til `/finnes-ikke/`. Du skal få en 404-side.

Ta skjermbilde (**Cmd+Shift+3**) av hver side, og eventuelt av alt som ser feil ut.

## Test B: Bare tastatur (ikke bruk musen)
1. Gå gjennom hele søket til forslag, bare med **Tab**, **Shift+Tab**, **Enter** og **mellomrom**.
2. Sjekk at det alltid er tydelig hvor du er (synlig ramme rundt det aktive elementet).
3. På Søk i et bredt vindu (over 1100 px) ligger det prikker på kartet. Sjekk at du kommer til hver prikk med Tab, og at Enter velger «Startpunkt».

## Test C: Smalt vindu og zoom
1. **Utvikle → Gå inn i responsivt designmodus**. Sett bredden til **320 px**.
2. Sjekk at det ikke blir sidelengs rulling (unntatt kart og historikktabell).
3. Gå ut av modusen, og trykk **Cmd +** til du har 200 % zoom. Sjekk at ingen tekst klippes eller overlapper.

## Test D: VoiceOver (skjermleser)
1. Slå på med **Cmd+F5**. Slå av på samme måte.
2. Gå gjennom søket og skjemaene. Flytt med **Ctrl+Option+høyrepil**.
3. Lytt etter:
   - Leses feilmeldinger opp, og knyttes de til riktig felt?
   - Leses det som skjer opp når du trykker «Nytt forslag»?
   - Leses prikkene på kartet som «Velg startpunkt <navn>»?
   - Er sidetittelen og overskriften fornuftig på hver side?
4. Skriv ned ordrett det VoiceOver sier der det er merkelig eller manglende.

## Resultat som sendes tilbake
Fyll ut tabellen i `mac-test-resultat.md` for hvert funn, og send den sammen med skjermbildene. Skriv også «ingen funn» for hver test som gikk bra. Det er også et resultat.

Hvis du ikke vil slå på VoiceOver, kan A–C alene være nok. Test D er den som gir noe nytt, siden skjermleser er utsatt til del 2.
