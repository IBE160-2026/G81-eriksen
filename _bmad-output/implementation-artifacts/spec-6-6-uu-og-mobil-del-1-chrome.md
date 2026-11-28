---
title: '6.6 del 1: testplan, automatisk UU-kjøring og manuell sjekkliste i Chrome'
type: 'chore'
created: '2026-11-28'
status: 'in-progress'
baseline_commit: '9723fd3f604380b1b214c94bd281e2bc87a9490d'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-G81-eriksen-2026-11-06/EXPERIENCE.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** SM-4 og NFR-4 er ikke dokumentert: ingen testplan, ingen axe-kjøring på alle skjermer, og sjekklisten i Accessibility Floor (EXPERIENCE.md l. 358–376) er aldri gått gjennom (320 px, 200 % tekstzoom, tastatur, fokus, reduced-motion). Kjente avvik (24 px «Vis passord», h1-fokus ved full innlasting) er ikke rettet.

**Approach:** Skriv testplanen først, kjør axe-core mot den publiserte siden og de manuelle punktene som kan testes i Chrome, dokumenter alt i `docs/uu-og-mobil-testplan.md` og `docs/uu-og-mobil-resultat.md`, og rett funn som bryter NFR-3/NFR-4 i samme PR. Del 2 (ekte mobil, NVDA, VoiceOver/TalkBack, README-søket på mobil) er utsatt i deferred-work.md.

## Boundaries & Constraints

**Always:** Norsk. Testplanen committes før resultatene (AC: «skrevet før testen»). Verktøy med versjon (axe-core, Chrome), dato og testmåte står per punkt. Hvert funn har skjerm, WCAG-kriterium eller NFR-ID, alvorlighet og hva som skjedde. Funn som ikke rettes får begrunnelse og en issue i `.logs/hannah-eriksen/issues.md`. Test mot `https://your-next-adventure.vercel.app/` (testbruker `testbruker@example.com` / `Testbruker2026`); lokal kjøring bare for rettinger før de er publisert. Lys modus (6.3 er ikke levert; merknad i planen).

**Never:** Ikke påstå at ekte mobil, NVDA eller VoiceOver/TalkBack er testet. Ikke legg axe-core i `requirements*.txt` eller repoet som pakke (injiseres i DevTools). Ikke slett testbrukeren eller en ekte konto ved test av «Bekreft sletting» (bruk egenlaget konto eller ikke bekreft). Ikke store brukerdata eller hemmeligheter i docs.

## I/O & Edge-Case Matrix

| Skjerm | Tilstand | Forventet | Feilhåndtering |
|---|---|---|---|
| Søk | første visning; med feil (ingen varighet) | axe: 0 brudd | funn dokumenteres, rettes |
| Turforslag | vanlig; `TOPPTUR_ERSTATTET`; fra historikken | axe: 0 brudd | som over |
| Tilstandspanel | ingen treff; nivåtak; alle vist | axe: 0 brudd | som over |
| Logg inn / Lag konto | med feil; krav om konto | axe: 0 brudd | som over |
| Registrer | med feil | axe: 0 brudd | som over |
| Historikk | tom (ny konto); med rader (testbruker) | axe: 0 brudd | som over |
| Konto, Bekreft sletting, 404 | vanlig | axe: 0 brudd | som over |

</frozen-after-approval>

## Code Map

- `_bmad-output/planning-artifacts/ux-designs/ux-G81-eriksen-2026-11-06/EXPERIENCE.md` l. 358–376 -- Accessibility Floor, 12 punkter + landemerker; testplanen går dem punkt for punkt (UX-DR34). Punktet «bare tastatur» og «kartet holder ikke på fokus» hører under punkt 4.
- `turforslag/urls.py` -- URL-er: `/`, `/forslag/<sok_id>/` (id fra POST til `/`), `/logg-inn/`, `/lag-konto/`, `/registrer/<tur_id>/`, `/historikk/`, `/historikk/<id>/`, `/konto/`, `/konto/slett/`, `/finnes-ikke/` (404).
- `docs/brukertest-testplan.md`, `docs/kartfarger.md`, `docs/ki-testplan.md` -- formatmaler (nummererte seksjoner, tabeller); skjermbilder i `docs/skjermbilder/`.
- `.logs/hannah-eriksen/issues.md` l. 56, 58, 98, 104, 121, 129 -- kjente UU-avvik å teste: «Vis passord» 24 px, h1-fokus ved full innlasting (UX-DR25), 320 px/200 % zoom, reduced-motion, Avbryt/feil i sletting, nivåtekster.
- `turforslag/static/css/`, `turforslag/static/js/` og `turforslag/templates/` -- sannsynlige rettesteder; endres bare for funn.
- Verktøyet fra 1.3: kildene er uenige (Lighthouse i spec-1-3, axe-core i epic-1/6-context); denne storyen bruker axe-core injisert via DevTools som hovedmåling, og Lighthouse (accessibility) som tilleggsmåling på Søk.

- Chrome-verktøy: bruk skillen `claude-in-chrome` (ekte Chrome, ny fane, `tabs_context_mcp` først). Skjermbilder tidsavbrytes på sider med Leaflet-kartet: les DOM via `javascript_tool`, og lagre skjermbilder med computer zoom `save_to_disk`, scale 1. Verktøyet maskerer deler av URL-er/id-er i utdata, så les søke-id fra DOM/JS, ikke skriv dem av. axe-core: last fra cdnjs (`axe-core` med fast versjon, minst to uker gammel) via `javascript_tool`, kjør `axe.run()`. Ikke utløs alert/confirm-dialoger.
- Neon/Vercel: appen kjører mot Neon; ikke bekreft sletting av ekte kontoer.

## Tasks & Acceptance

**Execution:**
- [ ] `docs/uu-og-mobil-testplan.md` -- skriv planen før testing: skjermer og tilstander (tabellen over, med hvordan hver nås), verktøy med versjon, Chrome-versjon, sjekklisten punkt for punkt med testmåte, hva som er utsatt til del 2 -- SM-4, UX-DR34
- [ ] `docs/uu-og-mobil-resultat.md` -- axe-resultat per skjerm/tilstand, manuelt resultat per sjekklistepunkt (resultat, dato, testmåte), funnliste (skjerm, WCAG/NFR-ID, alvorlighet, hva skjedde, rettet/ikke med PR eller issue) -- NFR-4, NFR-6
- [ ] `docs/skjermbilder/` -- skjermbilder fra 320 px og 200 % tekstzoom for nøkkelskjermer
- [ ] Rettinger i `turforslag/` (CSS/JS/maler) -- bare for funn som bryter NFR-3/NFR-4, med test der det er mulig; test gjentas for punktet
- [ ] `.logs/hannah-eriksen/issues.md` -- funn som ikke rettes; avkryss de gamle UU-punktene som er sjekket
- [ ] `README.md` -- lenke til testplan og resultat i dokumentasjonslinjen (AR-21); fjern 6.6 fra «ikke laget» først når del 2 er gjort (merk «del 1 gjort»)

**Acceptance Criteria:**
- Given testplanen, when den leses, then den lister skjermer/tilstander, verktøy med versjon, nettleser og hvert punkt i Accessibility Floor, og er committet før resultatfilen.
- Given axe-core på den publiserte siden, when den kjøres på alle skjermer/tilstander i matrisen, then resultatet står i resultatfilen, og gjenstående brudd er begrunnet.
- Given sjekklisten, when den er gått gjennom i Chrome, then hvert Chrome-testbare punkt har resultat, dato og testmåte, og punkter som krever ekte utstyr er merket «del 2».
- Given et funn som bryter NFR-3/NFR-4, when det er rettet, then PR-en viser til funnet og testen er gjentatt.
- Given repoet, then `manage.py test`, `ruff check .` og `ruff format --check .` består.

## Implementation Notes

## Spec Change Log

## Review Triage Log

## Verification

**Commands:**
- `venv/Scripts/python.exe manage.py test` -- expected: OK
- `venv/Scripts/python.exe -m ruff check . && venv/Scripts/python.exe -m ruff format --check .` -- expected: All checks passed

**Manual checks:**
- Alle lokale lenker i README og docs/uu-og-mobil-*.md finnes på disk.
- Rettinger sjekket i Chrome mot publisert forhåndsvisning eller lokalt, og testen gjentatt.
