# G81 — Hannah Eriksen

**Publisert side:** <https://your-next-adventure.vercel.app?_vercel_share=CuFprexi0oQtQjK7FAynnUOiKZwCjAw9> (NFR-10). Siden er beskyttet med Vercel-innlogging, og lenken over gir tilgang uten Vercel-bruker. Åpne lenken én gang, så kan du bruke siden som vanlig i samme nettleser. Får du en innloggingsside fra Vercel senere, åpner du lenken på nytt. Se [Publisering på Vercel](#publisering-på-vercel).

Gruppeprosjekt i **IBE160 Programmering med KI** ved Høgskolen i Molde, høsten 2026 (15 studiepoeng).

Repoet inneholder gruppens applikasjon og dokumentasjon av utvikling, testing og kvalitetssikring med KI.

## Om appen: Your Next Adventure

*Your Next Adventure* er en nettside for nybegynnere som vil på fottur i Oslo-området. Brukeren oppgir hvor lenge hen vil være ute og hvilken dag turen skal være. Hen kan også velge startpunkt og turtype og skrive ønsker i vanlig språk. Tjenesten svarer med ett konkret turforslag: rute på kart, estimert tid, bekledningstips ut fra været og en kort forklaring på hvorfor turen passer.

En bruker med konto kan registrere og vurdere turene sine. Tjenesten bruker vurderingene til å foreslå riktig nivå og variasjon neste gang. Tilpasningen følger enkle, faste regler som alltid kan forklares. KI tolker bare ønsker og formulerer begrunnelser, og velger aldri en tur utenfor den kuraterte turdatabasen.

![Turforslag med kart, nivå og begrunnelse (bred skjerm)](docs/skjermbilder/6-1-forslag-1280x800.jpg)

*Skjermbilde fra story 6.1: turforslag med kart, nivå, tid og begrunnelse.*

**Hva appen kan nå:** Brukeren velger tid, dato, startpunkt og turtype og får ett turforslag fra en kontrollert database med 24 turer, med rute på kart (Kartverket) og i tekst, beregnet turnivå og estimert tid. Hen kan velge startpunkt i en liste eller ved å klikke på kartet over Oslomarka (på bred skjerm), be om nytt forslag, og får konkrete forslag til hva som kan endres («Prøv fra Vettakollen stasjon») når ingen tur passer. Hen kan lage konto, registrere og vurdere turer og se historikken. Nivåtaket og turtypene hen har vært fornøyd med styrer forslagene, og begrunnelsen skrives av KI med en fast mal som reserve. Hen ser bekledningstips for startpunktet ut fra værvarselet fra MET, eller en melding når varselet mangler. Fritekstønske (story 4.6 og 4.7): feltet og valideringen (4.6) er på (`FRITEKST_AKTIV`), og KI tolker ønsket og setter turene som passer foran i forslaget (4.7). Svikter tolkingen, ignoreres ønsket med en melding.

**Prøv dette (testbrukeren, FR-21):** logg inn med `testbruker@example.com` og `Testbruker2026` (se avsnittet «Testbrukeren» under [Installasjon og kjøring](#installasjon-og-kjøring)), velg startpunkt Østmarksetra og varighet 4 timer, og søk. Den blå turen «Nøklevann rundt» kommer først, med begrunnelsen «Du får en blå tur fordi de tre siste grønne turene var lette for deg.» Det viser personaliseringen uten at du må gå turer selv. Flere søk å prøve står under Installasjon og kjøring.

Teknologi: Python og Django, SQLite lokalt og Postgres hos Neon på den publiserte siden, kart fra Kartverket, værvarsel fra MET og en valgfri språkmodell fra Anthropic. Appen publiseres på Vercel og skal også kunne kjøres lokalt uten nøkler. Se [arkitekturen](docs/arkitektur.md) for begrunnelsen.

## Status

| Fase | Status | Dokument |
|---|---|---|
| Product brief | Ferdig, med tilbakemelding fra faglærer | [Product brief](docs/product-brief-your-next-adventure-no.md) |
| Teknisk research | Ferdig | [Turdata i Oslomarka](_bmad-output/planning-artifacts/research/technical-turdata-oslomarka-2026-10-29/research.md) |
| PRD | Ferdig | [PRD](_bmad-output/planning-artifacts/prds/prd-G81-eriksen-2026-10-29/prd.md) |
| UX | Ferdig | [EXPERIENCE.md](_bmad-output/planning-artifacts/ux-designs/ux-G81-eriksen-2026-11-06/EXPERIENCE.md) og [DESIGN.md](_bmad-output/planning-artifacts/ux-designs/ux-G81-eriksen-2026-11-06/DESIGN.md) |
| Arkitektur | Ferdig | [Arkitektur](docs/arkitektur.md) |
| Epics og stories | Ferdig: 6 epics og 41 stories | [epics.md](_bmad-output/planning-artifacts/epics.md) |
| Implementering og testing | Levert: epic 1 til 5 er ferdige, og epic 6 er levert bortsett fra det som krever utstyr jeg ikke har. Levert i epic 6: turillustrasjon og kart over Oslomarka på Søk (6.1, med klikkbare startpunkt), tur 16–24 (6.2, stoppet på 24 av opptil 30 turer, alle med ut.no-treff), mørk modus (6.3), fremgang mot neste nivå (6.4), kartfarger (6.5), UU og mobil i Chrome (6.6 del 1), brukertest (6.7), README i rent miljø på Windows, macOS og Ubuntu (6.8), Safari og VoiceOver på iPhone ([resultat](docs/iphone-test-resultat.md)) og en siste test- og axe-runde ([resultat](docs/uu-og-mobil-resultat.md)). Ikke gjort (krever utstyr): NVDA, TalkBack, Safari på Mac, Chrome på Android og forrige nettleserversjoner. Se sprint-status. | [sprint-status.yaml](_bmad-output/implementation-artifacts/sprint-status.yaml) |

**Prosess og KI-styring:** [KI-styring](docs/ki-styring.md) viser hvordan KI ble brukt og ti eksempler der KI-output ble kritisert, avvist eller rettet, med referanser til commits, PR-er, sesjonslogger og spec-filer. Sesjonsloggene ligger i `.logs/hannah-eriksen/`.

**Dokumentasjon av testing og kvalitet:** [kartfarger](docs/kartfarger.md) (story 6.5: kartfargene målt mot kartfliser, med [skjermbilder](docs/skjermbilder/)), [brukertest: testplan](docs/brukertest-testplan.md), [invitasjon](docs/brukertest-invitasjon.md) og [resultat](docs/brukertest-resultat.md) (story 6.7), [UU og mobil, del 1: testplan](docs/uu-og-mobil-testplan.md) og [resultat](docs/uu-og-mobil-resultat.md) (story 6.6, del 2 med ekte utstyr gjenstår), [README i rent miljø](docs/rent-miljo-test.md) (story 6.8 del 2), [testplan for KI-kvalitet](docs/ki-testplan.md) og [kontroll av turdatabasen](docs/kontroll-turdatabasen.md).

### P2: levert og planlagt

Kravene som kan kuttes hvis tiden ikke strekker til (P2), står i [PRD §7.1](_bmad-output/planning-artifacts/prds/prd-G81-eriksen-2026-10-29/prd.md). Kutt-nr. 1 kuttes først. Alle P2-stories skal fortsatt gjennomføres, og ingen er kuttet. Droppes en story, føres kuttet med årsak i PRD §9 og endringsloggen, og denne tabellen oppdateres.

| Kutt-nr. | P2-krav | Story | Status |
|---|---|---|---|
| 1 | FR-17.1 Fremgang mot neste nivå | 6.4 | Levert: ren funksjon `fremgang` i `domene/niva.py` og én vanlig linje under h1 i Historikk (underveis eller målet nådd), uten `aria-live` og fokus. «Etter to til» ved teller 1 er [ASSUMPTION] til produkteier har godkjent den. Venter på review |
| 2 | NFR-9 Mørk modus | 6.3 | Levert: `-dark`-tokenene kobles i én `prefers-color-scheme: dark`-blokk i `tokens.css`, ingen bryter eller JavaScript. Kartfliser og `map-*` uendret. Skjermbilder i `docs/skjermbilder/6-3-*`, axe i [UU-resultatet](docs/uu-og-mobil-resultat.md). Venter på review |
| 3 | Turillustrasjon (FR-6) | 6.1 | Levert: ren funksjon i `domene/illustrasjon.py`, figur på turforslaget (plass 5), kart over Oslomarka med startpunktene på Søk (fra `data/sokkart.json`) og liten variant i Turoppsummering. Venter på review |
| 4 | FR-11 KI tolker fritekstønske | 4.6 og 4.7 | Levert: 4.6 (feltet og valideringen) og 4.7 (KI tolker ønsket, `FRITEKST_AKTIV = True`). Manuell test med nøkkel er kjørt 12.–13.12.2026, med funn og rettinger i `docs/ki-testplan.md` |
| 5 | FR-9 og FR-10 Bekledningstips og værvarsel | 5.1, 5.2 og 5.3 | Levert: 5.1 (reglene i `domene/tips.py`), 5.2 (MET-tjenesten i `tjenester/met.py`) og 5.3 (Bekledningstips på turforslaget) |
| 6 | FR-20 Turtypepreferanse | 3.5 | Levert |
| – | Tur 16–30 (FR-1) | 6.2 | Levert: 24 av opptil 30 turer, alle med ut.no-treff. Arbeidet ble stoppet på 24, siden Turrutebasen ikke dekker flere ut.no-turer godt nok ([kontroll](docs/kontroll-turdatabasen.md)) |

Tur 16–30 (6.2) står utenfor kuttrekkefølgen i PRD §7.1. Story 6.6 (UU og mobil), 6.7 og 6.8 er P1 og kuttes aldri.

### Kjente begrensninger

- 14 av 24 turer har lenke til ut.no (bare der ut.no følger samme rute, se `docs/kontroll-turdatabasen.md`). De øvrige 10 har «Se rutedataene hos Kartverket ↗» til Turrutebasen på Geonorge.
- **Testet:** README er fulgt i en fersk klone på Windows (ca. 40 s til appen kjører), og på Ubuntu (WSL) stoppet det på manglende `python3-venv`, som nå står i README. Kommandoene for macOS og Linux er kjørt på rene maskiner i GitHub Actions (macOS 26 og Ubuntu 26.04, 12–18 s til appen kjører, 1207 tester og kodestil bestått; [rent-miljø-test](docs/rent-miljo-test.md)). Kjerneflyten er kjørt automatisk i Chrome, Edge og Firefox ([nettlesermatrise](docs/nettlesermatrise.md)), og UU er målt i Chrome med axe ([resultat](docs/uu-og-mobil-resultat.md)).
- **Ikke testet:** skjermleserne NVDA og TalkBack, Safari og VoiceOver på Mac, Chrome på Android, forrige nettleserversjoner og Lighthouse. Safari og VoiceOver på iPhone er testet ([resultat](docs/iphone-test-resultat.md)).
- Åpne punkter og utsatt arbeid står i [deferred-work.md](_bmad-output/implementation-artifacts/deferred-work.md).

### Bevisst utsatt

Dette er avgjort å ikke gjøre i første versjon, og er ikke glemt (detaljer i [deferred-work.md](_bmad-output/implementation-artifacts/deferred-work.md)):

- JavaScript-tester utover tegntelleren: `forbedring.js` (fokus, fragmentbytte, dobbeltklikk-sperre) og `kart.js` trenger en ekte nettleser, og repoet har ingen JS-avhengigheter. De er sjekket manuelt i Chrome, Edge og Firefox ([nettlesermatrise](docs/nettlesermatrise.md)) og har en fast sjekkliste ([js-sjekkliste](docs/js-sjekkliste.md)); tegntelleren har en automatisk test (`tests/js/`).
- Planlagte turer (registrere frem i tid): bare gjennomførte turer kan registreres, fordi nivåreglene leser alle registreringer (brukertest F2, se PR #113).
- Flere startpunkter og turer enn 24, andre regioner og andre brukergrupper enn nybegynnere (se product brief).
- Delt KI-grense (20 KI-kall per time for både tolking og begrunnelse): venter på produkteier. Advarselen mot personopplysninger i fritekstfeltet er på plass.
- Sjeldne grensetilfeller i innlogging, sletting og registrering (2.2 til 2.6) og atomisitet i nivåheving.

## Installasjon og kjøring

**Krav:** Python 3.12–3.15 (testet på 3.14). Du trenger ingen nøkler, Node, Docker eller databaseserver. Appen bruker SQLite, som følger med Python.

Kjør kommandoene fra mappen der du har klonet repoet.

**Windows (PowerShell eller ledetekst):**

```text
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
python manage.py migrate
python manage.py lastinn
python manage.py runserver
```

Stopper PowerShell `activate` fordi skript er blokkert, kjør først `Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass`.

**macOS og Linux:** (på Debian og Ubuntu må du først ha `python3-venv`, for eksempel `sudo apt install python3-venv`)

```text
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python manage.py migrate
python manage.py lastinn
python manage.py runserver
```

Åpne så <http://127.0.0.1:8000/> i nettleseren. Stopp serveren med Ctrl+C.

**Admin (valgfritt):** `python manage.py createsuperuser` lager en admin-bruker for `/admin/`. Kommandoen spør etter e-post, ikke brukernavn.

**Miljøvariabler:** `.env.example` virker uten endring. Mangler `.env`, eller er `DJANGO_SECRET_KEY` tom, stopper appen med en melding om å kopiere `.env.example` til `.env`.

**Tester og kodestil:** Testene trenger ikke nett. Finnes Node (20 eller nyere) på maskinen, kjører `python manage.py test` også JavaScript-testen i `tests/js/` (tegntelleren i `forbedring.js`, med Nodes innebygde testkjører og uten pakker). Uten Node hoppes den over. Ruff ligger i `requirements-dev.txt`, som også installerer `requirements.txt`.

```text
pip install -r requirements-dev.txt
python manage.py test
ruff check .
ruff format --check .
```

**Turdatabasen:** `python manage.py lastinn` laster turene i `data/turer.geojson` inn i databasen. Kommandoen oppretter eller oppdaterer turer og startpunkter etter ID og sletter aldri noe, så den kan kjøres så ofte du vil. Er fila ugyldig, stopper den med en norsk melding, og databasen er uendret. Turer i databasen som mangler i fila, blir stående, og kommandoen skriver en advarsel med ID-ene. Med `--fil <sti>` laster du en annen fil enn `data/turer.geojson`. Se [data/README.md](data/README.md).

**Testbrukeren:** `python manage.py lastinn` laster også testbrukeren fra `data/testbruker.toml` (bare når du ikke bruker `--fil`, eller når du oppgir `--testbruker`). Logg inn på `/` med e-post `testbruker@example.com` og passord `Testbruker2026`. Det er ikke en hemmelighet og brukes ikke til annet.

- **Historikken** viser nivåheving og sperre uten at du må gå turer: tre lette grønne turer (én av dem to ganger) gir grunnnivå blått, én vanskelig blå tur gir sperre, og én moderat tur opphever den. Én tur er vurdert med fornøydhet 2, og de to lette utsiktsturene har fornøydhet 4 og 5, så utsikt er turtypen testbrukeren er fornøyd med. Historikk-siden viser alle fem registreringene, og over tabellen står fremgangslinjen «Tre grønne turer som føltes lette – godt gått! 🎉 Neste gang kan du få blå turer.» (FR-17.1). Den forsvinner etter søket i README-en, fordi søket bruker hevingen.
- **Testbrukeren lages på nytt** ved hver kjøring av `lastinn`, også i byggesteget på Vercel. Alle endringer, også sletting av kontoen, forsvinner ved neste kjøring eller publisering.
- **Se hevingen:** velg startpunkt Østmarksetra og varighet 4 timer, og søk. Den blå turen «Nøklevann rundt» kommer først, med setningen «Du får en blå tur fordi de tre siste grønne turene var lette for deg.» Søk du på nytt, er hevingen brukt: «Østmarksetra–Mariholtet» (grønn) kommer først, og hevingssetningen er borte.
- **Se turtypen du er fornøyd med:** søk når hevingen er brukt (søket over er gjort), uten startpunkt og med varighet 3,5 timer. Utsiktsturen «Kolsåstoppen fra Gjettum» kommer først, med setningen «Du får en utsiktstur fordi du har vært fornøyd med utsiktsturer før.» Uten denne preferansen hadde «Østmarksetra–Mariholtet» kommet først. Teksten er foreløpig ([ASSUMPTION], Mikrotekst).
- **Se sperren:** registrer en blå tur som *vanskelig* (for eksempel «Nøklevann rundt») og søk på nytt. Nivåtaket er nå grønt, og forslaget får setningen «Du får en grønn tur igjen fordi den siste blå turen føltes vanskelig.»

**KI-nøkkel:** Appen virker uten nøkkel, og da bruker den reservemalen («Begrunnelse fra mal»). Vil du at KI skal skrive begrunnelsen («✦ Skrevet med KI»), lager du en API-nøkkel på <https://console.anthropic.com/> (krever en konto med kreditt) og legger den inn i `.env` som `ANTHROPIC_API_KEY=...` (se `.env.example`). Start serveren på nytt etterpå (Ctrl+C og `python manage.py runserver`), for `.env` leses bare ved oppstart. Appen bruker modellen `claude-haiku-5-5` (`tjenester/ki/ekte.py`). `.env` ligger i `.gitignore` og skal aldri i git, i chat eller i en logg. Svaret fra KI sjekkes av systemet, og forkastede svar loggføres i `logs/ki.log`. Hvordan du sjekker kvaliteten for hånd, står i [docs/ki-testplan.md](docs/ki-testplan.md). Kravene til denne delen står i [AD-12 i arkitekturen](_bmad-output/planning-artifacts/architecture/architecture-G81-eriksen-2026-11-07/ARCHITECTURE-SPINE.md).

- **Grense på 20 KI-kall per time per nettleser:** Når grensen er nådd, får du «Begrunnelse fra mal» uten melding og uten linje i `logs/ki.log`. Et søk med fritekstønske bruker to kall (tolkingen og begrunnelsen). Grensen følger nettleserøkten, og alle inkognitovinduer i samme nettleser deler økt. Vil du teste videre med en gang, bruker du en annen nettleser, eller du lukker alle inkognitovinduer før du åpner et nytt.

## Publisering på Vercel

Appen ligger på <https://your-next-adventure.vercel.app>, med en Postgres-database hos Neon. Både appen (`fra1`) og databasen ligger i Frankfurt. Siden er beskyttet med Vercel Authentication for alle utrullinger, og åpnes uten Vercel-bruker med delelenken øverst i README (Shareable Link, «Anyone with the link»).

- **`main`** publiseres automatisk til adressen over etter hver merge.
- **Hver pull request** får en egen forhåndsvisning med en egen kopi av databasen (en Neon-gren). Forhåndsvisningen krever innlogging hos Vercel.
- **Byggesteget** står i `pyproject.toml` og kjører `python manage.py migrate --noinput` og så `python manage.py lastinn`, så databasen for miljøet alltid har turene fra `data/turer.geojson`. Stopper ett av stegene, feiler byggingen, og forrige publisering blir stående. Migreringene er derfor bakoverkompatible: de legger bare til, de fjerner ikke og gir ikke nytt navn, og nye felt tillater `null` eller har `db_default`. Vercel kjører `collectstatic` selv. Vercel installerer pakkene fra `[project]` i `pyproject.toml`, og den lista holdes lik `requirements.txt`.
- **Innstillingene** for Vercel gjelder bare når `VERCEL` er satt: `DEBUG` er alltid av, og appen stopper hvis `DJANGO_SECRET_KEY` mangler eller er lik nøkkelen i `.env.example`. Nøklene ligger som miljøvariabler hos Vercel, aldri i repoet.
- **Miljøvariablene** hos Vercel er `DJANGO_SECRET_KEY` (egen tilfeldig verdi for produksjon og forhåndsvisning), `MET_USER_AGENT`, og `DATABASE_URL` og `DATABASE_URL_UNPOOLED` (settes av Neon-integrasjonen). `ANTHROPIC_API_KEY` settes bare for Production, ikke for Preview eller Development, så forhåndsvisninger bruker reservemalen (AR-20, SM-3). Sjekk med `vercel env ls`.
- **Loggen over forkastede KI-svar** går til standard ut hos Vercel, og kjøreloggen der slettes etter 1 time. Kvalitetssikring av KI-svar gjøres derfor lokalt med `logs/ki.log` (rotert hver midnatt, filer eldre enn 30 dager slettes).

Lokal kjøring krever ingenting av dette: uten `DATABASE_URL` bruker appen SQLite, og du trenger verken Vercel, Neon, Vercel CLI eller Node. Regelen står i [AD-15 i arkitekturen](_bmad-output/planning-artifacts/architecture/architecture-G81-eriksen-2026-11-07/ARCHITECTURE-SPINE.md).

## Planlegging og prosess

Appen planlegges med [BMAD](https://github.com/bmad-code-org/BMAD-METHOD) og bygges med Claude Code.

**Planleggingsdokumenter**

- [Product brief (norsk)](docs/product-brief-your-next-adventure-no.md) og [engelsk versjon](docs/product-brief-your-next-adventure-en.md) (utdatert)
- [Tilbakemelding fra faglærer på product brief](docs/tilbakemelding-product-brief.md) og [endringsplanen etter tilbakemeldingen](docs/endringsplan-product-brief.md)
- [Teknisk research om turdata i Oslomarka](_bmad-output/planning-artifacts/research/technical-turdata-oslomarka-2026-10-29/research.md)
- [PRD](_bmad-output/planning-artifacts/prds/prd-G81-eriksen-2026-10-29/prd.md), med [addendum](_bmad-output/planning-artifacts/prds/prd-G81-eriksen-2026-10-29/addendum.md) og [verifisering av graderingsreglene](_bmad-output/planning-artifacts/prds/prd-G81-eriksen-2026-10-29/research-gradering.md)
- UX: [EXPERIENCE.md](_bmad-output/planning-artifacts/ux-designs/ux-G81-eriksen-2026-11-06/EXPERIENCE.md) (flyt og mikrotekst), [DESIGN.md](_bmad-output/planning-artifacts/ux-designs/ux-G81-eriksen-2026-11-06/DESIGN.md) (visuelt uttrykk), wireframes som SVG ([informasjonsarkitektur](_bmad-output/planning-artifacts/ux-designs/ux-G81-eriksen-2026-11-06/wireframes/ia-2026-11-06.svg) og [Olas flyt med kanttilstander](_bmad-output/planning-artifacts/ux-designs/ux-G81-eriksen-2026-11-06/wireframes/flow-ola-2026-11-06.svg), kildefiler i [Excalidraw](_bmad-output/planning-artifacts/ux-designs/ux-G81-eriksen-2026-11-06/wireframes/)) og [mockups](_bmad-output/planning-artifacts/ux-designs/ux-G81-eriksen-2026-11-06/mockups/)
- Arkitektur: [forklaring for sensor](docs/arkitektur.md), [ARCHITECTURE-SPINE.md](_bmad-output/planning-artifacts/architecture/architecture-G81-eriksen-2026-11-07/ARCHITECTURE-SPINE.md) (bindende beslutninger AD-1 til AD-15) og [beslutningsloggen](_bmad-output/planning-artifacts/architecture/architecture-G81-eriksen-2026-11-07/.memlog.md)
- [Epics og stories](_bmad-output/planning-artifacts/epics.md): 6 epics og 41 stories med akseptansekriterier, dekningskart for alle krav og byggerekkefølge

**Prosessdokumentasjon**

- [`.logs/hannah-eriksen/`](.logs/hannah-eriksen/): én logg per KI-økt, med oppgave, plan, resultat og åpne punkter. Nyeste logg ligger øverst.
- [`issues.md`](.logs/hannah-eriksen/issues.md): samlet liste over åpne punkter.
- Gjennomgangene (reviews) av hvert planleggingsdokument ligger ved siden av dokumentet i `_bmad-output/`.
- Etter første utkast av product brief er hver endring gjort på en egen gren og slått sammen med en pull request.

## Mappestruktur

```text
G81-eriksen/
  README.md
  CLAUDE.md              instruksjoner til Claude Code
  manage.py              Djangos kommandolinje (migrate, lastinn, runserver, test)
  pyproject.toml         prosjektoppsett for Vercel (pakker og byggesteg) og Ruff
  vercel.json            oppsett for publisering på Vercel
  requirements.txt       pakker appen trenger
  requirements-dev.txt   i tillegg Ruff for kodestil
  .env.example           mal for miljøvariabler, kopieres til `.env`
  .gitignore             filer som ikke skal i git (blant annet `.env`)
  .gitattributes         linjeskift- og binærregler for git
  .python-version        Python-versjonen
  docs/                  product brief, tilbakemelding, arkitekturforklaring, testplaner og testresultater (brukertest, KI, kartfarger), skjermbilder
  notater/               egne arbeidsnotater
  _bmad-output/          BMAD-dokumenter: research, PRD, UX, arkitektur og epics, med gjennomganger og implementeringsartefakter (specs, sprint-status)
  _bmad/                 BMAD-rammeverket og konfigurasjonen
  .claude/skills/        BMAD-skills og egen sesjonslogg-skill for Claude Code
  .logs/                 logger fra KI-øktene og åpne punkter
  .github/workflows/     README-testen i rent miljø på macOS og Ubuntu (startes for hånd)
```

**Stiler:** designtokens fra DESIGN.md ligger som CSS-variabler i `turforslag/static/css/tokens.css` (den eneste fila med fargeverdier), og grunnoppsett og felles komponenter i `turforslag/static/css/side.css`.

**Selve appen:**

```text
  config/                Django-oppsett (settings, miljø, urls)
  domene/                rene Python-regler uten Django: søk, utvalg, nivå, tid, tekst, økt, tips
  turforslag/            Django-appen: skjemaer, visninger, maler, statiske filer, turmodeller
  tjenester/             tjenester mot eksterne systemer: værvarsel fra MET (`met.py`, med buffer i `Vaerbuffer`) og KI (`ki/`: grensesnitt, ekte og falsk tjeneste, reservemal, sjekk, grense og logg). Har også `models.py`, `apps.py` og `migrations/` for tilstand som deles av KI-grensene. Værtjenesten (epic 5) er ikke laget
  data/                  turdatabasen (`turer.geojson`) og kurateringsliste
  skript/                byggeskript for turdatabasen og kartfarger
  tests/                 tester for domene, web, skript og tjenester
```

Mer om den planlagte strukturen står i [arkitekturen](docs/arkitektur.md).

## Medlemmer

- Hannah Eriksen
