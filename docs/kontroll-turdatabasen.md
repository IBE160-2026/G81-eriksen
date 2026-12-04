# Kontroll av turdatabasen

Kontrolliste for rutelinjene i `data/turer.geojson` og sammenligningen med publiserte høydeprofiler (FR-1, story 1.7). Story 6.2 legger til en rad her for hver ny tur.

## Slik er kontrollen gjort

- **Kart:** hver rutelinje er tegnet på Kartverkets topografiske kart (samme fliser som Norgeskart, `cache.kartverket.no`) i Chrome, med startpunktet, rutens første punkt og laveste og høyeste punkt i høydeprofilen markert. Laveste og høyeste punkt er sammenlignet med høydetall, vannflater og koter på kartet.
- **ut.no:** der det finnes et turforslag med samme start og mål, er linja sammenlignet med turforslaget på ut.no (sidenummeret er tallet i adressen, `ut.no/turforslag/<nummer>`).
- **Sammenheng:** et skript har sjekket at hvert steg i linja er et steg i et segment fra Turrutebasen for turens rutenumre, en kobling fra lista eller et sprang under 1 m mellom to segmentender. Ingen linje har hull.
- **Avstand til startpunktet:** luftlinje fra startpunktets koordinat til rutens første punkt. Over 500 m flagges.
- **Form:** om rundturen slutter der den startet (`i ring`), og hvor stor del av lengden som gås to ganger (`andel_gatt_to_ganger`). Tur-retur går per definisjon samme vei tilbake; tallet gjelder én vei.

Kontrollert 2026-11-25 av Claude. Hannah bekrefter i PR-en.

## Rutelinjene

Høydene er fra `hoydeprofil` (25 m punktavstand). «To ganger» er andelen av lengden som gås to ganger.

| Tur | Dato | Sammenheng | Start → første punkt | Form | Lavest / høyest | Mot kartet | Kontrollert av | Avvik |
|---|---|---|---|---|---|---|---|---|
| `frognervassdraget` | 2026-11-25 | ok | 458 m | tur-retur, 0 % to ganger | 142,6 / 185,1 | Høyest ved nordenden av Sognsvann (vannet 183–181 på kartet), lavest ved Gaustad ned mot Rikshospitalet. | Claude | ingen |
| `sognsvann-brekke` | 2026-11-25 | ok | 437 m | tur-retur, 0 % | 190,3 / 207,9 | Lavest ved Sognsvann (183–181), høyest ved Langmyr. | Claude | ingen |
| `frognerseteren-skjennungstua` | 2026-11-25 | ok | 21 m | tur-retur, 0 % | 377,1 / 489,6 | Lavest i dalen ved Frønsvollen under Rishøgda (411), høyest ved Øvresetertjern like ved Frognerseteren. Ruten tar en bue rundt Nikulpmyrene etter starten, slik de merkede rutene går. | Claude | ingen |
| `frognerseteren-kobberhaughytta` | 2026-11-25 | ok | 21 m | tur-retur, 0 % | 347,1 / 489,6 | Lavest ved utløpet av Blankvann (vannet 354), høyest ved Øvresetertjern. Slutter ved Kobberhaughytta. | Claude | ingen |
| `nordmarksrunden` | 2026-11-25 | ok, med tre koblinger på 2,4, 3,1 og 8,9 m ved Ullevålseter | 21 m | rundtur i ring, 12 % to ganger (stikkveien inn til Kobberhaughytta og stykket nærmest Frognerseteren) | 288,7 / 507,6 | Lavest ved Østre Aurtjern (høydetall 292 og 278 like ved), høyest i lia under Kobberhaugene (518 og 526). | Claude | ingen |
| `vettakollen-topp` | 2026-11-25 | ok | 227 m | tur-retur, 0 % | 244,6 / 419,5 | Lavest ved første punkt i Bånntjernveien (kote 250, høydetall 236,4 like ved), høyest på toppen ved navnet Vettakollen (ut.no 114607 har 416 i samme område). | Claude | ingen |
| `vettakollen-fuglemyrhytta` | 2026-11-25 | ok | 227 m | tur-retur, 0 % | 244,6 / 419,5 | Samme stigning som over, over Vettakollen og videre til Fuglemyrhytta. ut.no 1112154257 har 196–417 fra stasjonen. | Claude | ingen |
| `vettakollen-rundtur` | 2026-11-25 | ok | 227 m | rundtur i ring, 17 % to ganger (stykket fra Bånntjernveien) | 244,6 / 418,7 | Opp vestsiden mot Skådalen, ned over Fuglemyrhytta og Vettakollen. Høyest ved Vettakollen. | Claude | ingen etter rettingen (se under) |
| `rundtur-ulsrudvann` | 2026-11-25 | ok | 132 m | rundtur i ring, 0 % | 185,9 / 198,9 | Lavest ved Ulsrudvannet (185,8 på kartet), høyest ved Bjerke (196–197 like ved). | Claude | ingen |
| `noklevann-rundt` | 2026-11-25 | ok | 132 m | rundtur i ring, 0 % | 152,9 / 212,4 | Lavest ved Rustadsaga nedenfor dammen (Nøklevannet 164–159), høyest ved Østmarksetra. 98 % av linja ligger innenfor 30 m av ut.no 1110939. | Claude | ingen etter rettingen (se under) |
| `ostmarksetra-mariholtet` | 2026-11-25 | ok | 132 m | tur-retur, 0 % | 164,9 / 287,2 | Lavest ved nordenden av Nøklevann (164–159), høyest i lia nord for Sarabråtåsen. Slutter ved Mariholtet. | Claude | ingen |
| `kolsastoppen` | 2026-11-25 | ok | 147 m | tur-retur, 0 % | 91,8 / 379,0 | Lavest ved første punkt ved Toppås, høyest på Nordre Kolsås (høydetall 380 på kartet, 379 moh på ut.no). | Claude | ingen |
| `dalivann-rundt` | 2026-11-25 | ok | 147 m | rundtur i ring, 38 % to ganger (stilken fra Gjettum) | 100,0 / 121,6 | Lavest ved Dælivannet (99 på kartet), høyest ved første punkt ved Toppås like ved Gjettum, i bebyggelsen mellom kotene 120 og 140. | Claude | ingen |
| `grorud-badedammen` | 2026-11-25 | ok | 434 m | tur-retur, 0 % | 169,8 / 243,6 | Lavest ved første punkt sør for Trondheimsveien, høyest ved Badedammen. | Claude | ingen |
| `grorud-grefsenkollen` | 2026-11-25 | ok | 434 m | tur-retur, 0 % | 169,8 / 360,6 | Høyest ved serveringsstedet på Grefsenkollen. Toppen (høydetall 380) ligger ca. 20 m høyere og nås ikke av noen rute i Turrutebasen, så turen er merket `utsikt`, ikke `topptur`. Ruten går nordover gjennom Lillomarka. | Claude | ingen etter rettingen (se under) |
| `lutvann-rundt` | 2026-11-30 | ok | 49 m | rundtur i ring, 0 % to ganger | 203,0 / 308,6 | Lavest ved Lutvann, høyest på åsen sør for vannet. 216/216 hm. | Claude | ingen |
| `lutvann-fottur` | 2026-11-30 | ok | 455 m | tur-retur, 0 % | 203,0 / 224,7 | Lavest ved Lutvann, stigning 25 m opp og 17 m ned én vei. | Claude | ingen |
| `sognsvann-midtpunkt` | 2026-11-30 | ok | 259 m | tur-retur, 0 % | 186,3 / 224,5 | Fra Sognsvann nordover mot Oslos geografiske midtpunkt. 42 m opp og 11 m ned én vei. | Claude | ingen |
| `lauvtjern` | 2026-12-01 | ok | 455 m | tur-retur, 0 % | 203,0 / 339,4 | Fra Lutvann til Lauvtjern. 150 m opp og 24 m ned én vei. | Claude | ingen |
| `furuholmen-gupu` | 2026-12-01 | ok | 454 m | rundtur i ring, 3 % to ganger | 182,6 / 297,3 | Runde over Furuholmen og Gupu vest for Vestmarksetra. | Claude | ingen |
| `vestmarksetra-skaugumsasen` | 2026-12-01 | ok | 422 m | tur-retur, 0 % | 181,2 / 347,8 | Fra Vestmarksetra sørover til Skaugumsåsen. | Claude | ingen |
| `kattas-haugsvollen` | 2026-12-01 | ok | 433 m | rundtur i ring, 5 % to ganger | 168,1 / 426,4 | Runde via Kattås og Haugsvollen. | Claude | ingen |
| `ellingsrud-mariholtet` | 2026-12-01 | ok | 188 m | tur-retur, 0 % | 162,5 / 212,3 | Fra Ellingsrud sørover til Mariholtet. | Claude | ingen |
| `ellingsrud-prekestol` | 2026-12-01 | ok | 189 m | tur-retur, 0 % | 162,5 / 363,0 | Fra Ellingsrud til Djevelens prekestol. | Claude | ingen |

Startpunktene ligger alle under 500 m fra rutens første punkt. `gjettum` er koordinaten til Gjettum (gard) fra Kartverkets stedsnavn-API, ca. 150 m fra rutens første punkt. Stedsnavn-API-et gir tre treff for Gjettum; punktet for «Gjettum stasjon» ligger ca. 640 m fra ruten og ca. 550 m fra der Kolsåsbanen stopper i dag, så det ble ikke brukt.

### Rettet under kontrollen

- `vettakollen-rundtur`: med Vettakollen og Fuglemyrhytta som eneste via-punkter gikk hele runden to ganger (100 %), og den nye sjekken stoppet byggingen. Turen går nå opp vestsiden (rutenummer `F_20171026_02`) og har 17 %.
- `noklevann-rundt`: det østlige via-punktet i kandidatlista lå oppe på åsen (279 moh). Det er flyttet ned til stien langs vannet, så runden følger ut.no-turen.
- `grorud-grefsenkollen`: navnet nevnte Linderudkollen, men ruten går ca. 500 m unna. Navnet er nå «Grorud–Grefsenkollen gjennom Lillomarka», og `topptur` er tatt bort (se tabellen).
- ut.no-lenker som bare delvis gjaldt turen (andre start- eller målpunkter, eller en side som ikke finnes lenger) er tatt bort. `ut_no_url` står bare der ut.no har samme start og mål.

## Sammenligning med publiserte høydeprofiler

Spec 1.7: punktavstanden (25 m) og støyterskelen (5 m) endres bare hvis høydemeterne våre avviker mer enn 15 % fra den publiserte verdien på minst to av tre turer. ut.no oppgir «høydemeter totalt» for hele turen, så for tur-retur er vår verdi `hoydemeter_m + nedstigning_m` og lengden `2 × lengde_m`.

| Tur | ut.no (side) | Lengde vår / ut.no | Høydemeter vår / ut.no | Avvik | Lavest / høyest vår | Lavest / høyest ut.no | Merknad |
|---|---|---|---|---|---|---|---|
| `vettakollen-topp` | [114607](https://ut.no/turforslag/114607) | 4,30 / 3,68 km | 209 / 220 | −5 % | 244,6 / 419,5 | 196 / 416 | ut.no starter ved stasjonen og snur ved utsiktspunktet sør for toppen; vår rute starter i Bånntjernveien og går over toppen. |
| `noklevann-rundt` | [1110939](https://ut.no/turforslag/1110939) | 8,23 / 11,25 km | 156 / 223 | −30 % | 152,9 / 212,4 | 153 / 214 | ut.no starter ved Ulsrud stasjon og har stigningen derfra til Østmarksetra med. Selve runden er den samme (98 % overlapp). |
| `frognerseteren-kobberhaughytta` | [1112157534](https://ut.no/turforslag/1112157534) | 16,37 / 17,55 km | 381 / 431 | −12 % | 347,1 / 489,6 | 347 / 524 | ut.no går videre fra hytta opp på Kobberhaugene (524). |

Én av tre avviker mer enn 15 %, og det skyldes at ut.no-turen er en annen strekning. Kolsåstoppen (reserven) ble ikke brukt: begge ut.no-turene dit (1110204 og 116870) starter et annet sted enn Gjettum.

### Kontroll på ut.no sin egen linje

For å skille punktavstand og terskel fra forskjeller i ruten er beregningen vår (`domene.rute.omsampl` og `hoydemeter_og_nedstigning`, høyder fra Kartverket) kjørt på linja som ut.no publiserer for turen. Tallene er for én vei; for tur-retur er ut.no sin totalverdi opp + ned.

| ut.no | ut.no oppgir | 10 m / 5 m | **25 m / 5 m** | 50 m / 5 m | 25 m / 2 m | 25 m / 10 m |
|---|---|---|---|---|---|---|
| 114607 Vettakollen (t/r) | 220 | +221/−0 | **+221/−0 = 221** | +221/−0 | +225/−4 | +221/−0 |
| 1110939 Nøklevann (rundtur) | 223 | +237 | **+220** | +228 | +282 | +169 |
| 1112154257 Fuglemyrhytta (én vei) | +227/−23 | +233/−28 | **+226/−21** | +229/−24 | +231/−26 | +233/−28 |
| 1112157534 Kobberhaugene (t/r) | 431 | +312/−255 | **+306/−249 = 555** | +312/−255 | +382/−325 | +255/−197 |

Med 25 m og 5 m treffer vi ut.no innen 2 % på Vettakollen, Nøklevann og Fuglemyrhytta. Kobberhaugene avviker (+29 %), men ut.no sin egen linje har bare 64 punkter, og summen av høydene i den gir 537, ikke 431. Tallet på ut.no kan altså ikke gjenskapes fra linja de publiserer. Terskel 2 m blåser opp Nøklevann med 26 %, og 10 m tar bort 24 %, så 5 m ligger riktig.

**Resultat:** 25 m og 5 m beholdes. Ingen konstanter i `domene/rute.py` er endret, og fixturene er ikke laget på nytt.

## ut.no-lenker vurdert 2026-11-30

Kontrollert 2026-11-30 av Claude i Chrome (bare lesing). Kriterier som over: lengde innen ±15 %, samme start og runde. Hannah bekrefter i PR-en.

| Tur | ut.no (side) | Vurdering | Lengde vår / ut.no | Merknad |
|---|---|---|---|---|
| `rundtur-ulsrudvann` | [114629161](https://ut.no/turforslag/114629161) | SAMME | 1,65 / 1,7 km (−3 %) | Samme start og runde (research 2026-11-30). |
| `dalivann-rundt` | [1111493523](https://ut.no/turforslag/1111493523) | TROLIG SAMME | 4,93 / 5,0 km (−1 %) | «Fottur rundt Dælivann», rundtur, «T-bane til Gjettum» og parkering ved start/slutt. Kartet viser en runde rundt Dælivann med stilk sørover mot Gjettum, som vår linje. Høydeprofilen går fra ca. 90 til 125 moh, i samme område som våre 100–122 moh. ut.no oppgir 164 høydemeter mot våre 54. Vurdert TROLIG SAMME, men **ikke lagt inn** (`ut_no_url` er tom). **Beslutning 2026-12-04 (Hannah):** turen står uten ut.no-lenke og viser kildelenken til Kartverket. **Høydemeterne (kontrollert 2026-12-04):** ut.no-siden oppgir bare «164 høydemeter totalt» (ingen stigning, nedstigning, høyeste og laveste punkt eller beregningsmetode; turen er publisert av en privatperson). Vår høydeprofil (199 punkter, 25 m) har et spenn på bare 21,6 m (100–121,6 moh), og stigningen er 86 m uten noe filter, 60 m med 2 m terskel og 54 m med vår terskel på 5 m. 164 m er nesten det dobbelte av vår ufiltrerte sum, og er ikke mulig å nå på en rundtur på 5 km med så lite høydespenn uten mange små svingninger. Forklaringen er sannsynligvis at ut.no summerer ufiltrert støy (samme mønster som Kobberhaugene, der summen i ut.no sin egen linje er 537; se `data/README.md`), men det er ikke bevist. **Overlappen er ikke målt.** Kravet fra 2026-11-30 (minst 90 % av linja innen 30 m av ut.no-linja og omvendt, lengde innen ±15 %) er bare oppfylt for lengden (−1 %). Rutelinja ligger i vektorfliser (`routes-merged-v5.pmtiles`) og kunne ikke hentes ut automatisk, og GPX-knappen på ut.no lot seg ikke bruke automatisk. Vurderingen «TROLIG SAMME» bygger på at kartet viser samme runde med stilk mot Gjettum. Kan tas opp igjen hvis noen laster ned GPX-en fra ut.no (1111493523) og måler overlappen. |

Grorud–Badedammen (ut.no 115654) er +28 % lengre (går også til Steinbruvann) og er ikke lagt inn. Turene uten ut.no-lenke får kildelenken «Se rutedataene hos Kartverket» til Turrutebasen på Geonorge (adressen er kontrollert 2026-11-30: siden viser datasettet).

## Nye turer i story 6.2 (del 1)

Hver ny tur MÅ stemme med et ut.no-turforslag og ha `ut_no_url`. Målt 2026-11-30: andel av linja vår innen 30 m av ut.no-linja / omvendt, og lengde mot ut.no.

| Tur | ut.no (side) | Overlapp vår / ut.no | Lengde vår / ut.no | Høydemeter vår | Merknad |
|---|---|---|---|---|---|
| `lutvann-rundt` | [115659](https://ut.no/turforslag/115659) | 100 / 94,5 % | 4,97 / 5,31 km (−6 %) | 216/216 | Fottur rundt Lutvann. |
| `lutvann-fottur` | [115716](https://ut.no/turforslag/115716) | 100 / 100 % | 1,08 / 1,06 km (én vei) | 25/17 | Fottur til Lutvann. |
| `sognsvann-midtpunkt` | [1112172880](https://ut.no/turforslag/1112172880) | 93 / 100 % | 1,55 / 1,44 km (+7 %) | 42/11 | Oslos geografiske midtpunkt fra Sognsvann. |

Ikke tatt med: Haukåsen (117052387, Turrutebasen har 36 m hull midt mellom segmenter), Sognsvann rundt (115076), Vettakollen-turene (1112212346, 118737) og Sæteren Gård (1112157278). Lutvann-startpunktet `{ lat = 59.9207, lon = 10.8750 }` ligger innenfor kartutsnittet på Søk (`BBOX` i `skript/bygg_sokkart.py`), så `sokkart.json` er ikke regenerert. Hannah bekrefter koordinaten og rutene mot Kartverkets kart og ut.no i PR-en.

## Nye turer i story 6.2 (del 2)

Målt 2026-11-30 (ut.no-linja lest fra kartet, andel av linja innen 30 m av den andre). Lengdene er én vei mot ut.no-linja, som er enveis for tur-retur.

| Tur | ut.no (side) | Overlapp vår / ut.no | Lengde vår / ut.no | Høydemeter vår |
|---|---|---|---|---|
| `furuholmen-gupu` | [1112322](https://ut.no/turforslag/1112322) | 100 / 99,8 % | 7,14 / 7,19 km | 180/180 |
| `vestmarksetra-skaugumsasen` | [1112202090](https://ut.no/turforslag/1112202090) | 99,5 / 99,4 % | 3,36 / 3,30 km | 165/43 |
| `kattas-haugsvollen` | [115217](https://ut.no/turforslag/115217) | 99,2 / 100 % | 8,20 / 7,72 km | 288/288 |
| `lauvtjern` | [115856](https://ut.no/turforslag/115856) | 100 / 100 % | 2,53 / 2,51 km | 150/24 |
| `ellingsrud-mariholtet` | [116809](https://ut.no/turforslag/116809) | 100 / 100 % | 4,76 / 4,73 km | 90/56 |
| `ellingsrud-prekestol` | [1112261690](https://ut.no/turforslag/1112261690) | 100 / 100 % | 7,39 / 7,32 km | 233/254 |

Ikke tatt med: Sæteren Gård (1112157278 og 115932, nesten samme rute), Skar (bare én bygbar tur: Tømtehyttene har 120 m hull), Alna (115571, start 1,07 km fra Grorud stasjon) og Haukåsen (117052387, 36 m hull). Startpunktene `vestmarksetra` og `ellingsrud` er valgt fra rutenoder og ikke sjekket mot Kartverkets kart; Hannah bekrefter dem og rutene mot kart og ut.no i PR-en. Vestmarksetra lå først bare ca. 220 m innenfor vestkanten av kartutsnittet på Søk, så utsnittet (`BBOX` i `skript/bygg_sokkart.py`) er utvidet vestover (fra 10.43 til 10.41 °Ø) og nordover (til 60.115 °N, for å holde sideforholdet) og `sokkart.json` er bygd på nytt; de to rundturene går delvis utenfor utsnittet, men bare startpunktene tegnes.

## Kilder

- Turruter: Turrutebasen, © Kartverket, CC BY 4.0 (WFS `wfs.geonorge.no/skwms1/wfs.turogfriluftsruter`), hentet 2026-11-25.
- Høyder: Kartverkets høydedata (`ws.geonorge.no/hoydedata/v1/punkt`, DTM 1 m), © Kartverket, CC BY 4.0.
- Kart: Kartverkets topografiske kart (`cache.kartverket.no`), © Kartverket.
- Stedsnavn: Kartverkets stedsnavn-API (`api.kartverket.no/stedsnavn/v1`).
- ut.no: turforslagene 114607, 1110939, 1112157534, 1112154257, 1110204 og 116870 (lengde, høydemeter og linja med høyder), lest 2026-11-25.
