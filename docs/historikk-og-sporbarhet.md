# Historikksjekk og sporbarhet (story 6.8 del 3, NFR-1, NFR-6, AR-20)

Kontrollert 29.11.2026 på `main` (commit 3de7d55) i en klone der alle 58 fjerngrener er hentet (`git fetch`). 382 commits er nåbare fra `git log --all`, 292 av dem er ikke sammenslåinger.

## 1. Filer som ikke skal ligge i repoet

Kommando (viser filnavn i alle commits på alle grener, ikke bare det som ligger der nå):

```
git log --all --name-only --pretty=format: | sort -u | grep -E '(^|/)(\.env($|\.local|\.production)|db\.sqlite3|node_modules/|venv/|\.venv/|logs/|staticfiles/|\.vercel/|build/|dist/|.*\.log$|.*\.pyc$)'
```

Resultat: ingen treff. Den eneste filen som starter på `.env` i historikken er `.env.example`, som skal være der (maler uten nøkler). `git ls-files` på dagens `main` viser også bare `.env.example`.

`.gitignore` dekker de forbudte mappene og filene. Kontrollert med `git check-ignore -v`:

| Sti | Regel i `.gitignore` |
|---|---|
| `node_modules/` | linje 3 |
| `venv/` | linje 7 |
| `build/`, `dist/` | linje 13 og 14 |
| `.env`, `.env.local` | linje 33 og 34 (`.env`, `.env.*`) |
| `db.sqlite3` | linje 41 |
| `logs/` | linje 43 |
| `staticfiles/` | linje 46 |
| `.vercel/` | linje 47 |

## 2. Nøkkelmønstre i hele historikken

`git log --all -G'<mønster>'` finner commits som legger til eller fjerner en linje som matcher. Kommandoen ble kjørt for hvert mønster i tabellen.

| Mønster | Treff | Vurdering |
|---|---|---|
| `sk-ant-` | 2 commits (15f09da, fc88c51) | Bare teksten «søk etter sk-ant-» i deferred-work.md og epics.md. Ingen nøkkel. |
| `sk-[A-Za-z0-9]{20,}` | 0 | |
| `ANTHROPIC_API_KEY` satt til en verdi på 12 tegn eller mer | 0 | |
| `AKIA[0-9A-Z]{16}` (AWS) | 0 | |
| `ghp_…`, `github_pat_` (GitHub) | 0 | |
| `npg_…`, `neon.tech` (Neon) | 0 | |
| `VERCEL_OIDC_TOKEN`, `vercel_…`, JWT (`eyJ…`) | 0 | |
| `BEGIN (RSA\|OPENSSH\|PRIVATE)` | 0 | |
| `SECRET_KEY = "<10 tegn eller mer>"` | 0 | |
| `postgres(ql)://bruker:passord@` | 1 commit (daced49, story 1.2) | Bare plassholdere i tester og dokumentasjon (`u:p@host`, `db.example.invalid`). Ingen ekte tilkobling. |

Treffene ble lest linje for linje; passord i plassholderne er ikke gjengitt her.

Konklusjon: ingen hemmelighet i historikken, så ingen nøkkel måtte trekkes tilbake eller byttes. Ekte nøkler (Anthropic, Neon) ligger bare i `.env` (ignorert) og i Vercel.

Begrensninger: søket gjelder commits som er nåbare fra grenene i klonen. Grener som er slettet på GitHub, og GitHubs egne PR-referanser, er ikke sjekket. Mønstrene finner kjente nøkkelformer, ikke vilkårlige passord.

## 3. Commit-meldinger og PR-er mot FR- og NFR-ID (NFR-6)

Telt med `git log --no-merges` (292 commits) og `gh pr list --state all` (84 PR-er). «ID» betyr FR-, NFR-, AR-, AD-, UX-DR- eller SM-nummer i tittel eller tekst.

| | Commits | PR-er |
|---|---|---|
| Nevner minst én ID | 38 | 29 |
| Nevner bare story- eller epic-nummer (for eksempel «Story 2.3») | 252 | 34 |
| Verken ID eller storynummer | 2 | 21 |

**Funn (avvik fra kravet):** Kravet er at commits og PR-er viser til FR- og NFR-ID-ene. Det oppfylles direkte bare for 38 av 292 commits (13 %) og 29 av 84 PR-er. De fleste nevner storyen (for eksempel «Story 2.3: Ola registrerer en gjennomført tur»), og storyens akseptansekriterier i `_bmad-output/planning-artifacts/epics.md` oppgir ID-ene. Sporbarheten finnes dermed, men er indirekte: commit → story → FR/NFR. Meldingene er ikke skrevet om, fordi historikken er pushet og sammenslått, og omskriving ville endret alle commit-ID-er etter den.

Eksempler med ID direkte i meldingen:

- `15f09da` «Story 6.8 del 1: README, P2-status og mappeoversikt (AR-20, AR-22)»
- `f5d758b` «Story 6.6 del 1: testplan for UU og mobil (SM-4, NFR-4), pause»

### Oppslag: story → FR/NFR

Hentet fra akseptansekriteriene i `epics.md` (31 stories i listen under; 3.5 er P2).

| Story | FR | NFR |
|---|---|---|
| 1.1 Appen starter lokalt etter README | | 1 |
| 1.2 Appen er publisert på Vercel | | 1, 10 |
| 1.3 Rolig og tilgjengelig grunnoppsett | | 3, 4 |
| 1.4 Turnivå og estimert tid | 2, 3 | 6 |
| 1.5 Byggeskriptet (AR-4) | | (ingen FR/NFR i kriteriene, gjelder AR-4) |
| 1.6 Turene lastes inn med én kommando | | (ingen FR/NFR i kriteriene) |
| 1.7 Turdatabasen har 15 turer (18 etter story 6.2, del 1) | 1 | |
| 1.8 Systemet velger og rangerer turer | 5, 8, 18 | |
| 1.9 Ola søker og får ett turforslag | 4, 6, 7, 12, 13 | 2, 3, 8 |
| 1.10 Rute på kart og i tekst | 6 | 4, 7 |
| 1.11 Nytt forslag | 7 | 2 |
| 1.12 Hjelp når ingen tur passer | 8 | 2 |
| 2.1 Konto, innlogging, utlogging | 14 | 5, 6, 8 |
| 2.2 Grense for mislykkede forsøk | | 8 |
| 2.3 Registrere gjennomført tur | 16, 17 | 2, 8 |
| 2.4 Åpne tur fra historikken | 7, 12, 16, 17, 18 | |
| 2.5 Gjesten blir bedt om å logge inn | 14 | 8 |
| 2.6 Slette kontoen | 15 | 2, 8 |
| 3.1 Vurderingene bestemmer nivåtaket | 18, 19 | 2, 6 |
| 3.2 Søket bruker nivåtaket og historikken | 5, 7, 8, 17, 18, 19 | 2, 8 |
| 3.3 Begrunnelsen forklarer nivået | 7, 8, 12, 17, 19 | 2 |
| 3.4 Testbrukeren viser personaliseringen | 5, 7, 12, 14, 16, 17, 19, 20, 21 | 1, 2, 10 |
| 3.5 (P2) Turtyper Ola har vært fornøyd med | 5, 7, 12, 20, 21 | 2 |
| 4.1 KI-tjenesten, ett grensesnitt | 12, 13 | 5 |
| 4.2 Systemet sjekker KI-teksten | 8, 12, 13 | |
| 4.3 Forkastede KI-svar logges | 13 | 5 |
| 4.4 Grense per nettleser og døgn | 13 | 5, 8 |
| 4.5 KI skriver begrunnelsen | 4, 5, 7, 8, 11, 12, 13, 17 | 2, 5, 8 |
| 6.5 Kartfargene målt mot ekte fliser | | 4, 7 |
| 6.6 UU og mobil | 21 | 3, 4, 6 |
| 6.7 Brukertest | 14, 15 | 5 |
| 6.8 Repoet og README | 21 | 1, 4, 6, 10 |

### PR-er og commits uten ID, med begrunnelse

- **Ingen ID, bare storynummer (34 PR-er, 252 commits):** story-PR-er og deres statuskommits. ID-ene følger av oppslaget over.
- **PR-er uten ID og uten storynummer (21):**
  - Oppsett og planlegging før kode (#1–#8, #13, #14, #17, #18): BMAD-installasjon, PRD, wireframes, logger og README-utkast. Dokumentasjon uten krav å vise til.
  - Statusendringer (#75, #73, #83): endrer bare `sprint-status.yaml` etter en merget story.
  - Utsatt-notat og små rettinger (#65, #64, #33, #41): `deferred-work.md`, kartbeskrivelse som dekkes av sticky kart (FR-6, NFR-4 i praksis), testhopp for Postgres lokalt, README-status.
  - KI- og tekstjusteringer (#76 «KI: skru av tenking», #80 «Tekster godkjent»): knyttes til FR-12/FR-13 og UX-DR31, men ID-en står ikke i tittel eller tekst.
- **Commits uten ID eller storynummer (2):** `02f8899` «Initialiser gruppeprosjekt for IBE160» og `65465e9` «Add English translation of product brief». Begge er oppsett og dokumentasjon.

### Tiltak videre

Fra og med neste commit og PR (resten av 6.8, og alle nye stories) står FR/NFR-ID-ene i PR-beskrivelsen. Eldre meldinger blir stående som de er.
