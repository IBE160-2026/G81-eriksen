# Epic 4 Context: KI skriver begrunnelsen og forstår ønsket

<!-- Compiled from planning artifacts. Edit freely. Regenerate with compile-epic-context if planning docs change. -->

## Goal

Med API-nøkkel skriver KI begrunnelsen for hvert turforslag, og i en P2-del tolker den et fritekstønske. Kjerneflyten skal alltid virke uten KI: all KI-tekst valideres av systemet, en reservemal tar over ved feil, tidsavbrudd, nådd grense eller manglende nøkkel, og kostnaden har et tak. KI får aldri personopplysninger, og den beregner aldri tid, nivå eller tall. Story 4.1–4.5 er P1. Fritekstfeltet (4.6) og tolkingen (4.7) er P2 og bygges sist.

## Stories

- Story 4.1: KI-tjenesten har ett grensesnitt med tre varianter
- Story 4.2: Systemet sjekker KI-teksten før den vises
- Story 4.3: Forkastede KI-svar logges uten personopplysninger
- Story 4.4: KI-kallene har en grense per nettleser og per døgn
- Story 4.5: KI skriver begrunnelsen
- Story 4.6 (P2): Ola kan skrive et fritekstønske
- Story 4.7 (P2): KI tolker fritekstønsket

## Requirements & Constraints

- Begrunnelsen nevner varigheten, og turtypen og fritekstønsket hvis de er oppgitt (reservemalen nevner aldri ønsket). Maks 300 tegn slik brukeren ser den, inkludert personaliseringssetning, uten KI-merket. KI bruker plassholderne `{tid}`, `{varighet}`, `{lengde}`, `{nivå}`, og systemet setter inn verdiene.
- Et KI-svar forkastes ved: tur utenfor treffene, tomt eller ugyldig svar, over 300 tegn, tall eller nivåord utenfor plassholderne, manglende turtype (ved `TOPPTUR_ERSTATTET` må utsikt nevnes), eller svar etter 5 sekunder. At ønsket nevnes, kan ikke sjekkes automatisk, så det kontrolleres manuelt.
- Forkastes tolkingen av ønsket, ignoreres ønsket for hele søket (reservemal, melding om at ønsket ikke ble brukt). Forkastes bare begrunnelsen for én tur, brukes reservemalen for den turen uten melding. Reserve brukes også uten nøkkel og når grensen er nådd. Brukeren ser aldri en feilmelding for KI-feil.
- Grense: maks 20 kall per nettleser siste 60 min og maks 200 per kalenderdøgn (Europe/Oslo). Et kall teller når det sendes, også om svaret forkastes. Over grensen brukes reserve.
- Personvern: KI får bare søket og de filtrerte turene (id, navn, turtyper, form). Aldri e-post, bruker-ID, historikk, nivåtak eller personaliseringssetning. Loggen har tidspunkt, kalltype, årsak og svar, aldri fritekst, søke-ID, e-post eller bruker-ID. Fritekst er data, ikke instruksjoner.
- Turforslag fra historikken og status `INGEN_TREFF`, `BARE_OVER_NIVATAK` og «alle vist» kaller aldri KI.
- Kjerneflyten må virke uten nøkkel (SM-3). Forhåndsvisninger på Vercel har ingen nøkkel. KI-svar HTML-escapes.
- Fritekstønske: valgfritt, maks 200 tegn, valideres også på serveren (`\r\n` blir `\n`, trimmes, bare mellomrom regnes som tomt). Kuttes FR-11, forblir feltet skjult.

## Technical Decisions

- Alt KI-bruk går gjennom ett grensesnitt i `tjenester/ki/` med variantene ekte (Anthropic), reserve og falsk (tester). `anthropic` importeres bare i den ekte varianten. Grensesnittet kaster aldri videre til view, men returnerer feilresultat med årsak (`tidsavbrudd`, `feil`, `ugyldig`).
- Ekte klient: `anthropic` 2.6.0, modell `claude-haiku-5-5`, `timeout=5.0`, `max_retries=0`, lav effort, ingen sampling-parametere, ingen prefill. Nøkkelen leses bare i `config/settings.py`. Tom eller mellomromsnøkkel gir reserve. Prompten ligger i en fil i `tjenester/ki/` i git (kall A og B har hver sin).
- Kallrekkefølge: Kall A (tolking) én gang per gyldig søk, bare med fritekst og nøkkel, før rangeringen. Kall B (begrunnelse) én gang per vist tur, lagres i søketilstanden så ny innlasting og «Nytt forslag» ikke kaller på nytt. Til story 4.5 ber viewet alltid om reserve.
- `domene/` (ren Python, ingen database, nettverk eller klokke): valideringsfunksjon (rekkefølge: plassholdere, sifre, tallord, nivåord, turtype, innsetting, personaliseringssetning, lengde) som gir ferdig tekst eller forkastelse med årsak (`tom`, `ugyldig`, `siffer`, `tallord`, `nivaord`, `turtype`, `for_lang`). Tallord- og nivåordlistene er konstanter, kun hele ord. Frosne dataklasser for det KI kan få, uten andre felt. Grenseavgjørelsen er en ren funksjon, og grensene ligger i `settings` (`KI_MAKS_PER_NETTLESER_TIME`, `KI_MAKS_PER_DOGN`).
- Telling: `"ki_kall"` (tidspunkter) i Django-økten, og modellen `KiForbruk(dato unik, antall)` i `tjenester/models.py` (`tjenester` blir en Django-app). `get_or_create` og `F("antall") + 1` i én transaksjon, økt før kallet sendes. Første gang totalgrensen nås per døgn, logges én linje.
- Logg: egen funksjon (kalltype, årsak, svar), én logger per modul. Lokalt `logs/ki.log` med `TimedRotatingFileHandler` ved midnatt, uten `backupCount`. Roterte filer eldre enn 30 dager slettes ved oppstart og rotasjon (30 dager gammel beholdes, andre filnavn røres ikke). Med `VERCEL` satt går linjene til standard ut. Kjøreloggen der slettes etter 1 time, så KI-kvalitetssikring gjøres lokalt.
- `Soketilstand` (`turforslag/okt.py`) utvides med begrunnelser per vist tur, ønske og tolkning. Gammel søketilstand må leses uten feil med standardverdier. Rangeringen får bare nøkkelordargumentet `onsket_tur_ider` (standard tomt sett). Ønskede turer kommer etter punkt 1 og før punkt 3–6.
- `FRITEKST_AKTIV` i `settings`: `False` etter 4.6, `True` etter 4.7. Med `False` har ikke skjemaet feltet, og en manipulert POST gir ingen feil og lagrer ikke ønsket.
- Tester: `python manage.py test`, falsk variant og falsk HTTP-transport, ingen nettverkskall. Domenetester i `tests/domene/`, tjeneste- og logg-/tellingstester i `tests/tjenester/`, view-tester i `tests/web/`. Tester viser til FR-ID-er (FR-11, FR-12, FR-13, NFR-5, NFR-8). Manuell testplan i `docs/` (minst 10 søk, minst 10 ønsker) krever Anthropic-konto, og storyene kan merges uten den.

## UX & Interaction Patterns

- KI-merket «✦ Skrevet med KI» (✦ `aria-hidden`) eller «Begrunnelse fra mal» står rett over `h2` «Begrunnelse».
- Forklaringspanelet «Slik lager jeg forslaget» er lukket som standard. Setning 3 er «KI skriver begrunnelsen, og den kan ta feil.» til fritekstfeltet vises, deretter «KI tolker ønsket ditt og skriver begrunnelsen, og den kan ta feil.» Teksten fra 4.5 er [ASSUMPTION] og foreløpig til produkteier har godkjent den.
- Fritekstfeltet: `<textarea>` etter Startpunkt, etikett «Fritekstønske (valgfritt)», uten `maxlength`. Tegnteller «{n} / 200 tegn» via `forbedring.js`, og overskridelse meldes én gang i en `aria-live="polite"`-region. Feil over 200 tegn gir feilmelding ved feltet med `aria-invalid` og fokus, også uten JavaScript.
- Info-melding «Jeg kunne ikke ta hensyn til ønsket ditt denne gangen» står rett etter turnavn og Turtype-treff på hver tur i søket når ønsket ble ignorert, også etter ny innlasting og «Nytt forslag». All brukertekst kommer fra Mikrotekst i `EXPERIENCE.md`.
- «Endre søk» forhåndsutfyller ønsket, og endringsforslag som «Prøv 3 timer» beholder det og sender nytt kall A.

## Cross-Story Dependencies

- 4.1 er grunnlaget. 4.5 bruker validering (4.2), logg (4.3) og grense (4.4), og slår på ekte KI i viewet. 4.2, 4.3 og 4.4 er uavhengige av hverandre. 4.6 går før 4.7, som slår på `FRITEKST_AKTIV` og utvider testplanen fra 4.5.
- Bygger på Epic 1 (reservemal og KI-merke fra 1.9, rangering fra 1.8, «Nytt forslag», `Soketilstand` og økt, «Endre søk» og endringsforslag fra 1.12) og Epic 3 (personaliseringssetninger fra 3.3, og 3.5 hvis levert). Testene fra Epic 1–3 skal bestå uendret.
- Ingen P1-story avhenger av 4.6 eller 4.7. Epic 5 (bekledningstips) er uavhengig av denne epicen.
