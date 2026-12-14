# Refleksjonsrapport - Programmering med KI

## 1. Gruppeinformasjon

**Gruppenavn:** G81

**Gruppemedlemmer:**
- Hannah Eriksen - student-ID 231222, haeri5883@himolde.no

(Bård Pettersen står med 6 commits i git, men er faglærer og ikke gruppemedlem. Han la inn oppsettet av repoet, sesjonslogg-skillen og de skriftlige tilbakemeldingene på brief og PRD.)

**Dato:** 08.12.2026

---

## 2. Utviklingsprosessen

### 2.1 Oversikt over prosjektet

*Your Next Adventure* er en nettside for nybegynnere som vil på fottur i Oslo-området, inkludert Oslomarka. Brukeren oppgir hvor lenge hen vil være ute og hvilken dag, og kan velge startpunkt, turtype og skrive et ønske i vanlig språk. Appen gir ett turforslag om gangen fra en kuratert database med 24 kontrollerte turer, med rute på kart (Kartverket) og i tekst, beregnet turnivå (grønn, blå, rød eller svart), estimert tid, begrunnelse og bekledningstips fra værvarselet til MET. Brukeren kan lage konto, registrere gjennomførte turer med vurdering og se historikken. Forslagene tilpasses etter faste regler. En lett tur hever nivåtaket, en vanskelig tur senker det, og turtyper brukeren var fornøyd med kommer først.

Hovedmålet var å vise at KI kan brukes til å tolke et ønske og forklare et forslag, mens regler styrer alt som må være riktig, som valg av tur, nivå, tid og sikkerhet. KI velger aldri en tur utenfor databasen. Appen er publisert på Vercel (<https://your-next-adventure.vercel.app>). Brief og PRD beskriver målet, og faglærers tilbakemelding på briefen (06.10.2026) ga de viktigste valgene. Det var en fast turdatabase i stedet for KI-genererte ruter, testbare suksesskriterier og avgrenset geografi og brukergruppe (`docs/tilbakemelding-product-brief.md`).

### 2.2 Arbeidsmetodikk

Prosjektet er i praksis utviklet av én person. Det finnes bare én loggmappe (`.logs/hannah-eriksen/`, 79 sesjonslogger pluss `issues.md`), og i git står jeg, Hannah Eriksen, for 569 av 575 commits (419 under ett navn og 150 under en annen git-identitet, som er GitHubs merge-commits av mine egne PR-er). Seks commits er skrevet av faglærer Bård Pettersen. Det gjelder oppsettet av repoet (07.09), sesjonslogg-skillen og de skriftlige tilbakemeldingene på brief og PRD.

Arbeidet fulgte BMAD-metoden og et fast mønster, slik det står i sesjonsloggene og i `CLAUDE.md`:
- **Plan før kode.** Hver story fikk en spec (`_bmad-output/implementation-artifacts/spec-*.md`) med akseptkriterier, «Never»-regler og åpne spørsmål. Jeg godkjente spec og svarte på åpne spørsmål før noe ble implementert.
- **KI skriver, jeg styrer.** Claude Code skrev kode, tester og dokumenter. Kartlegging og research gikk til subagenter, selve implementeringen til en egen subagent, og tre review-lag (Blind Hunter, Edge Case Hunter og Verification Gap) gikk gjennom resultatet. Funn ble rettet, utsatt eller avvist med begrunnelse i spec-filas «Review Triage Log».
- **Én gren og én PR per story.** Push og PR skjedde bare når jeg ba om det, og jeg merget selv. Etter merge ble stories satt til ferdig i en egen status-PR.
- **Sesjonslogg etter hver økt** (skillen `sesjonslogg`): Oppgave, Plan, Resultat og åpne punkter, med åpne punkter også i `issues.md`.
- **Jeg som produkteier:** jeg godkjente kravlister, brukertekster og alle kravendringer.

Tall fra git (08.12.2026) viser 575 commits mellom 07.09 og 08.12.2026, 150 PR-er, 437 av commitsene etter at implementeringen startet 22.11, og flest på én dag 27.11 (94). Antall tester gikk fra 47 (story 1.1) til 1207 (siste kjøring).

### 2.3 Teknologi og verktøy

- **Frontend:** Djangos maler med HTML og CSS (design-tokens, mørk modus), liten JavaScript-fil for progressiv forbedring. Kartet bruker Leaflet 1.9.4 (lagt i repoet) og Kartverkets topografiske fliser. Ingen JS-rammeverk, og alt virker uten JavaScript.
- **Backend:** Python 3.12–3.15 med Django 6.1.3 som monolitt. Domenelogikk (nivå, tid, utvalg, validering av KI-tekst) ligger i `domene/` uten Django-avhengighet.
- **Database:** SQLite lokalt og Neon Postgres på Vercel, med en egen Neon-gren per forhåndsvisning (PR).
- **KI-verktøy i utviklingen:** Claude Code (i VS Code) med BMAD-skills (bmad-prd, bmad-ux, bmad-architecture, bmad-create-epics-and-stories, bmad-build, bmad-correct-course m.fl.) og subagenter. Claude in Chrome ble brukt til å sjekke ferdig bygget UI.
- **KI i selve appen:** Anthropic `claude-haiku-5-5` som skriver begrunnelsen og tolker fritekstønsket. Alt KI sier valideres, og en reservemal brukes ved feil.
- **Data og eksterne tjenester:** Kartverkets Turrutebasen og høyde-API (turdatabasen bygges av et skript), MET (via et mellomlager), OpenStreetMap til bakgrunnskartet på Søk.
- **Andre verktøy:** Git og GitHub, Vercel, Neon, Ruff (linter og formatter), axe-core og Puppeteer for UU-testing.

### 2.4 Utviklingsfaser

**Fase 1: Planlegging (07.09 – 22.11.2026)**

Kronologi (L### og commit fra git/loggene):
1. **Product brief** (engelsk, 17.09) og faglærers tilbakemelding 06.10. Jeg fulgte den opp 19.10 (norsk versjon, avgrenset til nybegynnere i Oslo-området, kuratert turdatabase, lærende personalisering flyttet til visjon) etter en egen endringsplan (`docs/endringsplan-product-brief.md`; commit f2966a6, 4d6b90c, 58ed9ef). Faglærer foreslo Molde-regionen, men jeg valgte Oslo-området. Jeg bor rett utenfor Oslo og er kjent i området, så det ville vært unaturlig å velge Molde. Jeg brukte Claude i VS Code til å skrive, men ga tydelige rammer og styrte prosessen. Endringene var et resultat av tilbakemeldingen og anbefalingene i den, og Claude tolket og sammenlignet anbefalingene med briefen. Ordrette prompter fra denne perioden er ikke bevart (se vedlegg 8).
2. **BMAD installert** 27.10 (L999, v6.12.4, 29 skills).
3. **Teknisk research** 29.10 med `bmad-deep-recon` (L997). Spørsmålet var om en kuratert database med 20–30 nybegynnerturer kunne bygges fra åpne data. Valget ble Turrutebasen fremfor OSM, og Kartverkets høyde-API. Ingen kilde hadde brukbar gradering, så turnivå settes av egne regler.
4. **PRD** 29.10 – 07.11 med `bmad-prd` (L996), med uttrekk av kilder med tre subagenter, coaching gjennom brukerreisene, verifisering av graderingen mot Merkehåndboka, tre review-runder og mine triage-beslutninger. Resultatet ble 21 krav og 8 ikke-funksjonelle krav (v1.0).
5. **UX** 06.11 med `bmad-ux` (L995): fargetemaer i to runder (Granskog, så Mosegrønn), tre designretninger, wireframes og mockups, 78 beslutninger i `.memlog.md`.
6. **Arkitektur** 08.11 med `bmad-architecture` (L993) og fire gjennomganger. Valget ble en Django-monolitt med SQLite, Leaflet og Kartverkets fliser, og Claude Haiku. Forkastet ble FastAPI med React, Next.js, Flask, OSM-fliser og Gemini gratis.
7. **Faglærers tilbakemelding på PRD** 12.11 og oppfølging samme dag, ett punkt per commit (L991, PRD v1.4–v1.9). Det gjaldt sperre og heving i nivåreglene, KI-grense og logging, 15 turer i P1 og 16–30 i P2, og kuttrekkefølge.
8. **Publisering på Vercel** 15.11 (L988), etter at faglærer krevde at appen må være publisert for å vurderes. Det ga Neon via Vercel, testbruker på nett og en Neon-gren per PR (PRD v1.10, AD-15). Samme dag ble `technology.md` verifisert (L989).
9. **Epics og stories** 15.11 (L987): seks epics og 41 stories, skrevet delvis av subagenter og validert i to runder.
10. **Readiness-sjekk** 22.11 (L986) med `bmad-sprint-planning` og `bmad-correct-course`. Den ga 82 rettinger i åtte filer (`sprint-change-proposal-2026-11-22.md`), og jeg valgte å rette planen før implementeringen startet.

Hvordan KI ble brukt: Claude Code kjørte BMAD-workflowene i dialog med meg, og subagenter leste kilder, gjorde research og skrev utkast. Jeg svarte på åpne spørsmål og avgjorde. Loggene har bare sammendrag av oppgaven. Ordrette prompter fra 5. november er hentet ut i vedlegg 8, og tidligere prompter er ikke bevart.

**Fase 2: Utvikling (22.11 – 01.12.2026)**

Hver story gikk gjennom de samme stegene. Det var (1) ny gren fra `main`, (2) `bmad-build` med epic-kontekst og spec, (3) jeg godkjenner spec og tekster, (4) implementering i subagent, (5) tre review-lag og triage, (6) tester, `ruff` og sjekk i Chrome, (7) commit og sesjonslogg, (8) push og PR når jeg ber om det, og (9) merge og en egen status-PR. Tidslinjen (PR-nummer):
- **Epic 1** (22.–26.11): appen starter lokalt og publiseres (#24, #25), og nivå og tid, turdatabase, utvalg, kart og nytt forslag (#27–#39). `bmad-correct-course` 26.11 ga varighet 1–12 timer (#32, L977).
- **Epic 2 og 3** (27.11): konto, registrering, historikk, sletting, nivåregler, begrunnelse og testbruker (#42–#62).
- **Epic 4** (27.–30.11): KI-tjenesten med validering, logging og grense, KI-begrunnelse og fritekstønske (#66–#76, #98, #100).
- **Epic 5** (29.11): bekledningstips fra MET (#92–#96).
- **Epic 6** (28.11 – 01.12): brukertest (#77–#79), UU, mobil og nettlesermatrise (#81–#91), design og kart (#102–#112) og oppfølging av brukertest (#113, #114).
- **Sluttspurt** (01.12): README, KI-styring, opprydding og PRD-avstemming (#115–#119).

Hvordan KI ble brukt: all kode, alle tester og de fleste dokumenter ble skrevet av Claude Code og subagenter etter spec. Jeg godkjente spec, tekster og kravendringer, bestemte kuttrekkefølge og avviste forslag (eksempler i 3.3 og i `docs/ki-styring.md`). Jeg brukte ikke bmad-retrospective, som er valgfri i BMAD-metoden.

---

## 3. Utfordringer og løsninger

### 3.1 Tekniske utfordringer

**Utfordring 1: Publisering på Vercel og Neon**
- Problem: Forhåndsvisninger feilet med «Resource provisioning failed». Årsaken var ikke koden, men at Neon Free bare tillater 10 grener, og en gren per PR fylte kvoten (L975, L968, L945). I tillegg installerer Vercel fra `pyproject.toml` og ignorerer `requirements.txt`, og appen stoppet uten database før Neon var koblet (L984).
- Løsning: Jeg godkjente å slette preview-grenene i Neon («Clean up branches») og kjørte `vercel redeploy`. `[project]` i `pyproject.toml` ble gjort til kilden, og en test holder `requirements.txt` lik. Rydding etter hver merge er en fast rutine (`issues.md`).
- KI sin rolle: KI undersøkte hvordan Vercel og Neon virker, diagnostiserte feilen og foreslo opprydding, men Chrome-automatiseringen hang på Marketplace-siden, så jeg opprettet og koblet Neon selv (L984).

**Utfordring 2: Turdatabasen fra Turrutebasen, og ut.no-kravet**
- Problem: Byggeskriptet ga feil ruter. Vettakollen-rundturen gikk hele runden to ganger, et via-punkt lå oppe på åsen i stedet for ved vannet, og en tur hadde feil navn og var feilmerket som topptur (L979, `docs/kontroll-turdatabasen.md`). Senere (story 6.2) hadde mange kandidater hull i Turrutebasen eller stemte ikke med ut.no.
- Løsning: En ny sjekk i skriptet (andel gått to ganger) stoppet feilen, rutene ble rettet (PR #30), og jeg satte kravet at hver ny tur må stemme med et ut.no-turforslag. Av 38 målte kandidater kunne 5 bygges (del 1), og av 226 ca. 20 (del 2). Databasen endte på 24 turer, ikke 30.
- KI sin rolle: KI bygde skriptet og kandidatlistene og målte ut.no-linjene i Chrome. Feilene ble funnet av skriptets sjekk, review og målingene, og jeg avgjorde kravet.

**Utfordring 3: KI-svar som ble tomme eller avkuttet**
- Problem: Første kjøring av KI-testplanen mot ekte modell ga 3 forkastede svar av 10 (tomt, avkuttet og engelsk resonnement). Modellens tenkeblokk spiste `max_tokens` (L952, L953). Prompten var aldri prøvd mot ekte modell.
- Løsning: `thinking` ble slått av, `MAKS_TOKENS` satt til 400 og prompten strammet (PR #76), og 12 av 12 ekte kall ga gyldig tekst etterpå. En ny test sjekker at innstillingen står i forespørselen.
- KI sin rolle: KI skrev prompten og koden uten å teste mot ekte modell. Validatoren, som også var KI-skrevet, hindret at feil tekst ble vist til brukeren.

### 3.2 Samarbeidsutfordringer

Prosjektet ble i praksis gjort av én person, så det finnes ingen dokumenterte konflikter eller rollefordeling.

Jeg jobbet alene fordi det var et alternativ. Jeg syntes også det var vanskelig å opprette en god dialog med noen andre, siden dette er et nettbasert fag. Det ble derfor lettest for meg å stå i det alene og gjøre så godt jeg kunne med ressursene og tiden jeg hadde. Jeg tror likevel at jeg hadde lært enda mer i en gruppe med flere, fordi det krever en annen styring og en tydeligere fremdriftsplan. Da hadde det også vært mulig å snakke sammen og vurdere fremdrift, beslutninger og mer.

Samarbeid som er belagt: faglærers tilbakemelding på brief og PRD, som ble fulgt opp punkt for punkt (`docs/tilbakemelding-product-brief.md`, L991), og en brukertest med tre nybegynnere 28.11 (`docs/brukertest-resultat.md`) som ga funn som ble rettet (F1 og F2 i PR #114 og #113).

### 3.3 KI-spesifikke utfordringer

Ni dokumenterte tilfeller står i `docs/ki-styring.md`, med commit, PR og logg for hvert. De viktigste:
- **Tenkeblokken** som ga tomme og engelske tekster (PR #76).
- **Validatoren som slapp gjennom sammensatte tallord** som «tjueto» og «tretimers». Reviewen avviste det først som lavt, men jeg svarte ja på å stramme det inn da KI skulle slås på (spec 4.5).
- **Forkastede KI-svar ble logget med mulige personopplysninger.** Review-verdikt: høyt. Rettet i story 4.7 (PR #100).
- **Rutefargen på kartet** hadde kontrast 2,998:1 mot skogen mot kravet 3:1, og spec-begrunnelsen om fokusringen var feil (PR #36).
- **Skript-bygde ruter** som var feil, og **kandidatturer** som ikke stemte med ut.no.
- **Review-funn som selv var feil:** 7 av 17 funn i story 1.7 ble avvist med begrunnelse.

I tillegg, utenfor det dokumentet:
- En subagent laget og slettet en egen testkonto på produksjonssiden under UU- og mobiltesten 28.11, for å teste tom historikk og feil ved registrering (L949). Bivirkningen var at testbrukerens nivåheving på produksjon ble brukt opp og først gjenskapt ved neste bygg (L946). Jeg husker ikke om agenten spurte først eller bare gjorde det den mente var nødvendig. Min erfaring er at agentene noen ganger spør og noen ganger bare tar tiltak de anser som nødvendige, omtrent halvparten av gangene hver vei. Hendelsen er bare nevnt kort i loggen, så det finnes ikke belegg for hva som skjedde og hva jeg gjorde etterpå, og det er i seg selv en lærdom om å logge slike hendelser mens de skjer. Jeg synes dette er noe skremmende, siden jeg ikke selv husker det og det ikke er sporet. Neste gang vil jeg være mer oppmerksom og gi tydeligere begrensninger.
- Auto-modus nektet push uten at jeg ba om det. Jeg valgte at push og PR bare skjer på min forespørsel, og det står i fremdriftsnotatene (ikke i repoet).
- KI skrev tre påstander i README som var feil, og rettet dem før commit (L992). README-statusen var også utdatert flere ganger, sist rettet i PR #115.
- **KI-testen mot ekte modell 12.–13.12** (27 søk, funn K1–K35 i `docs/ki-testplan.md`, PR #156–#158). Valideringen virket, og sifre, tallord og et forsøk på å gi KI instruksjoner ble stoppet. Begrunnelsene hadde språkfeil som «grønn nivå» og «ca. ca.», og påstander som ikke sto i dataene, for eksempel at en tur passet for barn og ikke var bratt, selv om den var blant de brattere grønne turene. To feil kom fra prompten selv. Den kalte brukeren «Ola», og en regel fikk KI til å skrive at turen «ikke passer ønsket». «ca. ca.» forsvant ikke med en regel i prompten, bare da koden ryddet teksten selv. Det som overrasket meg mest, var at appen stort sett foreslo samme tur selv med ulike ønsker. Jeg trodde også jeg hadde luket ut «Ola», så det var godt å finne det før levering. Feilene er en påminnelse om å verifisere det KI gjør og påstår. Neste gang vil jeg sjekke KI-funksjonen underveis og gi klare retningslinjer fra start. Det var også fint å erfare at testen hadde en funksjon, siden den fant feil som kunne gitt en dårligere brukeropplevelse.

---

## 4. Kritisk vurdering av KI sin påvirkning

### 4.1 Fordeler med KI-assistanse

**Effektivitet og produktivitet:**
- Belegg: 575 commits, 150 PR-er og en publisert app med 24 turer, konto, nivåregler, KI-begrunnelse, bekledningstips og 1207 tester på tre måneder, utviklet av én person. 94 commits og 14 stories ble merget 27.11.
- Jeg var veldig usikker på selve byggingen av stories i forkant. Jeg ble først litt bekymret for kapasitet og for hvor lang tid det kom til å ta. Da jeg først kom i gang, gikk det overraskende raskt, og det var veldig positivt. Det ga også rom til å gjøre mindre endringer i design og uttrykk, slik at helhetsinntrykket ble bedre.
- Belegg for det siste: egne designendringer sent i løpet, blant annet toppmeny i grønt og komprimert Søk (PR #120, L929) og ny høydeprofil-illustrasjon (PR #122, L928).

**Læring og forståelse:**
- Belegg: BMAD-workflowene stilte spørsmål underveis (coaching), og de åpne spørsmålene i spec tvang fram valg.
- Da jeg oppdaget at BMAD har en party mode, brukte jeg den når jeg trengte det. Den hjalp meg å forstå vurderingene bak et valg og hva ulike løsninger eller alternativer ville innebære. Den hjalp meg også å forstå hva jeg valgte bort. Før jeg fant party mode, brukte jeg KI til å svare på spørsmål om hva ulike beslutninger ville bety.
- Belegg: party-runder ved Story 1.5–1.8 (L981, L980, L979, L978), blant annet runden om de åpne spørsmålene i spec for 1.8 (L978) og `_bmad-output/party-mode/2026-11-23-rundt-bordet-story-1-5.html`.
- Et konkret eksempel er Story 1.8 (L978, PR #31). I party-runden om de åpne spørsmålene i spec-en oppdaget Mary at den svarte og den røde turen (580 og 575 minutter) aldri kunne foreslås med maks varighet på 8 timer. Jeg valgte da 12 timer (valg 4B), og det endret PRD-en fra «1–8 t» til «1–12 t», valglista for Varighet i EXPERIENCE.md og epics.md. Jeg valgte også at Ola alltid får en tur når det finnes en, og at meldingen skal si «passer søket ditt». Etter at saken var diskutert i party mode ble jeg i større grad klar over problematikken. Jeg tenkte at en grense med god margin ville hindre liknende problemer senere hvis det kom flere lengre turer. Tanken var å spare meg for ekstraarbeid, i stedet for å sette den nye grensen akkurat på den lengste turen.

**Kvalitet på koden:**
- Belegg: tre review-lag på hver story, 1207 tester, `ruff`, og en axe-sjekk uten brudd i Chrome. Review fant reelle feil (eksempel 2, 3 og 4 i `docs/ki-styring.md`).
- Jeg tror ikke jeg ville oppdaget feil hvis de ikke hadde blitt synliggjort av testing, KI eller review.

### 4.2 Begrensninger og ulemper

**Kvalitet og pålitelighet:**
- Belegg: KI skrev en prompt aldri prøvd mot ekte modell, en validator med hull, ukontrollert brukertekst i logg og ruter med feil (se 3.3). Flere feil ble funnet først av review, målinger eller brukertest, ikke av KI selv.
- Jeg oppdaget feil først og fremst ved at KI nevnte dem. Noen ganger så jeg dem selv i produktet, men før nettsiden kunne åpnes var det vanskelig for meg å verifisere og kontrollere noe. Det henger sammen med manglende forståelse og kompetanse innen koding.

**Avhengighet og forståelse:**
- Jeg har vært veldig avhengig av KI i alle deler av prosessen, både for å vurdere hvor lang tid ting ville ta, og for å finne den beste løsningen på kode og bygging.
- Jeg kunne forklart brukerflyten, men svært lite om byggingen og koden som ligger til grunn. Jeg hadde ingen kompetanse på dette i forkant. Jeg har dessuten skrevet en bacheloroppgave parallelt, og har derfor dessverre hatt svært begrenset kapasitet til å fordype meg i teoriene og pensum som har vært tilgjengelig.

**Kreativitet og problemløsning:**
- Belegg: KI diktet opp en eksempeltur og et tidsestimat i mockene (rettet), og forslaget om KI-grense var 10 kall per økt (jeg valgte 20 per 60 minutter per nettleser) (`.memlog.md`, L991).
- KI påvirket valgene mine ved at det hele tiden stod «recommended». Det kunne potensielt blitt skummelt, for med manglende kompetanse valgte jeg som hovedregel det KI anbefalte, men ikke uten unntak (se KI-grensen over). Den manglende kompetansen gjorde meg derfor svært avhengig av KI sine vurderinger og innspill for å ta valg og bygge applikasjonen.

### 4.3 Sammenligning: Med og uten KI

Jeg er faktisk usikker på om jeg hadde klart det uten KI. Hvis jeg skulle ha laget en applikasjon fra bunnen av, ville den vært betydelig enklere, altså mye mindre komplisert, og jeg måtte ha holdt meg til enkle oppsett. Jeg måtte absolutt ha brukt mye mer tid på både å lære faget og å forstå de ulike stegene. Belegg: 24 kontrollerte turer med ut.no-sjekk, 41 planlagte stories, en brukertest og en publisert løsning på tre måneder.

### 4.4 Samlet vurdering

Gjennom dette faget har jeg lært mye om hva KI kan bidra med og hva den er i stand til. For denne oppgaven har KI vært absolutt positivt, siden jeg ikke ville ha fått dette til på egen hånd i samme format og grad.

Den viktigste lærdommen om å styre KI er at jeg må kontrollere det KI sier, og at det jeg mener blir forstått. Derfor er det viktig å være presis i språket og unngå misforståelser, med klare og tydelige formuleringer og ord. Med korte meldinger er det også lettere å sikre at KI forstår oppgaven som skal løses.

Belegg: det som fungerte best var spec før kode, godkjenning av tekster, review i flere lag og at regler eier alt som må være riktig, mens KI formulerer og tolker.

---

## 5. Etiske implikasjoner

### 5.1 Ansvar og eierskap

Belegg: all kode i repoet er committet av meg, og commits med KI-medvirkning har `Co-Authored-By: Claude`. Kvalitet ble sikret med spec, review, tester og min godkjenning før merge. Brief, PRD og arkitektur bygger på egne beslutninger dokumentert i `.memlog.md`.
Jeg mener at det er jeg som står ansvarlig for arbeidet jeg leverer. Derfor er jeg også ansvarlig for de delene KI har laget for meg. Jeg burde sikkert vært flinkere til å lese gjennom koden og alle detaljene, men med min bakgrunn og kompetanse har jeg valgt å stole på review og tester.

Når det gjelder opphavsrett og lisens (Kartverket CC BY 4.0, OSM ODbL, MET), har KI vært tydelig på at kreditering må være på plass. Jeg har derfor valgt å stole på at dette er tatt hensyn til, for å unngå feil med kreditering og med hvem som eier hva.

### 5.2 Transparens

Belegg: hele prosessen er sporbar i repoet (sesjonslogger, spec, `docs/ki-styring.md`), og appen merker KI-tekst med «Skrevet med KI» og reservetekst med «Begrunnelse fra mal». Faglærers tilbakemelding på briefen sier selv at den er utarbeidet med KI-støtte. Kilder til rapporten ble samlet av Claude Code fra loggene, og utkastet ble strukturert med KI-hjelp; formuleringen i denne setningen er din å bestemme.
Jeg mener at KI-bruk absolutt bør være tydelig kommunisert. Det har betydning for mottakeren, og det er viktig å være åpen om hva jeg har gjort selv og hva jeg har brukt KI til.

### 5.3 Påvirkning på læring og kompetanse

**Ferdigheter jeg ikke fikk utviklet:** Jeg fikk ikke utviklet forståelse for hele oppbyggingen og de ulike systemene og programmene som brukes når man bygger en applikasjon. Jeg har fått en god forståelse for hva som skal være med, men ikke nødvendigvis for hvordan det fungerer. KI kom med forslag og leste stegene, og det gjorde det mulig å få alt på plass i henhold til planen, men det gjorde også at jeg ikke selv måtte forstå hvordan delene henger sammen. Dette samsvarer med det jeg skrev i 4.2 om at jeg kunne forklare brukerflyten, men svært lite om koden bak.

**Ferdigheter jeg utviklet:** Jeg har lært mye om hvor viktig det er å være tydelig fra start og ha en klar plan for hva jeg vil bygge. Å være presis og tydelig har jeg sett er avgjørende for å unngå mye frem og tilbake og store endringer underveis som tar mye tid. Jeg har også lært at jeg må fortelle KI nøyaktig hva jeg vil ha, og at det hjelper å skrive enkelt, uten for mye kontekst.

**Effektivitet og læring:** Jeg brukte videoene og gjennomgangene til faglærer for å lære hvordan det skulle gjøres. Parallelt satt jeg i VS Code og programmerte, og mens jeg så neste steg i videoen, kunne KI jobbe videre. Det sparte meg tid. Jeg synes også at party mode fungerte godt for å få mer informasjon om beslutningene og vurderingene uten å måtte bruke mye tid på å lese meg opp eller sette meg inn i alt selv.

Hvis jeg skulle gjort noe annerledes, ville jeg brukt mer tid på å sette meg inn i pensum. Jeg har i stor grad sett videoer og bare tidvis sett i læreboken, og det har nok ikke vært tilstrekkelig for å oppnå full måloppnåelse når det gjelder læring. Samtidig er jeg veldig fornøyd med det jeg leverer, gitt forutsetningene mine. Jeg kunne ingenting om programmering fra før, og jeg hadde heller ikke brukt særlig mye KI. Læringskurven har derfor vært svært bratt, men jeg sitter igjen med en mye større forståelse for hva KI faktisk kan brukes til.

### 5.4 Arbeidsmarkedet

**Hvordan KI påvirker IT-jobber:** Jeg tror KI kan gjøre IT-jobber mer automatisert, og at det potensielt kan føre til mindre arbeid. Samtidig har jeg selv sett hvor viktig det er at en person godkjenner prosessene og styrer arbeidet. På sikt kan det hende at dette behovet minsker, fordi KI utvikler seg og kan bli bedre. Jeg tror de rendyrkede programmeringsjobbene endres noe, fordi arbeidet i større grad blir å lede KI og bruke KI til å utføre arbeidsoppgavene.

**Roller og ferdigheter som blir viktigere:** I forlengelse av dette tror jeg ledelse av KI blir viktigere, sammen med evnen til å forstå hvordan KI kan brukes for å utnytte prosessene best mulig. Det kan bidra til mer effektivitet og mer komplekse prosesser.

**Utsikter fremover:** Jeg tror KI er kommet for å bli, og at den vil bli mer synlig på alle arbeidsplasser og i flere funksjoner enn i dag. Innenfor logistikk, for eksempel, tror jeg mer kan bli automatisert og styrt av KI-agenter. Likevel mener jeg at menneskelig oppfølging og styring er nøkkelen til effektiv og god utnyttelse av ressursen.

**Hva det betyr for min karriere:** Derfor tror jeg også at det vi har lært i dette faget vil være svært nyttig i videre karriere. Siden KI mest sannsynlig blir mer fremtredende i tiden som kommer, er det nyttig å kjenne til hva KI kan gjøre, og hvordan vi kan bruke KI til for eksempel å bygge verktøy som kan brukes på arbeidsplassen.

### 5.5 Datasikkerhet og personvern

Belegg:
- **Delt med KI i utviklingen:** kode, spec, logger og offentlige turdata. Personopplysninger i repoet er bare navn og e-post i git og loggene.
- **Hemmeligheter:** `.env`, `.env.*` og `.vercel/` er ignorert, og `git ls-files` viser bare `.env.example`. En kontroll av hele historikken 29.11 fant ingen nøkler, `.env` eller databasefiler (`docs/historikk-og-sporbarhet.md`). API-nøkkelen ligger bare i `.env` og i Vercel Production og skrives aldri i chat. Om KI-agentene har lest `.env` under øktene kan ikke avgjøres fra repoet. Jeg har bedt KI verifisere at nøkkelen ligger på riktig plass, og KI svarte at filen ikke er lest eller logget. Jeg har stolt på det svaret, men det er KI sitt eget utsagn, og jeg kan ikke kontrollere det selv.
- **Delt med KI i appen:** bare søket, turen og et renset fritekstønske, aldri e-post eller bruker-ID. Forkastede svar logges uten personopplysninger, og loggen slettes etter 30 dager.
- **Kjente risikoer:** fritekstfeltet advarer ikke mot personopplysninger. Dette ble utsatt som en avgrenset oppgave uten at jeg vurderte risikoen. Testbrukeren i produksjon har et offentlig passord (følger kravet om en testbruker for sensor).

**Hvordan man bør tenke på sikkerhet:** Jeg tror det meste handler om bevissthet, at man vet at det kan være en utfordring. Med min kompetanse vet jeg ikke hvordan det skulle vært unngått, så jeg har vært nødt til å stole på at KI bare gjør det jeg ber den om.

**Hva jeg gjorde selv:** Da nøkkelen skulle legges inn, måtte jeg stole blindt på KI. Jeg valgte derfor å legge den inn selv, og den ble aldri skrevet i chat. For brukerne var det viktig for meg å være åpen om bruken av KI og at personopplysninger ikke lagres lenger enn nødvendig. Jeg ville også ha på plass en løsning slik at brukeren selv kan slette kontoen og opplysningene sine. Fritekstfeltet uten advarsel mot personopplysninger hadde jeg ikke tenkt på.

**Neste gang:** Nå som jeg kjenner til flere av disse utfordringene, ville jeg vært mer forberedt og prøvd å sikre bedre rutiner fra starten.

---

## 6. Teknologiske implikasjoner

### 6.1 Kodekvalitet og vedlikehold

Belegg: domenelogikken er gjort uavhengig av Django og dekket av tester, mappestrukturen følger arkitekturdokumentet, og `ruff` kjøres grønt. KI-kode var ofte tilstrekkelig, men hadde hull som tester og review måtte finne, for eksempel `lastinn` som bare fanget én feiltype og en nivåheving som ikke er atomisk (`deferred-work.md`).
Jeg kan dessverre ikke svare på om KI-skrevet kode eller min egen kode er enklest å forstå og feilsøke. Jeg kan ikke koding fra før, og jeg har ikke brukt mye tid på å lære meg å kode selv, så det er vanskelig for meg å vite om det ene eller det andre er bedre å feilsøke eller jobbe med.

### 6.2 Standarder og beste praksis

Belegg: Eksempler på KI-forslag som ikke fulgte beste praksis, er en validator med `isdigit()` i stedet for `isnumeric()` og uten håndtering av usynlige Unicode-tegn, logging av ukontrollert brukertekst og kontrast som ikke var målt (se `docs/ki-styring.md`). Jeg fant ikke tilfeller av utdaterte API-er i loggene.
Jeg har hatt et ønske om å verifisere selv der det har vært større prosesser, der det har handlet om personopplysninger, eller der det har handlet om flyten i applikasjonen.

### 6.3 Fremtidig utvikling

Jeg tror KI fører til at man trenger å kunne koding fullstendig selv i mindre grad. KI legger i større grad til rette for at man kan gi instrukser og retning, for deretter å følge opp at resultatet blir som ønsket. Derfor tror jeg bruken av KI og prosessutvikling blir viktigere enn selve kodingen.

Med bakgrunn i dette anbefaler jeg andre å lære mer om hva KI har å tilby, og hvordan KI kan brukes som en ressurs i arbeidsoppgavene og i prosessutviklingen.

---

## 7. Konklusjon og læring

### 7.1 Viktigste lærdommer

1. **Sette seg inn i stegene.** Jeg burde brukt mer tid på å sette meg inn i de ulike stegene og hva de betyr for meg.
2. **Vite hva som skal dobbeltsjekkes.** Underveis har det vært vanskelig å bestemme hva som skal dobbeltsjekkes og hva som er godt nok, på grunn av manglende erfaring.
3. **Flere tester underveis.** Jeg ville gjennomført flere tester underveis for å sikre at det er riktig, og at jeg er fornøyd med applikasjonen og modellen.
4. **Regler gir sporbarhet.** Jeg har lært hvor nyttig det er å ha regler, for eksempel for logging av sesjonene og for å opprette egne brancher. Det gir sporbarhet og et ryddig arbeidstre.

### 7.2 Hva ville dere gjort annerledes?

Jeg ville oppdatert README oftere og unngått at åpne issues hopet seg opp. Dette burde jeg tatt tak i og fulgt opp oftere.

Jeg ville kanskje også utsatt brukertesten til de siste endringene var gjennomført. Fordi jeg var usikker på hvor lang tid alle stegene ville ta, ønsket jeg å få den fullført. Ulempen er at ikke alle funksjonene var ferdig bygget da brukertestene ble gjennomført, så ikke alle funksjonene ble testet og evaluert av en tredjepart.

Jeg ville også brukt mer tid på pensum for å forstå prosessene og hva de ulike stegene betyr for sluttproduktet.

Jeg brukte heller ikke de valgfrie retrospektivene i BMAD. Jeg tror det ville hjulpet meg å fange utdatert status og hopning av åpne punkter tidligere.

### 7.3 Anbefalinger

Til nye studenter vil jeg si at det er lurt å starte tidlig og ha en tydelig plan. Det er også viktig å sette seg inn i rammene og prosessene, slik at det blir lettere å gjøre tilpasninger og følge opp KI underveis. Jeg vil også anbefale å bruke party mode mer, fordi det gir en god forståelse for prosessen og for ulike sider av utfordringene og beslutningene som skal tas.

### 7.4 Personlig refleksjon (individuelt)

**Hannah Eriksen:**
Gjennom arbeidet med dette prosjektet har jeg måttet tilegne meg mye ny kunnskap. Det hele startet med å sette opp egen PC for oppgaven. Bare det å få lastet ned alt og forstå hvordan jeg skulle bruke systemene og KI var utfordrende. Det skal sies at når dette var gjort, opplevde jeg mestring. Spesielt når jeg merget for første gang på GitHub. Sett tilbake i tid, synes jeg fortsatt det er litt artig at dette var en såpass stor utfordring. Samtidig er det ikke unaturlig, når jeg ikke er spesielt dyktig når det kommer til oppsett av datamaskiner og programvarer.

Når jeg skulle velge hva slags applikasjon jeg ønsket å bygge, tenkte jeg at det må være noe jeg synes er artig i tillegg til at det kan ha en praktisk funksjon. Ettersom jeg er glad i tur og friluftsliv, tenkte jeg at en litt smartere tur-app kunne være min løsning. Jeg skulle ønske at jeg var tydeligere på hva jeg ønsket og hadde mer innsikt i prosessene fra start. Det hadde nok gjort det lettere å styre prosjektet i en rettere linje.

Jeg tror faktisk ikke jeg følte at dette «funker faktisk» før mye av arkitekturen og byggingen var på plass. Når nettsiden fungerte og det var mulig å trykke seg rundt, kjente jeg på en stor mestring. Det gjorde det også mulig å gjøre endringer på designet og enkelte deler av oppsettet. Jeg skulle ønske at jeg opplevde dette tidligere slik at applikasjonen kunne blitt enda bedre. Uavhengig av dette er jeg svært fornøyd med at jeg opplevde denne mestringen og klarte å gjøre tilpasninger som gjorde produktet bedre, i mine øyne.

Når det kommer til bruken av KI hadde jeg store forventinger og håper veldig på at den skulle fikse det meste. Dette har vist seg å stemme ganske godt, så lenge den følges opp og får tydeligere føringer. Jeg har derfor lært mye om KI sine kapasiteter og hva jeg kan bruke det til.

For tiden ønsker jeg å lære mer om hvordan KI kan brukes til å lage andre type verktøy og applikasjoner. Jeg ser absolutt nytten av å kunne lage og programmere egne verktøy som kan løse spesifikke utfordringer på egen arbeidsplass.

---

## 8. Vedlegg

- GitHub: <https://github.com/IBE160-2026/G81-eriksen>
- Publisert app: <https://your-next-adventure.vercel.app>
- Sesjonslogger: `.logs/hannah-eriksen/` (79 filer, nummerert nedover fra 999 = 27.10.2026), åpne punkter i `issues.md`
- KI-styring med ti eksempler: `docs/ki-styring.md`
- Spec og review-logger: `_bmad-output/implementation-artifacts/spec-*.md`
- Planlegging: `_bmad-output/planning-artifacts/` (research, PRD, UX, arkitektur, epics)
- Testresultater: `docs/brukertest-resultat.md`, `docs/uu-og-mobil-resultat.md`, `docs/nettlesermatrise.md`, `docs/rent-miljo-test.md`
- Skjermbilder: `docs/skjermbilder/`
- Promptlogg: KI-prompter i appen i `tjenester/ki/prompt.py` og `tjenester/ki/prompt_tolking.py`. Mine egne prompter til Claude Code er hentet ordrett fra de lagrede øktene på maskinen min (622 meldinger fra 5. november til 8. desember 2026, i 34 økter). Åtte utvalgte prompter står under. Øktene fra september og oktober (product brief og tidlig planlegging) er ikke bevart, så det finnes bare sammendrag av dem i sesjonsloggene.

### Utvalgte prompter (ordrett)

**1. PRD, 5. november 2026.** Jeg avgjør en prioriteringsregel for kjernelogikken:
> 1: nivåtaket er en hard grense, ved likt treff vinner den som utnytter tiden best (best måloppnåelse). 2: enig. 3: legg til påslag for nybegynnere. Rette direkte: enig.

**2. UX, 6. november 2026.** Min egen visuelle visjon:
> 1: bruk alle kildene som listet opp, men ikke project brief engelsk. Jeg synes UT.no har en ganske fin og ryddig layout. Jeg ser for meg en forenkling av dette, uten å kopiere dem. 2: i første omgang på nettsiden fungere på PC. Jeg ønsker at det skal være en "rolig" nettside, med ikke for skjærende farger. Fargene skal være duse, gjerne i samme farger som en fin solnedgang på vinteren. Det vil si blått, rosa, oransj (duse farger) i tillegg til grønt fra skogen. 3: veiledet vei

**3. Arkitektur, 7. november 2026.** Et krav om hva brukeren skal se når ingenting passer:
> 10: hvis jeg ikke har valgt turer i ønsket kommune, hva skjer da? Jeg ønsker at det da kommer en melding om at dette ikke er tilgjengelig

**4. Utvikling og testing, 27. november 2026.** Min egen feilrapport etter å ha testet i nettleseren:
> når jeg åpner et turforslag får jeg ikke opp link til UT.no. i tillegg henger scrolle-funksjonen slik at teksten under kartet forsvinner under kartet.

**5. Avgjørelse, 30. november 2026.** Et kvalitetskrav som bandt resten av arbeidet:
> godkjenn og fortsett, MEN da MÅ de neste turene stemme overens med turer hos UT.NO

**6. Utvikling, 30. november 2026.** Min idé om en illustrasjon over Oslo-marka, og presiseringen i neste melding:
> vil det være mye jobb å ha en ilustrasjon over oslo marka og markert startpunktene som man kan velge for turer? Det vil si et bilde/illustrasjon på høyre siden av søkemotoren

> 1 men ikke med turene da det skal bli flere. Vi bruker kun startpunktene og markerer disse

**7. Avgjørelse, 2. desember 2026.** Begrunnelsen for grensen på 12 timer etter party mode (Story 1.8, se 4.1):
> Kommentar til 1.8: Etter at saken ble diskutert i party mode ble jeg i større grad klar over problematikken. Jeg tenkte også at ved å sette en grense som gir god margin ville vi unngå liknende problemer senere hvis det skulle legges inn flere lengre turer. Tanken var da at jeg ville spare meg for ekstraarbeid ved å sette ny grense akkurat på den lengste turen

**8. Sluttspurt, 3. desember 2026.** En arbeidsregel for hva KI kan gjøre uten å spørre. Den innebar at spec-status kan settes til «done» uten spørsmål når det er bevist at pull requesten (PR) er merget:
> godkjent, del C kan gjøres uten godkjenning så lenge det er bevist at PR er merget

Skrivefeil står som i originalen.

---

**Ordantall:** ca. 5400 (ca. 5990 med vedlegg)

**Forventet lengde:** 3000-5000 ord (avhengig av gruppestørrelse og prosjektets kompleksitet)
