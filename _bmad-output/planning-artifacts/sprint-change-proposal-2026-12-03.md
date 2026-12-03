# Sprint Change Proposal: epics.md samsvarer med det som ble levert

- **Dato:** 2026-12-03
- **Utløst av:** Gjennomgang mot sensorveiledningen i sluttspurten (A4 i `notater/sluttspurt-plan.md`). Veiledningen krever at planleggingsdokumentene er brukt og oppdatert, at de henger sammen med koden, og at avvik er forklart. Åpent punkt i `.logs/hannah-eriksen/issues.md` siden 2026-11-23: «epics.md (Story 1.5) sier fortsatt …».
- **Modus:** inkrementell. Alle 12 forslagene er godkjent av Hannah, ett om gangen.
- **Omfang:** liten. Bare tekst i `epics.md` og statusfeltet i fire spec-filer endres. Ingen kode.
- **Metode:** en skrivebeskyttet kartlegging av `epics.md` mot spec-filene, `deferred-work.md`, `sprint-status.yaml`, koden, README og PRD §9. De viktigste funnene ble kontrollert i kilden før forslagene ble lagt frem, og to av kartleggingens påstander ble rettet underveis (se «Rettet underveis»).

## 1. Problemet

`epics.md` ble skrevet 2026-11-15, før noe var bygget. Underveis ble flere avvik forklart i PRD §9 og i to tidligere change proposals (2026-11-22 og 2026-11-26), men `epics.md` ble ikke alltid oppdatert. Resultatet var at storyene på flere punkter beskrev en annen app enn den som er levert. Det er et varseltegn i sensorveiledningen (s. 6–7).

**Hovedfunn (kontrollert i kilden):**

- Story 1.5 beskrev kobling av segmenter «i rekkefølgen i kilde-ID-en» og «HTTP-klienten fra `requirements.txt`». Bygget er nettverk, rutepunkter og korteste sti, med `urllib.request` (`skript/bygg_turdatabase.py`, `data/README.md`).
- Kuttføringsmerknaden sa at bare 3.5 var levert, mens ti P2-stories står som `done` i `sprint-status.yaml`.
- Story 6.2 sa tur 16–30 uten ut.no-krav. Faktisk: 24 turer, hver med ut.no-treff (PR #110 og #111).
- Story 6.1 og UX-DR10 beskrev en pyntillustrasjon på Søk, og 6.1 beskrev en tegning av ruten med åser og sol. `PYNT_TUR_ID` finnes ikke lenger. Søk har et kart over Oslomarka (PR #109), og illustrasjonen er bare en høydeprofil (PR #122).
- AR-23 sa «startpunkt valgt i kart» er utenfor v1, men det er levert (PR #112).
- Story 1.12 beskrev den generelle «Velg startpunkt»-lenken. Den er erstattet av konkrete forslag (PR #114).
- Story 2.2 og 2.3 manglet admin-grense, paginering, år i datoen og databaseregler (PR #126–#128, #130).
- Story 6.6 og 6.8 stod uten status, selv om de er delvis levert.
- Fire spec-filer og åtte tillegg hadde ingen story og ingen forklaring i `epics.md`.

**Bevis:** se tabellen i «Tillegg utenfor planen» i `epics.md`, `sprint-status.yaml`, `deferred-work.md` og PRD §9.

## 2. Konsekvenser

- **Epics:** ingen epic kommer til eller forsvinner. Epic 1–5 er `done`, og Epic 6 er `in-progress` (6.6 og 6.8 gjenstår, begge krever ekte utstyr).
- **Stories som endres (tekst):** 1.5, 1.12, 2.2, 2.3, 4.5, 6.1, 6.2, 6.6 og 6.8, pluss FR-6, UX-DR10, UX-DR18, AR-1, AR-18 og AR-23.
- **PRD:** ingen endring. PRD §9 hadde allerede forklaringene, og endringsloggen 1.16 (2026-12-01) dekker dem.
- **Arkitektur:** én liten rettelse i spinen (`ARCHITECTURE-SPINE.md` linje 232): `httpx2` 2.16.2 i stedet for 2.16.0, og at pakken også brukes direkte av MET-kallet. Verifisert mot `requirements.txt` og `pyproject.toml`. Linje 88 i spinen (byggeskriptet bruker `urllib.request`) var allerede riktig.
- **Teknisk:** ingen. Koden er allerede riktig. Fire spec-filer fikk `status: done` fordi PR-ene er merget (#110, #111, #112, #114).

## 3. Anbefalt vei

**Direkte justering:** teksten rettes i `epics.md`, og feil status i spec-filene rettes.
- Innsats: lav. Risiko: lav. Ingen forsinkelse.
- Rulle tilbake eller gjennomgå MVP-en er ikke aktuelt: ingenting i produktet er endret.
- Bevisst ikke ført inn i epics: intern robusthet uten synlig atferd (atomisk nivåheving, reservert testbruker-e-post). Den står i spec og `deferred-work.md`.

## 4. Endringene

Alle er godkjente av Hannah. Linjenumrene gjelder `epics.md` etter endringen.

| # | Hva | Hvor | Grunnlag |
|---|---|---|---|
| 1 | Story 1.5: nettverk, rutepunkter og korteste sti i stedet for kobling i kilde-ID-rekkefølge. `urllib.request` i stedet for HTTP-klienten fra `requirements.txt`. Merknad «Endret under implementeringen» | Story 1.5 | `spec-1-5-…`, `skript/bygg_turdatabase.py`, `data/README.md` |
| 2 | Kuttføringsmerknaden: alle ti P2-stories levert, 6.2 avgrenset | Epic-liste | `sprint-status.yaml` |
| 3 | Story 6.2: ut.no-krav for nye turer, og utfall «stoppet på 24 av 30» | Story 6.2 | `spec-6-2-…del-1/del-2`, PR #110, #111 |
| 4 | Story 6.1 og UX-DR10: kart over Oslomarka i stedet for pyntvariant, og kreditering | Story 6.1, UX-DR10 | `spec-sok-pynt-myk-bakgrunnsdekor.md`, PR #109 |
| 5 | AR-23 og AR-18: startpunkt valgt i kart er levert, og `forbedring.js` har kartklikk. Spec-status til `done` for kartklikk og F1 | AR-23, AR-18, spec-filer | PR #112, #114 |
| 6 | Story 1.12: konkrete forslag («Prøv fra …», «Prøv marka (1 t 20 min)»). FR-6: ut.no-lenke på 14 av 24 turer | Story 1.12, FR-6 | PR #114, `domene/utvalg.py` |
| 7 | Story 2.2: admin-grense. Story 2.3: paginering, år i datoen og `CheckConstraint` | Story 2.2, 2.3 | PR #126–#128, #130 |
| 8 | Statusnotat for 6.6 og 6.8 (delvis levert, må oppdateres når de er ferdige) | Story 6.6, 6.8 | `docs/uu-og-mobil-resultat.md`, `docs/nettlesermatrise.md` |
| 9 | Ny seksjon «Tillegg utenfor planen» (8 rader) | Slutten av filen | PR #108–#131 |
| 10 | Story 6.1 og UX-DR18: illustrasjonen er bare en høydeprofil (rutesilhuett, åser og sol er tatt bort) | Story 6.1, UX-DR18 | PR #122, `domene/illustrasjon.py`, `side.css` |
| 11 | AR-1: `httpx2` og `psycopg` i pakkelisten. Story 4.5: tenking avslått og token-grenser | AR-1, story 4.5 | `requirements.txt`, `tjenester/ki/ekte.py` |
| 12 | Spinen: `httpx2` 2.16.2 og bruk i MET-kallet; `updated` satt til 2026-12-03 | `ARCHITECTURE-SPINE.md` linje 232 | `requirements.txt`, `pyproject.toml`, `tjenester/met.py` |

**Spec-status (ikke i `epics.md`):** `spec-6-2-…del-1`, `…del-2`, `spec-sok-kartklikk-…` og `spec-f1-…` ble satt fra `in-review` til `done` etter at PR #110, #111, #112 og #114 var bevist merget.

**Rettet underveis (kartleggingen var feil eller ufullstendig):**
- Tidsformatet i story 1.12 er «(1 t 20 min)», ikke «(1 t 20)» som spec-en sa. Kontrollert i `domene/utvalg.py` og testene.
- Story 6.1 var mer utdatert enn kartleggingen antydet: illustrasjonen er ren høydeprofil (PR #122), ikke bare uten pynt på Søk.
- Kartleggingens påstand om fordelingen av turene mellom del 1 og del 2 av 6.2 ble sjekket mot spec-fila for del 2 (tur 19–24).

## 5. Overlevering

**Omfang:** minor. Alt er allerede implementert i dokumentene i denne økten.

- **Utvikler:** commit og PR for `epics.md`, fire spec-filer og dette dokumentet (gren `implementering/a4-plan-kode-samsvar`).
- **Produkteier (Hannah):** godkjenner PR-en.
- **Suksesskriterium:** en sensor som leser en story i `epics.md` og sammenligner med appen, finner enten at de stemmer, eller en merknad som forklarer avviket.

**Gjenstår (ikke del av dette steget):**
- Statusnotatene i 6.6 og 6.8 må oppdateres når del 2 og del 4 er gjort (ekte utstyr, README på 2. OS, siste axe-runde).
- Kommentaren i `turforslag/forms.py` linje 34 («Velg startpunkt») er en gammel kodekommentar og ligger utenfor planleggingsdokumentene.
- PRD §9 og reconcile-filene er ikke gjennomgått her (punkt A4, andre halvdel).
