---
title: "PRD: Your Next Adventure"
status: final
created: 2026-10-29
updated: 2026-12-03
---

# PRD: Your Next Adventure

## 0. Om dokumentet

Denne PRD-en beskriver versjon 1 (v1) av *Your Next Adventure*. Prosjektet er et fagprosjekt i IBE160. Dokumentet bygger på:
- product brief (`docs/product-brief-your-next-adventure-no.md`)
- tilbakemeldingen fra faglærer (`docs/tilbakemelding-product-brief.md`)
- den tekniske researchen om turdata i Oslomarka (`_bmad-output/planning-artifacts/research/`)
- UX-spesifikasjonen (`_bmad-output/planning-artifacts/ux-designs/ux-G81-eriksen-2026-11-06/`), se §6.

**Der PRD-en avviker fra briefen, gjelder PRD-en.** Alle avvik står i §9. Avvik som oppstår under implementeringen, føres også i §9 og i endringsloggen, med henvisning til story eller PR. Ved motstrid gjelder PRD-en for krav og budskap, og `EXPERIENCE.md` › Mikrotekst for ordlyd.

**Meldinger beskrives med budskap, ikke ordlyd.** Den ferdige teksten står bare i `EXPERIENCE.md` › Mikrotekst. Ordrett i PRD-en står bare navn på knapper, merker og valg (for eksempel «Nytt forslag» og «✦ Skrevet med KI»), eksempler merket som eksempler, bekledningstipsene i FR-9 og krediteringen i NFR-7.

Alle krav har faste ID-er: UJ for brukerreiser, FR for funksjonelle krav, NFR for ikke-funksjonelle krav og SM for suksessmål. Begrepene i §3 brukes konsekvent. Antakelser og åpne spørsmål samles i §10.

Bakgrunnen for valgene og tekniske detaljer ligger i `addendum.md`, og verifiseringen av graderingsreglene ligger i `research-gradering.md`. Valg av språkmodell og repostruktur avgjøres i arkitekturen. Kostnaden for KI begrenses av grensen for KI-kall i NFR-8.

## 1. Visjon

*Your Next Adventure* er en nettside for nybegynnere som vil på fottur i Oslo-området. Brukeren oppgir hvor lenge hen vil være ute og hvilken dag turen skal være. Hen kan også velge startpunkt og turtype og skrive ønsker i vanlig språk. Tjenesten svarer med ett konkret turforslag: rute på kart, estimert tid, bekledningstips ut fra været og en kort forklaring på hvorfor turen passer.

Problemet er at planleggingen tar for lang tid. Nybegynnere må lete på ut.no, i turkart, i blogger og på Google Maps, og likevel ender de ofte på en tur som er for lett, for hard eller av feil type. Eksisterende verktøy viser det samme til alle.

*Your Next Adventure* tilpasser seg brukeren. En bruker med konto vurderer turene sine, og tjenesten bruker vurderingene til å foreslå riktig nivå og variasjon neste gang. I v1 skjer tilpasningen etter enkle, faste regler som alltid kan forklares. KI hjelper bare med å tolke ønsker og formulere begrunnelser. KI velger aldri en tur utenfor den kuraterte turdatabasen.

På sikt kan tilpasningen gå fra faste regler til å lære av brukerens historikk. Tjenesten kan også utvides til flere regioner og aktiviteter. Ett prinsipp ligger fast: tjenesten forklarer alltid hvorfor en tur blir foreslått.

## 2. Målgruppe

### 2.1 Jobber brukeren vil få gjort

- **Funksjonelt:** Finne en tur som passer tiden og formen min, uten å bruke lang tid på å lete.
- **Emosjonelt:** Føle meg trygg på at turen ikke blir for krevende, og stole nok på forslaget til faktisk å gå turen.
- **Kontekst:** Bestemme meg raskt, ofte spontant, hjemme på PC-en før en fin dag eller på mobilen på vei ut.
- **Over tid:** Få forslag som blir bedre tilpasset meg, og finne igjen turer jeg har gått.

### 2.2 Ikke-brukere i v1

Disse er ikke målgruppen i v1: erfarne turgåere, turister, tilflyttere og alle som vil gå turer utenfor Oslo-området.

### 2.3 Brukerreiser

Den detaljerte flyten for hver reise, med feilveier, står i `EXPERIENCE.md` › Key Flows. Eksempelturen «Granåsen rundt» er oppdiktet. Deler av reisene som bygger på et P2-krav, er merket med kravet og «P2». Kuttes kravet, faller den delen av reisen bort (§7.1).

**UJ-1. Ola tar en spontan tur en fin dag, uten konto.**
Ola er ikke turvant og kjenner ikke marka godt. Han sitter i sofaen med PC-en og vil på tur til helgen, men han vil ikke bruke tid på å planlegge. Han åpner nettsiden som gjest, og søkeskjemaet møter ham med en gang. Han velger to timer, lørdag og turtypen *utsikt*. Startpunkt og fritekstønske hopper han over.

Han får ett turforslag: «Granåsen rundt», med start på Granvannet p-plass. Han ser ruten på kart, merket «rundtur, 3,5 km totalt, ca. 130 høydemeter, ca. 1 t 35 min (pauser ikke inkludert)», og turnivået «Grønn – lett». Han ser også bekledningstips for lørdag (FR-9, P2), en kort begrunnelse merket «✦ Skrevet med KI» og en lenke til turen på ut.no. Turen passer de to timene han har, og den har utsikt, så han bestemmer seg.

Han vil registrere turen etterpå, så han lager konto med e-post og passord. Han kommer tilbake til det samme turforslaget (FR-14) og lar fanen stå åpen.

**Kanttilfelle:** Hadde Ola bedt om *topptur*, og ingen topptur passet innenfor to timer, ville han fått en utsiktstur og en melding om at ingen topptur passer søket hans (FR-8).

**UJ-2. Ola kommer tilbake og får bedre forslag.**
Lørdag ettermiddag, rett etter turen, sitter Ola hjemme ved PC-en, og fanen med turforslaget er fortsatt åpen. For å holde reisen kort antar vi at Ola allerede har registrert to grønne turer vurdert *lett*, fra søk han gjorde i andre faner. Testbrukeren (FR-21) viser den samme hevingen uten at noen må gå turer: der er den tredje turen alt registrert, så det første søket gir blå turer først.

Han trykker «Registrer gjennomført tur» (FR-16) og oppgir dato, brukt tid (1 t 50 min), hvor vanskelig turen føltes (*lett / moderat / vanskelig*) og hvor fornøyd han var (1–5). Han velger *lett* og 5. I historikken står turen øverst, med brukt tid sammen med estimert tid (FR-17). Dette er hans tredje grønne tur vurdert *lett*, så nivåtaket heves til blått (FR-19). Over tabellen står det at han har nådd neste nivå (FR-17.1, P2).

Når han søker igjen, kommer blå turer først, fordi nivåtaket nettopp er hevet (FR-5). Han får en tur merket «Blå – moderat», og begrunnelsen sier: «Du får en blå tur fordi de tre siste grønne turene var lette for deg.» Tjenesten prioriterer turer han ikke har gått. Hadde Ola heller villet ha en lett tur, kunne han skrevet «helst en lett tur» som fritekstønske (FR-11, P2) eller trykket «Nytt forslag», som etter hvert også gir grønne turer. Senere åpner han favoritturen fra historikken. Den vises under «Fra historikken din», med bekledningstips for i dag (FR-9, P2), og han går den igjen (FR-17).

**UJ-3. Ola sletter kontoen.**
Ola vil ikke lenger bruke tjenesten. Han går til Konto og trykker «Slett konto». En egen side spør i nøktern tone «Vil du slette kontoen?» og sier at hele historikken slettes for godt og ikke kan angres. Han bekrefter. Han blir logget ut, står på søkesiden som gjest og får en kvittering på at kontoen er slettet (FR-15).

## 3. Begreper

- **Tur:** En kuratert fottur i turdatabasen. Hver tur har navn, startpunkt, rutelinje, lengde, høydemeter, nedstigning, høydeprofil, form (tur-retur eller rundtur), turnivå, én eller flere turtyper, estimert tid og en valgfri ut.no-lenke.
- **Tur-retur / rundtur:** En tur-retur går samme vei tilbake. Lengde, høydemeter og nedstigning lagres da for én vei. En rundtur går i ring. Da lagres verdiene for hele runden.
- **Høydemeter:** Samlet stigning. **Nedstigning:** Samlet nedstigning.
- **Turdatabase:** En samling på 15–30 turer i Oslo-området som er kuratert på forhånd.
- **Startpunkt:** Et navngitt sted der en eller flere turer starter. Velges fra en liste, eller ved klikk på kartet over Oslomarka (bred skjerm).
- **Turtype:** *marka*, *utsikt* eller *topptur*. En tur kan ha flere turtyper.
- **Turnivå:** Farge (grønn, blå, rød eller svart) satt etter Merkehåndbokas graderingsmal (FR-2). Rekkefølgen er grønn < blå < rød < svart. Hver farge har et vurderingsord: grønn = *lett*, blå og rød = *moderat*, svart = *vanskelig*.
- **Varighet:** Hvor lenge brukeren vil være ute, valgt i halvtimessteg (FR-4).
- **Kjerneflyt:** søke som gjest → få turforslag → lage konto → registrere turen som gjennomført med vurdering → søke på nytt (UJ-1 og UJ-2).
- **Søk:** Det brukeren sender inn: varighet, dato, og eventuelt startpunkt, turtype og fritekstønske.
- **Økt:** Perioden fra et søk sendes til et nytt søk sendes eller fanen lukkes (FR-7). Hver fane har sin egen økt.
- **Fritekstønske:** Valgfri tekst i vanlig språk, for eksempel «helst ved vann». Tolkes av KI.
- **Turforslag:** Én tur vist som svar på et søk, med begrunnelse.
- **Turforslag fra historikken:** En tur brukeren selv åpner fra historikken. Den vises som et turforslag, men regnes ikke som et forslag fra tjenesten i FR-5, FR-19 og SM-C1 (FR-17).
- **Begrunnelse:** En kort tekst om hvorfor turen passer søket. Skrives av KI eller lages fra en fast mal (FR-12, FR-13, FR-17).
- **Estimert tid:** Gangtid for hele turen, beregnet med sveitsisk regel og påslag for nybegynnere (FR-3). Pauser er ikke inkludert.
- **Bekledningstips:** Råd om klær og utstyr ut fra værvarselet for startpunktet og datoen (FR-9).
- **Gjest:** En person som ikke er logget inn.
- **Bruker:** En person med konto som er logget inn. Der «brukeren» står om søk og turforslag, gjelder det både gjest og bruker.
- **Gjennomført tur:** En tur som brukeren har registrert som gått, med dato og vurdering.
- **Vurdering:** Brukt tid, opplevd vanskelighet (*lett / moderat / vanskelig*) og fornøydhet (1–5).
- **Historikk:** Brukerens liste over gjennomførte turer med vurderinger.
- **Nivåtak:** Det høyeste turnivået systemet foreslår for en bruker. Nivåtaket er en hard grense (FR-19).
- **Grunnnivå:** Nivået brukeren har nådd gjennom hevinger. Nivåtaket er lik grunnnivået når ingen sperre er aktiv (FR-19).
- **Sperre:** En midlertidig senking av nivåtaket under grunnnivået etter en tur vurdert *vanskelig* (FR-19).
- **Reserveløsning:** Regelbasert oppførsel når KI mangler eller feiler (FR-13).
- **Testbruker:** En ferdig konto med oppdiktet historikk som viser personaliseringen.

## 4. Funksjoner

### 4.1 Turdatabase

**Beskrivelse:** All turdata kommer fra turdatabasen, som er kuratert og bygget på forhånd. Appen henter ingen turdata fra eksterne tjenester mens den kjører.

#### FR-1: Kuratert turdatabase
Systemet har en turdatabase med 15–30 turer i Oslo og Bærum. De første 15 turene er P1 og oppfyller alle kravene under *Sammensetning*. Tur 16–30 er P2 (§7.1). Gjelder UJ-1 og UJ-2.
- **Felt:** Hver tur har alle feltene som er listet under *Tur* i §3. Kilde og lisens er registrert for hver tur.
- **Kilder:**
  - Rutelinjene kommer fra Turrutebasen fra Kartverket.
  - OpenStreetMap (OSM) brukes bare som supplement for turer som mangler i Turrutebasen. OSM-data hentes i ett håndplukket engangsuttrekk med færre enn 100 OSM-objekter totalt (ODbL, se addendum). OSM brukes også i bakgrunnskartet på Søk (`data/sokkart.json`), se §9.
  - Høydemeter, nedstigning og høydeprofil beregnes fra Kartverkets høydedata med støyfiltrering når turdatabasen bygges (se addendum). For minst tre turer kontrolleres verdiene mot en publisert høydeprofil.
- **Sammensetning:**
  - Flertallet av turene er grønne eller blå.
  - Databasen har minst én svart tur, minst tre toppturer og minst fem utsiktsturer.
  - Hver turtype har minst én grønn tur med estimert tid under 2 timer, der terrenget gjør det mulig.
  - Hvert startpunkt har minst to turer.
- Hver rutelinje er kontrollert manuelt for sammenheng og riktig startpunkt.

#### FR-2: Gradering etter fast regel
Systemet setter turnivå ut fra lengde og høydemeter etter Merkehåndboka (2019, s. 100–101).

| Turnivå | Lengde | Høydemeter |
|---|---|---|
| Grønn | under 5 km | under 300 |
| Blå | under 10 km | under 600 |
| Rød | under 20 km | under 1000 |
| Svart | over grensen for rød | over grensen for rød |

- Turen får den strengeste av de to fargene som lengden og høydemeterne gir. En verdi som ligger akkurat på en grense, graderes opp.
- Tur-retur graderes etter verdiene for én vei, og rundtur etter verdiene for hele runden, slik standarden gjør.
- Graderingen tar ikke hensyn til terreng, eksponering eller føre (se FR-6).

#### FR-3: Estimert tid
Systemet beregner estimert tid for hele turen slik:
- **Sveitsisk regel:** 15 min per km, pluss 15 min per 100 høydemeter, pluss 15 min per 200 m nedstigning. Leddene summeres.
- **Påslag for nybegynnere:** 15 %.
- **Avrunding:** Tiden vises avrundet til nærmeste 5 minutter.

Detaljer:
- For tur-retur regnes lengde, høydemeter og nedstigning for begge veier. Høydemeterne tilbake er lik nedstigningen ut, og nedstigningen tilbake er lik høydemeterne ut.
- **Regneeksempel:** En tur-retur er 3 km én vei, med 150 høydemeter og 0 m nedstigning ut. Hele turen blir da 6 km med 150 høydemeter og 150 m nedstigning. Det gir (90 + 22,5 + 11,25) × 1,15 = 142,3 min, som vises som «ca. 2 t 20 min».
- Estimert tid vises alltid med teksten «pauser ikke inkludert».
- KI beregner aldri estimert tid eller turnivå.

### 4.2 Søk

**Beskrivelse:** Søkeskjemaet er kort og raskt å fylle ut, både på PC og på mobil. Gjest og bruker ser det samme skjemaet. Gjelder UJ-1.

#### FR-4: Søkeskjema
Gjest eller bruker kan søke etter tur ved å oppgi:

| Felt | Påkrevd | Regler |
|---|---|---|
| Varighet | ja | Velges fra en liste med verdier fra 1 til 12 timer, i halvtimessteg (endret 2026-11-26, Story 1.8: de lengste turene tar nesten 10 t) |
| Dato | ja | Standardverdi er i dag. Tillatt periode er fra i dag til 30 dager frem |
| Turtype | nei | Én av turtypene eller «Alle turtyper». «Alle turtyper» er forvalgt |
| Startpunkt | nei | Velges fra en liste som bare viser startpunkter i turdatabasen. Under lista står en fast hjelpetekst om at turene foreløpig bare dekker Oslo-området |
| Fritekstønske | nei | Maks 200 tegn. P2: feltet finnes bare med FR-11 |

Rekkefølgen og oppsettet i skjemaet står i `DESIGN.md` › Layout & Spacing.

- Alle felt har synlige etiketter.
- Hvis et felt er ugyldig, vises en feilmelding ved feltet, og søket sendes ikke. Ugyldig betyr manglende varighet eller dato, en dato utenfor tillatt periode eller et for langt fritekstønske.
- Valideringen skjer også på serveren.

### 4.3 Turforslag

**Beskrivelse:** Tjenesten viser ett turforslag om gangen. Systemet filtrerer først turdatabasen med faste regler og rangerer deretter turene som er igjen. Gjelder UJ-1 og UJ-2.

#### FR-5: Utvalg og rangering
1. **Filter (harde krav):**
   - Estimert tid er kortere enn eller lik varigheten.
   - Turnivået er ikke høyere enn brukerens nivåtak (FR-19).
   - Turen passer valgt turtype og valgt startpunkt, hvis brukeren har valgt dem.
2. **Rangering, i denne rekkefølgen:**
   1. Turer brukeren ikke har gått, kommer foran gjennomførte turer. Gjennomførte turer med fornøydhet 1–2 kommer sist.
   2. Turer som passer fritekstønsket (FR-11, P2), kommer foran andre. Et ønske som «helst en lett tur» går derfor foran punkt 3.
   3. **Nivåheving:** I det første søket etter at nivåtaket er hevet (FR-19), kommer turer med turnivå lik det nye nivåtaket foran turer under det.
   4. Turer med en foretrukket turtype (FR-20, P2) kommer foran andre.
   5. Står turene fortsatt likt, vinner turen med estimert tid nærmest varigheten.
   6. Står turene fortsatt likt, avgjør tur-ID-en, slik at rekkefølgen alltid er den samme.
- Rangeringen utelukker aldri gjennomførte turer helt.
- «Nytt forslag» (FR-7) går videre nedover i rangeringen. Etter en nivåheving kan brukeren derfor fortsatt få grønne turer.

#### FR-6: Visning av turforslag
Turforslaget viser:
- rutelinjen på kart
- en turillustrasjon: en høydeprofil med høydetall, avstandsakse og markører, laget fra turdataene (FR-1). Turillustrasjonen er P2 (§7.1)
- turnivå med farge **og** tekst, for eksempel «Blå – moderat», og en kort forklaring på at nivået er beregnet etter Merkehåndbokas mal ut fra lengde og høydemeter, og at terreng og føre ikke er vurdert
- treff på valgt turtype, hvis brukeren har valgt en
- om turen er tur-retur eller rundtur, tydelig merket
- startpunktets navn, for eksempel «Start: Granvannet p-plass»
- total lengde for hele turen
- estimert tid med «pauser ikke inkludert»
- bekledningstips (FR-9, P2)
- begrunnelsen med KI-merke og forklaringspanel (FR-12)
- lenke til ut.no, hvis turen har en
- kreditering av kart-, rute- og værdata (NFR-7)
- «Kartet i tekst»: en synlig tekstbeskrivelse av ruten som minst nevner startpunkt, form, total lengde, høydemeter og laveste og høyeste punkt. Den er også kartets tekstalternativ for skjermlesere.

Turillustrasjonen og «Kartet i tekst» lages av systemet fra turdataene, aldri av KI.

#### FR-7: Nytt forslag
Brukeren kan be om et nytt turforslag. Hen får da neste tur i rangeringen, aldri en tur som allerede er vist i samme økt. Når alle treff er vist, kommer en melding om at brukeren har sett alle turene som passer søket, med forslag til hva hen kan endre (FR-8) og et valg om å starte fra første turforslag igjen.
- **Økt (§3):** Ny innlasting av siden beholder turforslaget og listen over turer som er vist. Et turforslag lever bare i økten, og det finnes ingen delbar lenke til det. Å åpne et turforslag fra historikken endrer ikke økten.

#### FR-8: Ingen treff og utsiktstur i stedet for topptur
- **Ingen topptur passer søket:** Gjelder uansett grunn (tid, startpunkt eller nivåtak). Systemet viser en utsiktstur som passer søket og en melding om at ingen topptur passer søket. Passer heller ingen utsiktstur, gjelder punktet om ingen treff. (Endret 2026-11-26, Story 1.8.)
- **Bare turer over nivåtaket passer søket:** Systemet viser en melding om det, ikke en tur over nivåtaket. Meldingen tilpasses brukertypen:
  - **Gjest:** Som ny bruker får hen grønne turer. Lager hen konto og vurderer turene sine, tilpasses forslagene etter hvordan turene kjentes. Meldingen lover ikke lengre eller hardere turer (SM-C1).
  - **Bruker uten historikk:** Samme budskap, men meldingen ber brukeren registrere og vurdere turene hen går, i stedet for å lage konto.
  - **Bruker med historikk:** Meldingen sier hvilket turnivå tjenesten nå foreslår turer opp til, og at ingen av disse turene passer søket.

  Budskapet er et krav. Ordlyden står i `EXPERIENCE.md` › Mikrotekst og er foreløpig for bruker uten historikk og bruker med historikk (§10).
- **Ingen treff i det hele tatt:** Systemet viser konkrete forslag til hva brukeren kan endre: lengre varighet, et annet startpunkt eller en annen turtype. Forslagene nevner stedet og tiden på beste tur.

### 4.4 Vær og bekledning

**Beskrivelse:** Systemet henter værvarsel fra MET (Yr) for startpunktet og datoen og bruker varselet til bekledningstips. MET-vilkårene krever tre ting: værdata hentes via appens egen server og mellomlagres, kallene har en identifiserende User-Agent, og koordinatene har maks 4 desimaler (detaljer i addendum). Gjelder UJ-1.

#### FR-9: Bekledningstips
Turforslaget viser bekledningstips ut fra værvarselet for startpunktet på dagtid (kl. 10–16) på den valgte datoen. For et turforslag fra historikken gjelder tipsene i dag (FR-17). Tipsene lages etter faste regler, ikke av KI. Flere tips kan vises samtidig.

| Vilkår | Bekledningstips |
|---|---|
| Nedbør ≥ 0,5 mm i perioden | «Fare for nedbør – husk regntøy» |
| Laveste temperatur under 5 °C | «Kaldt – ta med lue, votter og et varmt mellomlag» |
| Laveste temperatur 5–15 °C | «Ta med et ekstra lag» |
| Høyeste temperatur over 20 °C | «Varmt – ta med drikke og solbeskyttelse» |
| Vind ≥ 8 m/s | «Mye vind – ta med vindtett jakke» |
| Alltid | «Gode sko og litt mat og drikke» |

#### FR-10: Mangler værvarsel
Hvis MET ikke har varsel for datoen (i praksis mer enn ca. 9–10 dager frem), eller ikke svarer, viser systemet turforslaget uten bekledningstips og med en melding om hvorfor.

### 4.5 KI-assistanse

**Beskrivelse:** KI er et tillegg og ikke en forutsetning. Kjerneflyten fungerer fullt ut uten KI-nøkkel. Bakgrunnen for dette valget står i addendum.

#### FR-11: Tolking av fritekstønske
Når brukeren har skrevet et fritekstønske, får KI bare fritekstønsket og turene som har kommet gjennom filteret i FR-5. KI svarer med ID-ene til turene som passer ønsket, og svaret brukes som kriterium 2 i rangeringen. Fritekstønsket behandles som data og aldri som instruksjoner til systemet. Gjelder UJ-1.

#### FR-12: Begrunnelse
- Begrunnelsen nevner minst varigheten, og turtypen og fritekstønsket hvis brukeren har oppgitt dem. Unntak: reservemalen nevner ikke fritekstønsket (FR-13).
- Når KI er tilgjengelig, skriver KI begrunnelsen. Ellers lages den fra reservemalen (FR-13).
- Begrunnelsen har maks 300 tegn. Grensen gjelder hele begrunnelsen slik brukeren ser den, etter innsetting av verdier og med personaliseringssetningen. Overskrides grensen, brukes reservemalen (FR-13).
- Har en personaliseringsregel påvirket valget, legger systemet til en personaliseringssetning fra setningsmalen. En regel har påvirket valget når den valgte turen har et turnivå som bare er tillatt fordi nivåtaket er hevet (FR-19), eller når turen er prioritert av nivåhevingen i FR-5. Setningen avhenger av når hevingen skjedde:
  - I det første søket etter en heving (FR-5 punkt 2.3) forklarer setningen hevingen. Eksempel: «Du får en blå tur fordi de tre siste grønne turene var lette for deg.»
  - I senere søk forklarer setningen nivået, fordi de tre lette turene da kan ligge langt tilbake. Eksempel: «Du får en blå tur fordi du har nådd blått nivå.» Teksten ved sperre og turtypepreferanse er et åpent punkt (§10).
- KI skriver aldri tall eller turnivå. KI-teksten har plassholderne `{tid}`, `{varighet}`, `{lengde}` og `{nivå}`, og systemet setter inn verdiene fra turdatabasen (FR-1 til FR-3) og søket (se addendum).
- **KI-merke:** Rett over begrunnelsen står «✦ Skrevet med KI» når KI har skrevet den. Er begrunnelsen laget fra en mal, står «Begrunnelse fra mal» i stedet.
- Turforslag fra historikken følger FR-17.
- **Forklaringspanel:** Brukeren kan felle ut «Slik lager jeg forslaget». Panelet er lukket som standard, og teksten sier i jeg-form at
  - ruten, tiden og nivået kommer fra Kartverkets turdata og faste formler, ikke fra KI
  - tiden kan bomme med rundt 15 %, og nybegynnere bruker ofte lenger tid enn beregnet
  - KI tolker ønsket og skriver begrunnelsen, og KI kan ta feil
  - til KI sendes bare søket, turen og ønsket brukeren eventuelt skriver, aldri e-post eller historikk.

  Ordlyden står i `EXPERIENCE.md` › Component Patterns (Forklaringspanel).

#### FR-13: Validering og reserveløsning
- Systemet forkaster et KI-svar som:
  - viser til en tur utenfor de filtrerte treffene
  - er tomt eller ugyldig
  - gir en begrunnelse over 300 tegn slik brukeren ser den, etter innsetting av verdier og med personaliseringssetningen (FR-12)
  - har tall eller turnivå i begrunnelsen utenfor plassholderne (FR-12)
  - kommer etter tidsgrensen på 5 sekunder.
- Da brukes reserveløsningen: fritekstønsket ignoreres, og begrunnelsen lages fra reservemalen. Forkastede KI-svar logges, slik at de kan brukes i kvalitetssikringen. Hva loggen inneholder, står i NFR-5.
- Reserveløsningen brukes også når KI-nøkkelen mangler, og når grensen for KI-kall er nådd (NFR-8).
- Har brukeren skrevet et fritekstønske som ble ignorert, viser systemet en melding om at ønsket ikke kunne tas hensyn til denne gangen. KI-merket viser «Begrunnelse fra mal» (FR-12). Reservemalen viser aldri til fritekstønsket.
- Ønsket regnes som ignorert bare når tolkingen (FR-11) forkastes eller ikke kan gjøres. Forkastes bare begrunnelsen for en tur, brukes reservemalen for den turen uten melding, fordi ønsket alt er brukt i rangeringen.

### 4.6 Konto

**Beskrivelse:** Konto er valgfri. Den gir vurdering, historikk og personalisering. Gjelder UJ-1, UJ-2 og UJ-3.

#### FR-14: Lage konto, logge inn og logge ut
- Gjest kan lage konto med e-post og passord. Passordet må ha minst 8 tegn og lagres bare som hash.
- Hvis e-posten allerede er registrert, viser systemet en melding om at kontoen ikke kunne lages, med forslag om å logge inn.
- Ved feil innlogging viser systemet en melding om at e-post eller passord er feil, uten å si hvilket av dem som er feil.
- Bruker kan logge ut.
- Når en gjest prøver en funksjon som krever konto, blir hen bedt om å logge inn eller lage konto. Turforslaget gjesten så på, beholdes gjennom kontooppretting og innlogging.
- En gjest som har trykket «Registrer gjennomført tur», går etter innlogging eller kontooppretting rett inn i registreringen av den turen (FR-16).

#### FR-15: Slette konto
Bruker kan slette kontoen sin etter å ha bekreftet det på en egen side. Gjelder UJ-3.
- Da slettes kontoen permanent, sammen med e-post, passord-hash og all historikk og alle vurderinger. Brukeren blir logget ut og får som gjest en kvittering på at kontoen er slettet.
- Feiler slettingen, slettes ingenting, og brukeren får en feilmelding med neste steg.
- Avbryter brukeren, endres ingenting.

### 4.7 Vurdering og historikk

#### FR-16: Registrere gjennomført tur
Bruker kan registrere en tur som gjennomført, enten direkte fra turforslaget eller fra historikken. Gjelder UJ-2.
- Bruker oppgir:
  - dato (standardverdi er i dag, og datoen kan ikke være frem i tid)
  - brukt tid (fra 10 minutter til 24 timer)
  - opplevd vanskelighet (*lett / moderat / vanskelig*)
  - fornøydhet (1–5).
- Alle feltene er påkrevd.

#### FR-17: Se historikk
Bruker kan se historikken sin med tur, dato og vurdering, der brukt tid vises sammen med estimert tid. Historikken viser høyst 20 turer per side, nyeste først, og datoen har år. Bruker kan åpne en tur fra historikken og få den vist som turforslag fra historikken (§3). Gjelder UJ-2.
- **Over nivåtaket:** Bruker kan åpne en tur fra historikken også når turnivået er over det nåværende nivåtaket. Det er brukerens eget valg, så den harde grensen i FR-19 og kontrollen i SM-C1 gjelder ikke. Turforslaget viser da en merknad om at turen er over nivået tjenesten foreslår nå.
- **Turforslag fra historikken** avviker fra et vanlig turforslag:
  - Linjen «Fra historikken din» står i stedet for søkeoppsummeringen.
  - Begrunnelsen lages fra en fast mal uten KI, for eksempel «Du gikk denne turen 12. oktober og ga den 5 av 5.» KI-merket viser «Begrunnelse fra mal» (FR-12), og kravet i FR-12 om å nevne varigheten gjelder ikke.
  - Bekledningstipsene gjelder i dag (FR-9, P2).
  - «Nytt forslag» (FR-7) er byttet ut med «Finn en ny tur», som går til søket.

#### FR-17.1: Fremgang mot neste nivå (P2, §7.1)
Historikken kan vise hvor nær brukeren er neste nivåheving etter FR-19 og FR-5. Ordlyden står i `EXPERIENCE.md` › Mikrotekst. Gjelder UJ-2.

### 4.8 Personalisering

**Beskrivelse:** Personaliseringen bruker faste regler som kan forklares. Reglene bygger på briefen (SC 5–8), og endringene står i §9.

#### FR-18: Startnivå
Gjest og bruker uten historikk har grønt nivåtak. De får altså bare grønne turer.

#### FR-19: Nivåregler
- **Nivåtak og grunnnivå:** Nivåtaket er lik grunnnivået, eller lik sperrenivået så lenge en sperre er aktiv. Grunnnivået starter på grønt (FR-18) og endres bare ved heving.
- **Heving:** Når tre gjennomførte turer med turnivå lik grunnnivået er vurdert *lett* mens ingen sperre er aktiv, hever systemet grunnnivået ett nivå. Vurderingene trenger ikke komme etter hverandre. De telles fra siste heving eller siste tur vurdert *vanskelig*, det som kom sist. *Moderat* verken teller eller nullstiller. Svart er øverste nivå og heves ikke.
- **Sperre:** Når en tur er vurdert *vanskelig*, nullstilles telleren for heving. Nivåtaket senkes midlertidig til nivået under turnivået for turen, men aldri under grønt, hvis det er lavere enn nivåtaket. Sperren endrer ikke grunnnivået.
- **Oppheving:** Sperren oppheves når en tur, uansett hvilken, er vurdert *lett* eller *moderat*. Nivåtaket går da tilbake til grunnnivået. Registreringen som opphever sperren, teller ikke mot heving, og en opphevet sperre er ikke en heving (FR-5).
- **Hard grense:** Turer over nivåtaket blir aldri foreslått (FR-5). Turforslag fra historikken følger FR-17.
- **Gjentakelser:** Hver registrering av en gjennomført tur teller, også når samme tur registreres flere ganger.
- **Rekkefølge:** Registreringene behandles i datorekkefølge, og registreringer med samme dato i den rekkefølgen de ble registrert. En registrering med en tidligere dato kan derfor endre nivåtaket.

**Eksempler.** Hvert eksempel er et testtilfelle (SM-2). «Teller» er antall turer vurdert *lett* mot neste heving.

| # | Før | Registrering | Etter |
|---|---|---|---|
| 1 | Grunnnivå grønt, teller 2 | Grønn tur, *lett* | Grunnnivå og nivåtak blått, teller 0 (UJ-2) |
| 2 | Grunnnivå grønt, teller 1 | Grønn tur, *moderat* | Uendret: grunnnivå grønt, teller 1 |
| 3 | Grunnnivå blått, teller 2 | Grønn tur, *lett* | Uendret. Bare turer med turnivå lik grunnnivået teller |
| 4 | Grunnnivå blått, teller 2 | Blå tur, *vanskelig* | Sperre: nivåtak grønt, grunnnivå blått, teller 0 |
| 5 | Som etter eksempel 4 | Grønn tur, *lett* | Sperren oppheves: nivåtak blått, teller 0 |
| 6 | Som etter eksempel 4 | Grønn tur, *vanskelig* | Uendret: sperren er aktiv, nivåtak grønt |
| 7 | Grunnnivå blått, teller 1 | Grønn tur, *vanskelig* | Sperre: nivåtak grønt, teller 0 |
| 8 | Grunnnivå grønt, teller 2 | Grønn tur, *vanskelig* | Ingen sperre (allerede grønt), teller 0 |
| 9 | Grunnnivå rødt | Blå tur, *vanskelig* | Sperre: nivåtak grønt, grunnnivå rødt |
| 10 | Grunnnivå blått, teller 0 | Rød tur fra historikken (FR-17), *lett* | Uendret. Turer over grunnnivået teller ikke |
| 11 | Grunnnivå svart, teller 2 | Svart tur, *lett* | Uendret: svart heves ikke |
| 12 | Grunnnivå grønt, teller 0 | Samme grønne tur tre ganger, *lett* | Grunnnivå og nivåtak blått |

#### FR-20: Turtypepreferanse
Turtyper fra gjennomførte turer med fornøydhet 4–5 er foretrukne turtyper. Turer med slike turtyper rangeres høyere (FR-5).

### 4.9 Testbruker

#### FR-21: Testbruker
Systemet leveres med en testbruker med oppdiktet historikk. Testbrukeren viser nivåheving, sperre og turtypepreferanse (FR-18 til FR-20) uten at noen må gå turer. Innloggingsdataene står i README. Testbrukerens e-postadresse er reservert og kan ikke brukes til en vanlig konto.

## 5. Tverrgående ikke-funksjonelle krav

- **NFR-1 Kjørbarhet:**
  - Appen kan installeres og startes lokalt med README som eneste veiledning, på under 20 minutter og uten ekte nøkler.
  - Kart, vær og turdatabase fungerer uten nøkler.
  - Turdatabasen og testbrukeren lastes automatisk ved oppstart eller med én kommando.
  - `.env.example` følger med, og hemmeligheter ligger aldri i repoet eller i git-historikken.
- **NFR-2 Stabilitet:**
  - Appen tåler feil input, gjentatte handlinger og dobbel innsending uten å krasje. Automatiske tester dekker dobbel innsending og feil input (SM-2).
  - Alle tilstander i §6 viser enten et turforslag eller en forklaring med neste steg.
- **NFR-3 Mobil:**
  - Siden fungerer ned til 360 px bredde uten horisontal rulling (reflow ved 320 px: NFR-4). Bare kartet og historikktabellen kan rulle i egen beholder.
  - På mobil er turnivået, den estimerte tiden og treff på valgt turtype synlige uten rulling. Kartet og bekledningstipsene nås med kort rulling. Rekkefølgen står i `EXPERIENCE.md` › Turforslag – rekkefølge.
  - Knapper er minst 44 × 44 px.
- **NFR-4 Universell utforming:** WCAG 2.1 AA er målet. Det betyr minst:
  - kontrast på minst 4,5:1
  - alle handlinger i kjerneflyten kan gjøres med tastatur
  - feilmeldinger er koblet til feltet og leses opp av skjermleser
  - kartet holder ikke på tastaturfokus
  - informasjon gis aldri bare med farge
  - dynamisk tilpasning (reflow) ved 320 px bredde.

  Kravet verifiseres med et automatisk verktøy og sjekklisten i `EXPERIENCE.md` › Accessibility Floor (SM-4).
- **NFR-5 Personvern:**
  - Systemet samler inn så lite data som mulig. Det lagrer bare e-post, passord som hash, historikk og vurderinger.
  - Systemet sporer ikke posisjon.
  - Ingen personopplysninger sendes til KI-leverandøren. KI får bare søket, turene som kan foreslås og fritekstønsket (FR-11). Fritekstønsket sendes slik det er skrevet, så hjelpeteksten under feltet ber brukeren la være å skrive navn eller andre personopplysninger (FR-4).
  - **Logg over forkastede KI-svar (FR-13):** Loggen har tidspunkt, kalltype (tolking eller begrunnelse), årsak og KI-svaret. Den har aldri fritekstønsket, e-post eller bruker-ID. KI-svaret kan sitere ønsket, men kan ikke knyttes til en person. Lokalt ligger loggen i en fil som aldri legges i git, og linjer eldre enn 30 dager slettes. På den publiserte siden (NFR-10) går loggen til kjøreloggen hos Vercel, som slettes etter 1 time. Kvalitetssikringen av KI-svar gjøres derfor lokalt.
  - På den publiserte siden lagres dataene i en database i EU (NFR-10).
  - Skjermen Konto viser en kort personverntekst i jeg-form om punktene over. Ordlyden står i `EXPERIENCE.md` › Mikrotekst og er foreløpig (§10).
- **NFR-6 Sporbarhet:** Kode, tester, stories, commits og PR-er viser til FR- og NFR-ID-ene i denne PRD-en.
- **NFR-7 Kreditering:** Appen viser kreditering slik lisensene krever, minst «© Kartverket», «© OpenStreetMap contributors» med lenke, og «Data fra MET Norge» der værdata vises (MET anbefaler «Data from MET Norway»).
- **NFR-8 Sikkerhet:**
  - En bruker kan bare se og endre sin egen historikk og konto.
  - All input valideres på serveren.
  - Fritekstønsket behandles som data og ikke som instruksjoner (FR-11). KI-svar valideres alltid (FR-13).
  - **Grense for KI-kall:** Systemet gjør maks 20 KI-kall per nettleser de siste 60 minuttene og maks 200 KI-kall totalt per kalenderdøgn. Et kall teller når det sendes, også om svaret forkastes. Over en grense brukes reserveløsningen (FR-13) med de vanlige meldingene, uten egen feilmelding. Grensen begrenser også kostnaden.
  - **Grense for innloggingsforsøk:** Etter 5 mislykkede innlogginger med samme e-post i løpet av 15 minutter avvises nye forsøk med den e-posten til perioden er over. Meldingen ber brukeren prøve igjen senere og sier ikke om e-posten har en konto. Grensen gjelder også innloggingen i admin.
- **NFR-9 Mørk modus (P2, §7.1):** Siden følger innstillingen for lys eller mørk modus på enheten. Det finnes ingen egen bryter.
- **NFR-10 Publisering:**
  - Appen publiseres på Vercel, den eneste publiseringsløsningen emnet tilbyr. Hver endring i `main` publiseres automatisk, og adressen står i README.
  - Den publiserte siden har hele kjerneflyten, også testbrukeren (FR-21) og KI innenfor grensen i NFR-8. Testbrukeren lages på nytt ved hver publisering, så endringer andre har gjort i den, forsvinner.
  - Hver pull request får en forhåndsvisning med egen database, så den ikke endrer data på den publiserte siden.
  - Nøkler og hemmeligheter ligger bare i miljøvariablene hos Vercel, aldri i repoet.
  - Lokal kjøring etter README (NFR-1) er fortsatt et krav, fordi sensor kjører appen selv.

## 6. Plattform, skjermer og tone

Nettside på norsk. Den lages for PC først, med en enkel, stablet mobilutgave i v1. NFR-3 gjelder fullt ut, og mørk modus står i NFR-9. Siden publiseres på Vercel (NFR-10) og kan også kjøres lokalt (NFR-1). V1 har ingen mobilapp.

**Skjermer:**
- Søk
- Turforslag
- Logg inn / Lag konto
- Registrer gjennomført tur
- Historikk
- Konto, med personverntekst (NFR-5) og sletting med egen bekreftelsesside (FR-15)

**Tilstander som skal designes:**
- laster
- feil i skjemaet (FR-4)
- ingen treff og ingen treff innenfor nivåtaket (FR-8)
- alle forslag er vist (FR-7)
- uten værvarsel (FR-10, P2)
- reserveløsning (FR-13)
- gjest som møter krav om konto (FR-14)
- turforslag fra historikken, også over nivåtaket (FR-17)
- turforslaget finnes ikke lenger, fordi fanen er lukket eller adressen er åpnet direkte (FR-7)

**UX-spesifikasjon:** `DESIGN.md` og `EXPERIENCE.md` i `../../ux-designs/ux-G81-eriksen-2026-11-06/` er UX-spesifikasjonen. `EXPERIENCE.md` › Mikrotekst har tekstene i grensesnittet som PRD-en ikke gir. Wireframes:
- [Skjermer, ruter og tilgang](../../ux-designs/ux-G81-eriksen-2026-11-06/wireframes/ia-2026-11-06.excalidraw)
- [UJ-1, UJ-2 og kanttilstander](../../ux-designs/ux-G81-eriksen-2026-11-06/wireframes/flow-ola-2026-11-06.excalidraw)

**Stemme og tone:** Tjenesten snakker i jeg-form, og brukeren tiltales med du. Tonen er innbydende og trygg, og nøktern ved feil, innlogging og sletting. Tjenesten overselger ikke KI eller «læring» og forklarer alltid hvorfor en tur blir foreslått.

## 7. Scope

### 7.1 Med i v1

Alle funksjonene i §4 (FR-1 til FR-21 og FR-17.1) og alle NFR-ene i §5 (NFR-1 til NFR-10).

**Prioritering:**
- **P1, må leveres:** FR-1 til FR-8 (FR-1 med 15 turer og FR-6 uten turillustrasjon), FR-12 og FR-13 (begrunnelse skrevet av KI og begrunnelse fra mal som reserveløsning, KI-merke og forklaringspanel), FR-14 til FR-19 (uten FR-17.1), FR-21, NFR-1 til NFR-8 og NFR-10.
- **P2, kuttes først hvis tiden ikke strekker til**, i denne rekkefølgen:
  1. FR-17.1 (fremgang mot neste nivå)
  2. NFR-9 (mørk modus)
  3. Turillustrasjonen i FR-6
  4. FR-11 (KI-tolking av fritekstønske)
  5. FR-9 og FR-10 (bekledningstips)
  6. FR-20 (turtypepreferanse)
- **Tur 16–30 (FR-1)** er også P2. De legges til én og én når P1 er levert, og arbeidet kan stoppe ved et hvilket som helst antall. Stoppet på 24 turer (se §9).
- **Følger av kutt:**
  - Kuttes turillustrasjonen, viser turforslaget fortsatt kart og «Kartet i tekst», og Søk og turoppsummeringen vises uten illustrasjon. Høydeprofilen beregnes fortsatt (FR-1).
  - Kuttes FR-11, skjules fritekstfeltet i FR-4, og punkt 2 i rangeringen i FR-5 faller bort. Begrunnelsen nevner aldri fritekstønsket (FR-12), meldingen om ignorert ønske i FR-13 vises aldri, og forklaringspanelet mister setningen om at KI tolker ønsket. Etter en nivåheving (FR-5) får brukeren da grønne turer bare med «Nytt forslag». I UJ-2 faller setningen om «helst en lett tur» bort.
  - Kuttes FR-9 og FR-10, viser verken turforslaget (FR-6) eller turforslag fra historikken (FR-17) bekledningstips, og kravet om dem faller bort. Tilstanden uten værvarsel (§6) og bekledningstipsene i UJ-1 og UJ-2 faller også bort.
  - Kuttes FR-20, faller punkt 4 i rangeringen i FR-5 bort.
  - Kuttes FR-17.1 eller NFR-9, påvirker det ingen P1-krav.
  - Kuttes et P2-krav, faller tilsvarende del av FR-21, SM-2 og NFR-3 bort, for eksempel turtypepreferansen hos testbrukeren og bekledningstipsene i NFR-3.
- Hvert kutt føres i §9 og i endringsloggen, med årsak.

### 7.2 Utenfor v1

- Turer utenfor Oslo-området
- Ruter laget av KI og turer utenfor turdatabasen
- Henting av turdata mens appen kjører
- Andre målgrupper enn nybegynnere
- Værvarsling som egen tjeneste
- Terrengstatus og føre
- Mobilapp
- Sosiale funksjoner
- Offline-navigering
- Booking og transport
- Flere språk enn norsk

**Senere fase:**
- Personlig justering av estimert tid ut fra brukt tid
- ~~Valg av startpunkt med klikk i kartet~~ (levert, se §9)
- Glemt passord, som krever en e-posttjeneste og ville blitt den femte eksterne avhengigheten
- Sletting av enkeltregistreringer i historikken (v1 har bare full kontosletting, FR-15)
- Redigering og angring av registreringer

## 8. Suksessmål

**Primært mål**
- **SM-1:** Manuell brukertest med 3–5 nybegynnere.
  - **Mål:** Minst 75 % klarer kjerneflyten (§3) uten hjelp og vurderer det første turforslaget som relevant. Med 3 testere må alle 3 klare det, med 4 må 3 klare det, og med 5 må 4 klare det.
  - Resultatet dokumenteres i repoet. Målet validerer FR-4 til FR-8, FR-14, FR-16 og FR-18.

**Sekundære mål**
- **SM-2:** Automatiserte tester dekker disse kravene, og alle testene består:
  - gradering (FR-2) og estimert tid (FR-3), med regneeksempelet som testtilfelle
  - skjemavalidering (FR-4)
  - utvalg og rangering (FR-5)
  - nytt forslag og ingen treff (FR-7 og FR-8)
  - KI-validering og reserveløsning med KI mocket (FR-13), også når grensen for KI-kall er nådd (NFR-8)
  - startnivå, nivåregler og turtypepreferanse (FR-18 til FR-20), med eksemplene i FR-19 som testtilfeller.
- **SM-3:** Hele kjerneflyten fungerer uten KI-nøkkel (FR-13, NFR-1).
- **SM-4:** Mobilvisning og universell utforming (UU) består en manuell test etter sjekklisten i `EXPERIENCE.md` › Accessibility Floor (NFR-3, NFR-4). Personaliseringen demonstreres med testbrukeren (FR-21).

**Motmål (skal ikke optimaliseres)**
- **SM-C1:** Hvor raskt brukere rykker opp i nivå. Tjenesten skal ikke presse nybegynnere oppover for å se «smart» ut. Kontrollen har to deler:
  - Ingen bruker får foreslått en tur over nivåtaket (testes i SM-2).
  - Ingen testere i SM-1 vurderer det første turforslaget som *vanskelig*.

  Motmålet veier opp mot SM-1.

## 9. Endringer fra product brief

| Endring | Årsak |
|---|---|
| Konto er valgfri, og gjester kan søke | Lavere terskel for spontan bruk (UJ-1). Gjør det også enklere for sensor å teste |
| Søket gjøres i et skjema med valgfritt fritekstønske, ikke bare som fritekst | Kjerneflyten fungerer uten KI-nøkkel, og KI-delen er avgrenset (se addendum) |
| Vurderingen er *lett / moderat / vanskelig*, fornøydhet 1–5 og brukt tid, i stedet for *for lett / passe / for hard* og *likte / likte ikke* | Mer informasjon per tur. Nivåreglene beholdes med nye ord: *for lett* → *lett*, *passe* → *moderat*, *for hard* → *vanskelig*. «Likte» tilsvarer fornøydhet 4–5 (FR-19, FR-20) |
| «Likte ikke» (fornøydhet 1–2) gjør at turen rangeres sist, men den utelukkes ikke | Brukeren kan ha endret mening, og turen finnes fortsatt i historikken |
| Nivåtaket er en hard grense, ikke bare en rangering | Tryggest for nybegynnere |
| Turdatabasen må ha minst 15 turer i P1, og tur 16–30 er P2. Briefen sier 20–30 | Å bygge turdatabasen kan ta like lang tid som resten av appen. 15 turer rommer kravene til sammensetning i FR-1 (tilbakemeldingen på PRD-en, 4.2) |
| En tur vurdert *vanskelig* senker nivåtaket til nivået under turen, ikke til turens nivå. Sperren oppheves av *lett* eller *moderat*, ikke bare *passe* | Med briefens regel ga en vanskelig tur på nivåtaket ingen endring, selv om det er det vanligste tilfellet. En bruker som vurderte alle turer under sperren som *lett*, ble dessuten sittende fast (FR-19) |
| Ett forslag om gangen, med mulighet for «Nytt forslag» | Raskere valg for brukeren |
| Lenke til ut.no | Brukeren kan se mer om ruten |
| Startpunkt velges fra en liste | Brukeren kan ikke havne utenfor Oslo-området, så feilmeldingen fra briefen om steder utenfor området trengs ikke. En fast hjelpetekst under lista sier at turene foreløpig bare dekker Oslo-området, slik at også den som skriver et annet sted i fritekstfeltet, får vite det. Teksten virker uten KI |
| Turtypen «skogstur» er erstattet med «marka» | Faste turtyper: marka, utsikt og topptur |
| Terskler og formel for estimert tid er fastsatt, med 15 % påslag for nybegynnere | Tersklene er verifisert mot Merkehåndboka. Sveitsisk regel passer nybegynnere. Formlene bommer med omtrent ±15 % |
| Turrutebasen er primærkilde, og OSM er bare et supplement | Åpen lisens, oppdatert jevnlig, og den vant sammenligningen i researchen. ODbL begrenser bruken av OSM |
| Kreditering av kart- og værdata er et krav (NFR-7) | Lisensene krever det |
| «Praktiske tips» er avgrenset til bekledningstips i v1 | Mindre omfang |
| Bare norsk i v1, ikke norsk og engelsk | Mindre omfang |
| Steget «lagre» er erstattet med «registrere gjennomført tur» | Lagring av planlagte turer gir lite verdi ved spontan bruk |
| Brukertestmålet er 75 % i stedet for «4 av 5» | Fungerer med 3–5 testere |
| Appen publiseres på Vercel (NFR-10), i tillegg til lokal kjøring | Faglærer krever 2026-11-15 at appen er publisert på Vercel for å bli vurdert. Briefen og PRD-en til v1.9 hadde bare lokal kjøring |
| Varigheten går til 12 t, ikke 8 t, og topptur erstattes med utsiktstur uansett grunn (FR-4, FR-8) | Funnet under Story 1.8 (PR #31): den svarte og den røde turen tar 580 og 575 min og kunne ellers aldri foreslås. Meldingen «Ingen topptur passer søket ditt» er sann for tid, startpunkt og nivåtak (`sprint-change-proposal-2026-11-26.md`) |
| Tur 16–30 stoppet på 24 turer, og nye turer må ha et ut.no-turforslag med samme start, mål og i hovedsak samme rute (lengde innen ±15 %) og `ut_no_url` fra starten | Turrutebasen dekker ikke flere ut.no-turer godt nok (`docs/kontroll-turdatabasen.md`). Produkteier valgte kvalitet foran antall 2026-11-30. 24 turer oppfyller FR-1 (15–30), så P1 er upåvirket. Story 6.2 |
| En ut.no-lenke finnes på 14 av 24 turer. De øvrige viser «Se rutedataene hos Kartverket» | ut.no følger ikke samme rute for alle de første turene, og en lenke til en annen rute ville villedet brukeren (FR-6) |
| Valg av startpunkt ved klikk i kartet er levert, ikke senere fase | Kartet over Oslomarka på Søk (bred skjerm) fantes allerede, og lenker fra punktene gjorde det billig. Lista er fortsatt den fullverdige veien på mobil og med tastatur (FR-4) |
| Kartet på Søk bruker OSM-data (kystlinje, vann og hovedveier, ODbL) i `data/sokkart.json`, bygget én gang med `skript/bygg_sokkart.py` | FR-1 sier at OSM bare er et supplement for turruter. Kartet er bakgrunn og ikke turdata, og appen henter ingenting mens den kjører. Kreditert som «© OpenStreetMap contributors» under kartet (NFR-7) |
| Fritekstønske (FR-11), mørk modus (NFR-9), fremgang mot neste nivå (FR-17.1), turillustrasjon og bekledningstips er levert. Ingen P2-krav er kuttet | Alle P2-krav unntatt tur 25–30 er levert (§7.1). Stories 3.5, 4.6, 4.7, 5.1–5.3 og 6.1–6.4 |
| KI i appen er `claude-haiku-5-5` med `thinking: disabled` og `MAKS_TOKENS = 400` | Valg av modell lå i arkitekturen. Første kjøring av KI-testplanen viste at tenking spiste `max_tokens` og ga tomme svar (`docs/ki-styring.md`, eksempel 1) |
| «Ingen tur» (FR-8) gir konkrete forslag som nevner sted og tid, for eksempel «Prøv fra Vettakollen stasjon» og «Prøv marka (1 t 20 min)» | Funn F1 i brukertesten 2026-11-28 (`docs/brukertest-resultat.md`): generelle forslag hjalp lite. Reglene for når et forslag tas med er uendret |
| Registrering av tur frem i tid er avvist, og FR-16 er uendret. Feilmelding og hint sier at bare gjennomførte turer kan registreres | Nivåreglene (FR-19) leser alle registreringer, så en planlagt tur ville påvirket nivået. Brukertest F2 (PR #113) |
| SM-1 målt med 3 testere 2026-11-28: 3 av 3 klarte kjerneflyten og vurderte første forslag som relevant. SM-C1 oppfylt | Oppfyller «minst 75 %» (§8). Alle testerne fikk KI-begrunnelse, så reservemalen er ikke testet av brukere |
| SM-4 er ikke fullført på ekte utstyr. Gjort: UU og mobil i Chrome (axe), kjerneflyten i Chrome, Edge og Firefox. Gjenstår: skjermleser, ekte mobil, Safari og Chrome på Android | Krever fysisk utstyr. Føres her som ferdig eller ikke gjort før 2026-12-15 (`deferred-work.md`) |
| Turillustrasjonen er en ren høydeprofil med høydetall, avstandsakse og markører, ikke en tegning av ruten | Kartet viser allerede ruten, så rutesilhuett, sol og åsrygg ble tatt bort (FR-6, PR #122) |
| Historikk viser 20 turer per side, med år i datoen | Tabellen ville ellers vokse uten grense, og «7. nov.» er tvetydig over flere år (FR-17, PR #127 og #128) |
| Fritekstønsket sendes ordrett til KI, og brukeren får beskjed om det i hjelpeteksten, i forklaringspanelet og på Konto | Briefen sa bare at KI får søket. Tekstene lovet mer enn de kunne holde, og gjester så ingenting (FR-11, FR-12, NFR-5, PR #134) |

**Sporing fra briefens suksesskriterier:**

| Brief | PRD |
|---|---|
| SC 1 | FR-6 |
| SC 2 | FR-13 |
| SC 3 | FR-3, FR-5 |
| SC 4 | FR-16 |
| SC 5 | FR-18 |
| SC 6 | FR-19 |
| SC 7 | FR-19 |
| SC 8 | FR-5, FR-20 |
| SC 9 | FR-21 |
| SC 10 | SM-1 |

## 10. Antakelser og åpne spørsmål

Antakelsene og standardverdiene i kravene, endringene i v1.1 og rettingene etter gjennomgangen av v1.1 ble godkjent av produkteier 2026-11-06 (`.memlog.md`). Tekster merket `[ASSUMPTION]` i `EXPERIENCE.md` › Mikrotekst bekreftes under implementeringen. Utenom tabellen under har PRD-en ingen åpne antakelser: krav uten merknad er besluttet. Beslutningene etter tilbakemeldingen på PRD-en (v1.4–v1.9) ble tatt av produkteier 2026-11-12. Disse punktene er fortsatt åpne:

| Åpent punkt | Eier | Blokkerer stories |
|---|---|---|
| Ordlyden i tekster merket som antakelser i `EXPERIENCE.md` › Mikrotekst, blant annet nivåtakmeldingene (FR-8) og personverntekst (NFR-5). Budskapet er avgjort | UX | nei |
| Tekst i begrunnelsen ved sperre (FR-19) og turtypepreferanse (FR-20), og om disse reglene regnes som å ha påvirket valget (FR-12) | UX | nei |

Åpne punkter som bare gjelder UX eller arkitektur, står i `EXPERIENCE.md` › Åpne punkter.

## Endringslogg

| Versjon | Dato | Endring |
|---|---|---|
| 0.1 | 2026-10-29 | Arbeidsmappe opprettet. Kildene er hentet ut |
| 0.2 | 2026-11-06 | Første fullstendige utkast, skrevet etter en coaching-økt basert på brukerreiser. Beslutningene står i `.memlog.md` |
| 0.3 | 2026-11-06 | Antakelsene om bekledningstips (FR-9), nivåregler (FR-19) og turtypepreferanse (FR-20) er bekreftet. Gjentatte registreringer teller |
| 0.4 | 2026-11-06 | Rettet etter gjennomgangen: hard nivågrense, rangering med best tidsutnyttelse, påslag for nybegynnere, prioritering P1/P2, ærlighet når KI feiler, kreditering og overgang fra gjest til konto |
| 0.5 | 2026-11-06 | Standardverdier for middels funn: sammensetning av turdatabasen, terskler for bekledningstips, grenser for KI-svar, kontoregler, målbare NFR-er, NFR-8 Sikkerhet, skjermer og tilstander, SM-4 og sporing fra briefen |
| 0.6 | 2026-11-06 | MET-vilkår og Kartverkets API-er er verifisert, og de åpne punktene i §10 er lukket |
| 1.0 | 2026-11-06 | Struktur- og språkgjennomgang. 41 språkfunn er vurdert: 40 er rettet, og «Scope» er beholdt som BMAD-begrep. PRD-en er markert som ferdig |
| 1.1 | 2026-11-06 | Oppdatert etter UX-arbeidet (`ux-designs/ux-G81-eriksen-2026-11-06/`) og rettet etter gjennomgangen av v1.1 (`review-rubric-v1.1.md`, `reconcile-ux.md`). Berørt: UJ-1 til UJ-3 (UJ-3 er ny), §3, FR-1, FR-4 til FR-9, FR-12 til FR-17, FR-19, NFR-3 til NFR-5, §6, §7, SM-4, SM-C1, §10 og addendum. Struktur- og språkgjennomgang 2026-11-07 (`review-structure-v1.1.md`, `review-prose-v1.1.md`) med nye ID-er FR-17.1 og NFR-9 (begge P2). Beslutningene står i `.memlog.md` |
| 1.2 | 2026-11-07 | Ny gjestetekst i FR-8: «låse opp lengre turer» er erstattet, fordi et høyere turnivå også kan skyldes høydemeter (FR-2), og teksten ikke skal presse nybegynnere (SM-C1). Punktet er fjernet fra §10 |
| 1.3 | 2026-11-08 | Fra arkitekturarbeidet: FR-4 Startpunkt har fått en fast hjelpetekst om at turene foreløpig bare dekker Oslo-området. Den dekker brukere som skriver et sted uten turer i fritekstfeltet, også når KI ikke er i bruk. Alternativet der KI oppdager stedet og gir en egen melding, er forkastet fordi det øker KI-omfanget og ikke virker uten nøkkel. §3 Økt: hver fane har sin egen økt (arkitekturen gir hvert søk en ID som bare virker i samme nettleser) |
| 1.4 | 2026-11-12 | Etter tilbakemeldingen på PRD-en (`tilbakemelding-prd.md` 4.1): FR-19 har fått grunnnivå, oppheving og rekkefølge som egne regler, og 12 eksempler som er testtilfeller i SM-2. Vanskelig gir sperre på nivået under turen, *lett* opphever også sperren, og vanskelig nullstiller telleren for heving. Nytt begrep i §3 (grunnnivå) og ny rad i §9. Valgt av produkteier 2026-11-12 |
| 1.5 | 2026-11-12 | Etter tilbakemeldingen på PRD-en (4.3): NFR-8 har fått en grense for KI-kall (20 per nettleser per time, 200 per døgn) som også begrenser kostnaden, og NFR-5 sier hva loggen over forkastede KI-svar inneholder og at den slettes etter 30 dager. Berørt: §0, FR-13, NFR-5, NFR-8 og SM-2. Valgt av produkteier 2026-11-12 |
| 1.6 | 2026-11-12 | Etter tilbakemeldingen på PRD-en (4.2): turdatabasen er 15–30 turer, der 15 turer som oppfyller sammensetningen er P1, og tur 16–30 er P2. Turillustrasjonen i FR-6 er flyttet til P2 som nr. 3 i kutt-rekkefølgen, med følger av kutt. Berørt: §3, FR-1, FR-6, §7.1 og §9. Valgt av produkteier 2026-11-12 |
| 1.7 | 2026-11-12 | Etter tilbakemeldingen på PRD-en (4.4): P2-deler som P1-krav og brukerreiser bygger på, er merket «P2» i UJ-1, UJ-2, FR-4, FR-5, FR-6, FR-17 og §6. «Følger av kutt» i §7.1 har én linje per P2-krav (FR-11, FR-9 og FR-10, FR-20, FR-17.1 og NFR-9) |
| 1.8 | 2026-11-12 | Etter tilbakemeldingen på PRD-en (4.5): meldinger er beskrevet med budskap, og den ferdige teksten står bare i `EXPERIENCE.md` › Mikrotekst. Ny regel i §0 om hva som fortsatt står ordrett. Berørt: §0, UJ-1, FR-6, FR-7, FR-8, FR-13, FR-14 og FR-17 |
| 1.9 | 2026-11-12 | Etter de mekaniske funnene i tilbakemeldingen på PRD-en (§5): UJ-2 viser til FR-16, FR-17 og FR-17.1 (P2) med ID og sier at testbrukeren (FR-21) viser den samme hevingen. §10 sier at krav uten merknad er besluttet, og at bare punktene i tabellen er åpne |
| 1.10 | 2026-11-15 | Faglærer krever at appen publiseres på Vercel for å bli vurdert. Nytt NFR-10 Publisering (P1): publisering fra `main`, adressen i README, testbruker som lages på nytt ved hver publisering, KI innenfor NFR-8 og forhåndsvisning med egen database per PR. NFR-1 står uendret. NFR-5: data i EU, og KI-loggen på Vercel slettes etter 1 time. NFR-8: ny grense for innloggingsforsøk. Berørt: §6, §7.1 og §9. Valgt av produkteier 2026-11-15. Arkitekturen er oppdatert samme dag (AD-4, AD-10, AD-12 og ny AD-15) |
| 1.11 | 2026-11-15 | Funnet da stories for Epic 3 ble skrevet (`epics.md`, story 3.3): Med FR-12 fikk alle turer over grønt setningen om de tre lette turene for alltid, også lenge etter hevingen. FR-12 har nå to setninger: én om hevingen i første søk etter hevingen, og én om nådd nivå i senere søk. Ordlyden står i `EXPERIENCE.md` › Mikrotekst. Valgt av produkteier 2026-11-15 |
| 1.12 | 2026-11-15 | Funnet i sluttvalideringen av `epics.md`: FR-13 sier nå når et fritekstønske regnes som ignorert. Det gjelder bare når tolkingen forkastes eller ikke kan gjøres, ikke når bare begrunnelsen for en tur forkastes. Presisering uten ny regel, godkjent av produkteier 2026-11-15 |
| 1.13 | 2026-11-22 | Correct course etter readiness gate (`sprint-change-proposal-2026-11-22.md`): FR-4 viser feltene i skjemarekkefølgen fra `DESIGN.md`, og NFR-7 sier at «Data fra MET Norge» vises der værdata vises. Presiseringer uten ny regel, godkjent av produkteier 2026-11-22 |
| 1.14 | 2026-11-26 | Correct course etter Story 1.8 (`sprint-change-proposal-2026-11-26.md`): FR-4 har varighet 1–12 t i halvtimessteg (var 1–8 t), FR-8 og UJ-1 sier «ingen topptur passer søket» (uansett grunn: tid, startpunkt eller nivåtak), og §9 har en ny rad |
| 1.15 | 2026-11-28 | Kuttføring før innleveringen (story 6.8, AR-22): ingen P2-krav er kuttet. Levert: FR-20 (story 3.5). Planlagt: FR-17.1 (6.4), NFR-9 (6.3), turillustrasjonen i FR-6 (6.1), FR-11 (4.6 og 4.7), FR-9 og FR-10 (5.1–5.3) og tur 16–30 (6.2). Kuttrekkefølgen i §7.1 er uendret. §9 har ingen nye rader. Valgt av produkteier 2026-11-28 |
| 1.16 | 2026-12-01 | Avstemming før innleveringen (sluttspurt punkt 8). §9 har fått rader for avvik som oppsto under implementeringen: tur 16–30 stoppet på 24 og ut.no-krav for nye turer (story 6.2), klikk i kartet for startpunkt og OSM-kart på Søk, levert fritekstønske, mørk modus og fremgangslinje (ingen P2-krav kuttet), KI-modell og `thinking: disabled`, konkrete forslag ved «ingen tur» (brukertest F1), registrering frem i tid avvist (F2), SM-1 målt og SM-4 ikke fullført på ekte utstyr. §7.1, §7.2, FR-1, FR-4 og FR-8 er presisert. Presiseringer uten ny regel; produkteier godkjenner i PR |
| 1.17 | 2026-12-03 | Avstemming mot sensorveiledningen (sluttspurt A4). FR-6: turillustrasjonen er en ren høydeprofil. FR-12: forklaringspanelet har et fjerde punkt om hva som sendes til KI (KI-åpenhet, PR #134), og rekkefølgen følger `EXPERIENCE.md`. NFR-5: KI får også fritekstønsket. FR-17: paginering og år i datoen. NFR-8: forsøksgrensen gjelder også admin. FR-21: testbrukerens e-post er reservert. NFR-2 og NFR-3 og §2.1 presisert. §9 har tre nye rader. Reconcile-avstemmingene er lukket (`reconcile-status-2026-12-03.md`). Små presiseringer av det som ble levert; produkteier godkjenner i PR |
