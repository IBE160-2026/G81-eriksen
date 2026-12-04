# Test av «Your Next Adventure» på iPhone (ca. 30–40 min)

Utdrag av `uu-og-mobil-testplan.md`, tilpasset Safari og VoiceOver på iOS. Erstatter Mac-testen (`mac-test-howto.md`) når det ikke finnes en Mac. Resultatene føres i `iphone-test-resultat.md`.

**Du trenger:** en iPhone med Safari, lenken `https://your-next-adventure.vercel.app/`, og testbrukeren: e-post `testbruker@example.com`, passord `Testbruker2026` (en åpen testbruker, ingen hemmelighet). Du trenger ikke installere noe.

## Før du starter (2 min)
1. Noter **iOS-versjon** (Innstillinger → Generelt → Om) og modell.
2. Bruk Safari (ikke Chrome på iOS, den bruker samme motor, men er ikke det vi vil teste).
3. Ta skjermbilde med **sideknappen + volum opp**. Skjermbildene havner i Bilder.

## Test A: Vanlig bruk i Safari
Gå gjennom flyten og se etter ting som er ødelagt, avklippet eller rart:
1. Søk uten varighet. Du skal få en feilmelding.
2. Søk med varighet. Du skal få et turforslag.
3. Trykk «Nytt forslag» og se at det kommer et nytt.
4. Logg inn som testbruker, og åpne Historikk og Konto.
5. Gå til `/finnes-ikke/`. Du skal få en 404-side.

Ta skjermbilde av hver side, og av alt som ser feil ut.

## Test B: Berøring og kart
1. På Turforslag: dra **én finger** over kartet. Siden skal rulle, ikke kartet. Dra med **to fingre**. Kartet skal flytte seg.
2. Sjekk at hintet «Bruk to fingre for å flytte kartet» vises.
3. Zoom i kartet med knip. Sjekk at knappene for zoom og «Prøv igjen» (om kartet feiler) går an å treffe.
4. På Historikk: sjekk at sidevelgeren (forrige/neste) er lett å treffe med tommelen.
5. Er noen trykkflater for små eller for tette?

## Test C: Retning, tekststørrelse og mørk modus
1. Snu telefonen til **liggende**. Sjekk at ingenting klippes eller overlapper, og at det ikke blir sidelengs rulling (unntatt kart og historikktabell).
2. Øk tekststørrelsen: **Innstillinger → Skjerm og lysstyrke → Tekststørrelse**, dra til nest største. Last siden på nytt. Sjekk at ingen tekst klippes.
3. Slå på **Mørkt utseende** (Innstillinger → Skjerm og lysstyrke). Sjekk at all tekst er lesbar på Søk, Turforslag, Historikk og Konto.
4. Sett alt tilbake etterpå.

## Test D: VoiceOver (skjermleser)
1. Slå på: **Innstillinger → Tilgjengelighet → VoiceOver**. (Tips: sett «Tilgjengelighetssnarvei» til VoiceOver, så slår du på og av med tre trykk på sideknappen.)
2. Grunnbevegelser: **sveip høyre/venstre** flytter til neste/forrige element, **dobbelttrykk** aktiverer, **tre fingre sveip** ruller.
3. Gå gjennom søket og skjemaene. Lytt etter:
   - Leses feilmeldinger opp, og knyttes de til riktig felt?
   - Leses det som skjer opp når du trykker «Nytt forslag»?
   - Leses sidetittelen og overskriften fornuftig på hver side?
   - Kan du velge turtype og startpunkt, og lese hvilken som er valgt?
   - Er kartet og «Kartet i tekst» forståelig uten å se?
   - Leses Historikk (tabell eller liste) i en rimelig rekkefølge?
4. Skriv ned ordrett det VoiceOver sier der det er merkelig eller manglende.
5. Slå av VoiceOver etterpå.

## Resultat som sendes tilbake
Fyll ut tabellen i `iphone-test-resultat.md` for hvert funn, og send den sammen med skjermbildene. Skriv også «ingen funn» for hver test som gikk bra. Det er også et resultat.

Hvis du ikke vil slå på VoiceOver, kan A–C alene være nok. Test D er den som gir noe nytt, siden skjermleser er utsatt til del 2.
