# Epic 6 Context: Rikere turforslag og klar for sensor

<!-- Compiled from planning artifacts. Edit freely. Regenerate with compile-epic-context if planning docs change. -->

## Goal

Epicen gjør turforslagene rikere (turillustrasjon, tur 16–30, mørk modus, fremgang mot neste nivå, alt P2) og gjør prosjektet klart for sensor (P1, kuttes aldri): kartfarger målt mot ekte fliser, UU- og mobiltest, brukertest med nybegynnere og README testet i rent miljø. P2-delene kuttes i rekkefølgen FR-17.1, NFR-9, turillustrasjon, før kvalitetssikringen tar plass. Kvalitetssikringen gjøres til slutt og må rekkes før fristen.

## Stories

- Story 6.1 (P2): Turforslaget viser en turillustrasjon
- Story 6.2 (P2): Turdatabasen får tur 16–30
- Story 6.3 (P2): Siden følger mørk modus på enheten
- Story 6.4 (P2): Historikken viser fremgangen mot neste nivå
- Story 6.5: Kartfargene er målt mot ekte kartfliser
- Story 6.6: UU og mobil er testet og dokumentert
- Story 6.7: Nybegynnere har testet kjerneflyten
- Story 6.8: Repoet og README er klare for sensor

## Requirements & Constraints

- Turillustrasjon og «Kartet i tekst» lages av systemet fra turdata (aldri KI), og begge bruker samme funksjon for laveste/høyeste punkt.
- Turdatabasen har aldri mer enn 30 turer, bare Oslo og Bærum. Sammensetningen (flertall grønne/blå, minst én svart, minst tre toppturer, fem utsiktsturer, minst to turer per startpunkt) må holde hver gang. Eksisterende tur-ID-er endres eller slettes aldri. Hver ny tur kontrolleres manuelt og føres i sjekklisten i `docs/`. OSM-uttrekket har under 100 objekter.
- Mørk modus følger enheten uten bryter, uten JS og uten lagret innstilling. Kontrast minst 4,5:1 for tekst og 3:1 for fokusring, feltkanter og profillinje.
- Fremgangslinjen i Historikk lover aldri lengre turer eller turer over nivåtaket (SM-C1).
- Kvalitetssikring: UU etter WCAG 2.1 AA (automatisk verktøy og sjekkliste, skjermleser på PC og mobil), mobil ned til 360 px uten sidelengs rulling, trykkflater minst 44 × 44 px. SM-1 nådd med minst 75 % av 3–5 nybegynnere (uten hjelp og første forslag relevant), SM-C1 oppfylt hvis ingen vurderer første forslag som vanskelig. Ingen navn, e-post eller opptak i repoet.
- README følges ordrett på ren maskin under 20 minutter uten nøkler (Windows- og macOS/Linux-kommandoer). Repo og git-historikk uten hemmeligheter. Commit og PR viser til FR/NFR-ID. Nettlesere: to nyeste av Chrome, Edge, Firefox, Safari.
- Hvert P2-kutt føres i PRD §9, endringsloggen og `epics.md`, og antall turer står i README.

## Technical Decisions

- `domene/` er ren Python (standardbibliotek, ingen database, nettverk eller klokke). Illustrasjonspunkter og fremgangsvariant er rene funksjoner der. Formatering skjer bare i `domene/`.
- Illustrasjon: inline SVG fra serveren, fast `viewBox`, nord opp, lik målestokk på begge akser, høyst 200 punkter per linje, ingen deling på null, ingen `<title>`, ingen fargeverdier eller `style`-attributter (CSP). Farger via CSS-klasser og tokens.
- Fremgang: ren funksjon i `domene.niva` fra `NivaStatus` (`grunnniva`, `sperre`, `teller`, `antall_hevinger`) og `brukt_heving`. Konstanten 3 deles med `vurder_historikk`. Utfall: underveis, målet nådd eller ingen linje.
- Ny tur: legges til alene i egen commit via `data/kurateringsliste.toml` og byggeskriptet. `lastinn` oppretter uten å røre andre data. Tester leser turantall fra `turer.geojson`.
- Mørk modus: `-dark`-tokens via `prefers-color-scheme` i token-fila, `color-scheme` satt. Fargeverdier bare i token-fila (testes). Kartfliser uendret, og kartlag-tokens har ingen mørke par.
- Kartfarger: `map-route`, `map-marker-start`, `map-focus-ring` måles med fargeplukker mot Kartverkets fliser (skog, myr, vann, bebyggelse) uten nye pakker. Kontrast minst 3:1, justering skjer kun i `DESIGN.md` og token-fila. Ruten forblir plommelilla.
- Tekster hentes fra Mikrotekst i `EXPERIENCE.md`. [ASSUMPTION]-tekster godkjennes av produkteier i 6.8.

## UX & Interaction Patterns

- Turillustrasjon på turforslaget: plass 5 i DOM-rekkefølgen (etter Formmerke, Start, Faktarute og ut.no, før kartet), `figure` med `figcaption` og `aria-hidden` SVG. Gjelder også historikkvisning og fragmentet etter «Nytt forslag».
- Varianter: stor pynt på Søk fra 720 px (`aria-hidden`, uten bildetekst, fast tur-ID, skjult under 720 px) og liten i Turoppsummering. Krediteringslinje når illustrasjon vises uten kart. Foldmål ved 1280 × 800 uten faste høyder.
- Fremgangslinjen er et vanlig avsnitt rett under `h1` eller suksessmelding, uten `aria-live`, `role="status"` eller fokus.
- Kuttes en P2-del, faller den bort uten tomrom.

## Cross-Story Dependencies

- 6.5 bygges tidlig, rett etter story 1.10 (kartet), og trenger ikke gjentas for mørk modus.
- 6.1 → 6.3 (mørk modus dekker illustrasjonen) og 6.2 (nye turer får illustrasjon).
- 6.4 bruker `NivaStatus` fra 3.1 og bøyingsfunksjonen fra 3.3. Testbrukeren fra 3.4 må fortsatt gi blå tur først etter nye turer (6.2) og målet nådd-linje (6.4).
- 6.6 bruker UU-verktøyet fra 1.3, tester begge moduser hvis 6.3 er levert og Bekledningstips hvis Epic 5 er levert.
- 6.6, 6.7 og 6.8 kommer sist og dokumenterer i `docs/`. 6.8 lenker til dokumentene fra 6.5–6.7 og samler status for P2-kutt.
- Ingen P1-story avhenger av en P2-story.
