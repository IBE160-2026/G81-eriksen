# KI-styring: hvordan KI ble brukt, kritisert og rettet

Dette dokumentet viser hvordan KI ble brukt i G81 (Hannah Eriksen), og hvor KI-output ble kritisert, avvist eller rettet. Hvert eksempel har referanser som kan kontrolleres i repoet (`git show <hash>`, PR-nummer, loggfil, spec-seksjon).

## Slik ble KI brukt i prosjektet

- **Verktøy:** Claude Code med BMAD-skills (`bmad-build`, `bmad-correct-course` m.fl.). KI skrev kode, tester og dokumenter. Hannah styrte retning, godkjente spec og bestemte hva som ble merget.
- **Subagenter:** egne agenter for kartlegging av kodebasen (Explore), for research (ut.no, Turrutebasen), for implementering og for review. Review gikk i tre lag: Blind Hunter (BH), Edge Case Hunter (ECH) og Verification Gap (VG).
- **Spec før kode:** hver story har en spec i `_bmad-output/implementation-artifacts/spec-*.md` med akseptkriterier, «Never»-regler og åpne spørsmål. Hannah godkjente spec og svarte på åpne spørsmål (f.eks. «1A, 2B, 3A, 4A, 5A» i story 1.7) før implementeringen startet.
- **Review Triage Log:** hvert review-funn får verdikt (`false`, `low`, `medium`, `high`, `intent_gap`) og rute (`patch`, `defer`, `avvist`). Funn som var feil, ble avvist med begrunnelse. Reelle funn ble rettet.
- **Spec Change Log:** fylles ut når review viser at spec eller en beslutning var feil. Bare story 6.5 har innhold der (eksempel 5).
- **Sesjonslogger:** en logg per økt i `.logs/hannah-eriksen/` med Oppgave, Plan, Resultat og Åpne punkter. Åpne punkter viser hva som ikke var avgjort.
- **[ASSUMPTION]:** KI-skrevne brukertekster som ikke er avgjort, merkes `[ASSUMPTION]` i koden og i Mikrotekst. Produkteier (Hannah) godkjenner dem før de regnes som endelige.
- **Grenser i selve appen:** KI i appen (claude-haiku-5-5) skriver bare begrunnelsen og tolker fritekstønsket. Alt KI sier valideres, og det finnes alltid en reservemal (se «Hva KI ikke fikk bestemme»).

## Eksempler

### 1. Modellen «tenkte» bort svaret: tomme, avkuttede og engelske tekster

- **Hva KI gjorde:** story 4.5 ble levert med en prompt som ikke var prøvd mot ekte KI (Åpne punkter i logg 953). Første kjøring av `docs/ki-testplan.md` mot claude-haiku-5-5 ga 10 kall: 7 godkjent, 3 forkastet (to `ugyldig`: tomt og avkuttet, én `tallord`: engelsk resonnement i svaret).
- **Hva som var galt:** modellen lagde en «thinking»-blokk som spiste `max_tokens` (stop_reason `max_tokens` ved 300 tokens), særlig for topptur-søk. Med tenking på trengtes 350–490 tokens, uten tenking ca. 70.
- **Hvordan det ble oppdaget:** manuell kjøring av testplanen mot ekte KI, og direkte kall for å måle årsaken. Validatoren forkastet svarene, så ingen av dem ble vist til brukeren.
- **Hva ble gjort:** rettet. `thinking: disabled`, `MAKS_TOKENS = 400`, og prompten ber eksplisitt om ingen tenking, ikke engelsk og at modellen ikke regner selv. Ny test sjekker at `thinking` står i forespørselen. Etter rettingen ga 12 av 12 ekte kall gyldig tekst.
- **Bevis:** commit `afdbef9` («KI: skru av tenking og stram prompten»), PR #76 (merge `3413077`), logg `.logs/hannah-eriksen/952-2026-11-28-ki-prompt-justering.md` (Resultat), `tjenester/ki/ekte.py`, `tjenester/ki/prompt.py` (SYSTEMPROMPT).

### 2. Validatoren slapp gjennom sammensatte tallord, og kravet ble strammet inn

- **Hva KI gjorde:** i story 4.2 skrev KI valideringen av KI-tekst (`domene/ki_validering.py`). Appen regner nivå og tid selv, så KI-teksten får ikke inneholde sifre, tallord eller nivåord. Første versjon fanget «to» og «tjue», men ikke «tjueto» eller «tretimers».
- **Hva som var risikabelt:** en KI-tekst kunne si «tretimers tur» og dermed oppgi en tid appen ikke har beregnet. Det bryter regelen om at faste regler eier tall og nivå.
- **Hvordan det ble oppdaget:** review av 4.2 tok det opp, men triage-loggen avviste det som `rejected low` fordi tallordlisten var definert av akseptkriteriene. Sesjonsloggen for 4.2 førte det som åpent punkt. Da ekte KI skulle slås på i 4.5, kom det som åpent spørsmål 2 i spec («Skal valideringen strammes inn med sammensatte tallord?»), og Hannah svarte ja.
- **Hva ble gjort:** endret krav og rettet kode: `_sammensatt_tallord` (tier + ener, og tallord + enhet som «tretimers», «tjuetominutter»), med tester. Samme review av 4.2 rettet også: `isnumeric()` i stedet for `isdigit()` (fanger «½» og «Ⅻ»), fjerning av usynlige tegn (Unicode-kategori Cf) som kunne skjule «grønn» eller «to», og plassholdere limt til bokstaver («to{tid}»).
- **Bevis:** `_bmad-output/implementation-artifacts/spec-4-2-systemet-sjekker-ki-teksten.md` (Review Triage Log: tre patcher og linjen «rejected low»), commit `0580687` (PR #68), commit `af5905c` (PR #74), `spec-4-5-ki-skriver-begrunnelsen.md` (Open Questions 2), logg `957-2026-11-27-16-00-00-story-4-2.md` (Åpne punkter) og `953-2026-11-28-story-4-5.md` («Spec godkjent med ja på alle tre åpne spørsmål»), `domene/ki_validering.py`.

### 3. Forkastet KI-svar ble logget med mulige personopplysninger

- **Hva KI gjorde:** i story 4.7 (KI tolker fritekstønsket, «kall A») logget implementeringen det forkastede KI-svaret. Et KI-svar kan gjengi det Ola skrev i fritekstfeltet.
- **Hva som var galt:** personopplysninger kunne havne i KI-loggen, i strid med regelen i `tjenester/ki/logg.py` (forkastede svar logges uten personopplysninger, NFR-5).
- **Hvordan det ble oppdaget:** review med tre agenter. Funnet fikk verdikt `high`.
- **Hva ble gjort:** rettet. Forkastet kall A logger `None` i stedet for svaret. Rensingen av ønsket ble også utvidet (Unicode-linjeskille U+2028/2029/0085, fullbredde, bidi og nullbredde). Tolkingen er i tillegg låst av `valider_tolking`: én tur-ID utenfor treffene forkaster hele svaret.
- **Bevis:** `spec-4-7-ki-tolker-fritekstonsket.md` (Review Triage Log, rad 1 og 3), commit `9135a78` (PR #100), logg `940-2026-11-30-story-4-7.md` (Resultat: «Rettet etter review»), `domene/ki_validering.py` (`valider_tolking`).

### 4. Rutefargen på kartet hadde for lav kontrast: målt mot ekte kart, så endret

- **Hva KI gjorde:** story 6.5 målte kartfargene mot 16 ekte fliser fra Kartverket (`skript/mal_kartfarger.py`) i stedet for å anta at designfargene holdt.
- **Hva som var galt:** `map-route` (`#6a3d9a`) hadde 2,998:1 mot den mørkeste skogen. Kravet er 3:1 (WCAG 1.4.11).
- **Hvordan det ble oppdaget:** implementer-agenten fant det under målingen, og Hannah fikk valget og valgte B.
- **Hva ble gjort:** rettet. `--map-route` er endret til `#673a97`, og svakeste par er nå 3,13. Review fant i tillegg at DESIGN.md rundet opp mot regelen «rundet ned» i docs (rad 3), og at ingen test kjørte kravsjekken på de ekte verdiene i `tokens.css` (rad 4). Begge ble rettet med patcher.
- **Bevis:** commit `1e23d39` (diff i `turforslag/static/css/tokens.css`: `#6a3d9a` til `#673a97`), `2297312`, PR #36, `docs/kartfarger.md`, logg `972-2026-11-26-20-28-04-story-6-5.md`, `spec-6-5-kartfargene-er-malt-mot-ekte-kartfliser.md` (Review Triage Log).

### 5. Spec-begrunnelsen om fokusringen var feil (Spec Change Log)

- **Hva KI gjorde:** spec for 6.5 hevdet at fokusringen bare grenser mot hvitt («nabofargene er hvite») og derfor bare måtte måles mot hvitt (beslutning 1A, valgt av Hannah).
- **Hva som var galt:** på selve kartflaten (`.kart-flate`) ligger flisene rett innenfor ringen, og kontrasten der er 1,75:1 mot mørkeste skog. Antakelsen stemte bare for knapper og lenker.
- **Hvordan det ble oppdaget:** første review-runde (BH og ECH), verdikt `intent_gap`.
- **Hva ble gjort:** endret krav. Hannah valgte A: et hvitt bånd på innsiden av ringen i `side.css`. Den frosne blokken (beslutning 5) og Code Map ble endret, og det som var riktig (målingene, skriptet, testene, tabellene) ble merket KEEP.
- **Bevis:** `spec-6-5-kartfargene-er-malt-mot-ekte-kartfliser.md` (Spec Change Log, «Gjennomgang 1 (2026-11-26), funn 1, intent_gap»), PR #36, logg 972 (Plan: «Hannah valgte A»).

### 6. Skript-bygde ruter var feil: Vettakollen gikk to ganger, og et turnavn stemte ikke

- **Hva KI gjorde:** i story 1.7 bygde KI-skriptet 15 turer fra kandidatlista (Turrutebasen).
- **Hva som var galt:** `vettakollen-rundtur` gikk hele runden to ganger (100 %). Et via-punkt på `noklevann-rundt` lå oppe på åsen (279 moh) i stedet for ved vannet. `grorud-grefsenkollen` het noe som nevnte Linderudkollen, men ruten går ca. 500 m unna, og turen var feilaktig merket `topptur`.
- **Hvordan det ble oppdaget:** en ny sjekk i byggeskriptet (andel gått to ganger) stoppet byggingen for Vettakollen. For de to andre viser `docs/kontroll-turdatabasen.md` funnet, men ikke hvordan det ble gjort. [Hannah: fyll inn hvordan du oppdaget det, eller fjern denne linjen.]
- **Hva ble gjort:** rettet. Vettakollen går opp vestsiden (`F_20171026_02`) og har 17 %. Nøklevann følger stien langs vannet. Grorud-turen heter «Grorud–Grefsenkollen gjennom Lillomarka» og er ikke lenger topptur. Ut.no-lenker som bare delvis gjaldt turen ble tatt bort. Avvikene stod i PR-en til godkjenning, og Hannah merget.
- **Bevis:** commit `7c51092`, `5d5bf1f`, PR #30, `docs/kontroll-turdatabasen.md` («Rettet under kontrollen»), logg `979-2026-11-24-21-49-45-story-1-7.md` (Resultat, «Avvik fra kandidatlista»).

### 7. Review-funn ble vurdert og avvist med begrunnelse

- **Hva KI gjorde:** review-agentene i story 1.7 ga 17 funn.
- **Hva som var galt:** flere var feil, f.eks. «testen for `lastinn` sjekker bare stderr» (advarselen skrives til `self.stderr`, `lastinn.py:94`), «statusfiler er utdaterte» (settes i steg 5) og «avvikene mangler i Spec Change Log» (den er for `bad_spec`-løkker, avvikene står i kontrollisten).
- **Hva ble gjort:** 9 patcher, 1 utsatt, 7 avvist, hver med begrunnelse. Reelle funn ble rettet, f.eks. at ingen test leste `data/kurateringsliste.toml` (rad 1), og at README påsto «ingen topp i Oslo og Bærum» etter at bare seks startpunkter og 24 kandidater var undersøkt (rad 4).
- **Bevis:** `spec-1-7-turdatabasen-har-15-kontrollerte-turer.md` (Review Triage Log, rad 1, 4, 5, 6, 12, 15), logg 979 («Gjennomgang i tre lag: 9 patcher, 1 utsatt, 7 avvist»), PR #30.

### 8. Nye turer må stemme med ut.no: kandidater ble avvist

- **Hva KI gjorde:** kandidatlista fra 1.7 og forslagene til nye turer (story 6.2) var bygd fra Turrutebasen. Bare 4 av 15 turer hadde ut.no-lenke.
- **Hva som var galt:** ved research i Chrome stemte linja ikke for flere kandidater. Sognsvann rundt (115076) og begge Vettakollen-turene (1112212346, 118737) hadde hull i Turrutebasen og 74–76 % overlapp. Haukåsen (117052387) hadde 36 m hull. Sæteren Gård ga to nesten like turer. Skar hadde 120 m hull, og Alna startet 1,07 km fra Grorud stasjon. Dælivann-lenken ble tatt ut etter review fordi høydeforskjellen (164 mot 54 hm) var uavklart.
- **Hva ble gjort:** endret krav. Hannah bestemte at hver ny tur MÅ stemme med et ut.no-turforslag og ha `ut_no_url`. Av 38 målte turer kunne 5 bygges (del 1), av 226 målte ca. 20 (del 2). Hannah godkjente seks turer i del 2 (alt 1, uten Sæteren Gård). Databasen har 24 turer.
- **Bevis:** commit `1dfc7cd` (PR #108), commit `b4cf026` (PR #111), PR #110, `docs/kontroll-turdatabasen.md` («Ikke tatt med»), spec-6-2 del 1 og del 2 (Never-linjene), `spec-ut-no-og-kildelenker-pa-turene.md` (Review Triage Log, rad 1), logg `934-2026-12-01-story-6-2-del-1.md`, `933-2026-12-01-story-6-2-del-2.md` og `936-2026-11-30-ut-no-lenker.md`.

### 9. Fritekstfeltet ble levert skjult bak en bryter, og personvernspørsmålet lagt til produkteier

- **Hva KI gjorde:** story 4.6/4.7 la til et fritekstfelt som sendes til KI.
- **Hva som var risikabelt:** feltet advarer ikke mot personopplysninger, mens README sa «KI får aldri personopplysninger». Kall A halverer også KI-kapasiteten (grense 20 per time).
- **Hva ble gjort:** feltet ble levert bak `FRITEKST_AKTIV = False` (en manipulert POST med `onske` gir ingen feil og lagres ikke) og slått på først i 4.7, etter at tolkingen var validert og loggingen rettet (eksempel 3). Funnene om advarselstekst og delt grense ble ikke løst av KI, men ført som `defer` for produkteier å avgjøre.
- **Bevis:** commit `8cb695a` (PR #98, 4.6), commit `9135a78` (PR #100, 4.7), `config/settings.py` (`FRITEKST_AKTIV`), `_bmad-output/implementation-artifacts/deferred-work.md` (punktet om personopplysninger i fritekstfeltet), spec-4-7 (Review Triage Log, «Personopplysninger i fritekst» og «Kall A halverer…»), logg `941-2026-11-29-story-4-6.md` og `940-2026-11-30-story-4-7.md` (Åpne punkter).

### 10. Brukertesten og Hannahs valg styrte kravene (F1 og F2)

- **Hva KI gjorde:** ved F1 («Utsikt fra Grorud stasjon, 2,5 t» ga ingen tur) søkte en KI-agent på ut.no og fant ingen utsiktstur som oppfylte kravene (start ≤ 500 m, bygbar, ≤ 2,5 t). Ved F2 la kartleggingen frem tre alternativer.
- **Hva som var galt:** F1: appen ga ingen hjelp når søket ikke ga treff. F2: T3 søkte for 29. november, men måtte registrere med dagens dato.
- **Hvordan det ble oppdaget:** brukertest med tre nybegynnere 28. november.
- **Hva ble gjort:** endret krav. F1: Hannah valgte å forbedre forslagene (a: navngi startpunkt, c: ordlyd) i stedet for å legge til en ny tur. Forslagene navngir nå startpunkt og viser tid («Prøv fra Vettakollen stasjon», «Prøv marka (1 t 20 min)»). F2: Hannah valgte A (tydeligere tekst) fremfor B (planlagte turer). FR-16 er uendret. F3 (fornøydhet 1) er ikke fulgt opp.
- **Bevis:** `docs/brukertest-resultat.md` (Funn F1–F4), PR #114 (`implementering/f1-utsikt-grorud`), `spec-f1-ingen-tur-gir-konkrete-forslag.md`, logg `930-2026-12-01-f1-ingen-tur-forslag.md`, PR #113 med commit `a03ade6`, logg `931-2026-12-01-registrer-frem-i-tid.md`.

## Hva KI ikke fikk bestemme

- **Turvalg:** KI velger aldri en tur utenfor databasen. Turene kommer fra `data/turer.geojson`. Kall A forkastes helt hvis svaret har én tur-ID utenfor treffene (`valider_tolking`, eksempel 3).
- **Nivå og tid:** turnivå (grønn/blå/rød/svart) og estimert tid regnes av faste regler (story 1.4, `domene/`). KI-teksten bruker plassholderne `{tid}`, `{varighet}`, `{lengde}` og `{nivå}`, og systemet setter inn verdiene. Skriver KI sifre, tallord eller nivåord, forkastes svaret (eksempel 2).
- **Validering og reserve:** hvert KI-svar valideres (tom, plassholdere, siffer, tallord, nivåord, turtype, maks 300 tegn). Ved forkastelse, feil, tidsavbrudd, manglende nøkkel eller overskredet grense (20 kall per nettleser per time) brukes reservemalen (`tjenester/ki/reserve.py`). Forkastelser logges uten personopplysninger (`tjenester/ki/logg.py`).
- **Brukerdata:** KI får bare søket (varighet, dato, turtype, startpunkt-ID), turen og eventuelt det rensede ønsket. Aldri e-post eller bruker-ID. Ønsket og tur- og stedsnavn behandles som data, ikke instruksjoner (`tjenester/ki/prompt.py`).
- **Merking:** KI-tekst har merket «✦ Skrevet med KI», reservetekst «Begrunnelse fra mal» (`docs/ki-testplan.md`).
- **Kravene:** Hannah godkjente spec, tekster og kravendringer. Eksempel: `bmad-correct-course` for varighet 1–12 t, PR #32, `_bmad-output/planning-artifacts/sprint-change-proposal-2026-11-26.md`, logg `977-2026-11-26-09-30-23-correct-course-varighet.md`.

## Lagrede prompts og økter

- **Prompts i appen:** `tjenester/ki/prompt.py` (begrunnelsen, kall B) og `tjenester/ki/prompt_tolking.py` (tolking av fritekst, kall A). Egne filer, så ordlyden kan justeres uten å endre valideringsreglene i `domene/ki_validering.py`.
- **Sesjonslogger:** `.logs/hannah-eriksen/*.md`, én fil per økt, nummerert og datert (f.eks. `952-2026-11-28-ki-prompt-justering.md`). `issues.md` i samme mappe viser hva som ble utsatt.
- **Spec-filer:** `_bmad-output/implementation-artifacts/spec-*.md` (Review Triage Log, Spec Change Log, Open Questions), pluss `deferred-work.md`, `epic-*-context.md` og `sprint-status.yaml`.
- **Planleggingsdokumenter:** `_bmad-output/planning-artifacts/` (PRD, arkitektur, `epics.md`, `sprint-change-proposal-*.md`).
- **Testplaner og resultater:** `docs/ki-testplan.md`, `docs/brukertest-resultat.md`, `docs/kontroll-turdatabasen.md`, `docs/kartfarger.md`.
- **Git:** commit-meldinger og PR-er (merge-commits fra #2 til #115) viser veien fra plan til kode. Commits med KI-medvirkning har `Co-Authored-By: Claude`.
