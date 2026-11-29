---
title: 'Story 5.3 (P2): Ola ser bekledningstips på turforslaget'
type: 'feature'
created: '2026-11-29'
status: 'in-review'
baseline_commit: 'f23aee3'
route: 'dispatch'
review_loop_iteration: 1
context:
  - '{project-root}/_bmad-output/planning-artifacts/epics.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-5-1-bekledningstipsene-lages-etter-faste-regler.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-5-2-vaervarselet-hentes-fra-met-via-en-buffer.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Reglene (5.1) og MET-tjenesten (5.2) finnes, men Ola ser ingen bekledningstips. Turforslaget må vise tips for startpunktet kl. 10–16 på valgt dato (for turforslag fra historikken: i dag), og forklare hvorfor når varselet mangler (FR-9, FR-10, FR-6).

**Approach:** Ny modul `turforslag/bekledning.py` samler `varselplan`, `hent_varsel` og `lag_bekledningstips` til én `BekledningsVisning` (eller `None`). Viewene kaller bare den (views kan etter `ViewsLagdelingTest` ikke importere `domene.*`). Ny partial `_bekledningstips.html` settes inn som punkt 8 i `_forslag_innhold.html`, mellom Forklaringspanelet og knappene. All tekstformatering ligger i `domene/tekst.py`.

## Boundaries & Constraints

**Always:**
- **Når:** turforslag med status `TREFF` eller `TOPPTUR_ERSTATTET`, både fra søk (`forslag`, hel side og fragment, også etter «Nytt forslag») og fra historikken (`historikk_tur`: dato er `timezone.localdate()`, `h2` har dagens ukedag, seksjonen står på samme plass, også for tur over nivåtaket). Ikke i Tilstandspanel (ingen treff, nivåtak, alle vist) og MET kalles da ikke.
- **Kall:** `varselplan(dato, timezone.now())`. `PASSERT` gir ingen seksjon og ingen MET-kall, og malen lager ikke noe tomt element. Ellers `hent_varsel(startpunkt_lat, startpunkt_lon, startpunkt_hoyde_m, dato)`. `Varsel` gir `lag_bekledningstips(varsel.timeverdier)`. `IngenVarsel(FOR_LANGT_FREM)` og `IngenVarsel(UTILGJENGELIG)` gir de to meldingene. Viewet regner, filtrerer eller formaterer ingenting selv (AR-2). Været lagres ikke i `Soketilstand`, som ikke får nye felt (AD-5). Historikk-åpning endrer ikke søketilstanden og kaller ikke KI.
- **Med tips:** `h2` «Bekledningstips for {dag}» ({dag} = ukedag med små bokstaver), grunnlagslinjen «Etter værvarselet for startpunktet kl. 10–16.» i `caption`, så lenken «Data fra MET Norge» rett etter (til MET Norge; teksten står nøyaktig én gang på siden), så tipsene som liste med aprikos-prikker. Prikkene kommer fra CSS (`li::before` med `--accent`), uten `style`-attributt i malen (AR-17). Aprikos er bare dekor, aldri tekst.
- **Uten tips:** `h2` «Bekledningstips for {dag}» og en Melding (type info, ikon og fet tittel, ingen brødtekst, `role="status"`, ikke `fokus`, så fokus blir på `h1`) i stedet for grunnlagslinje, lenke og liste: «Jeg har ikke værvarsel for {lørdag 28. november} ennå, så jeg kan ikke gi bekledningstips. Varselet kommer omtrent 9–10 dager før.» (`FOR_LANGT_FREM`) og «Jeg får ikke hentet værvarselet akkurat nå, så jeg kan ikke gi bekledningstips.» (`UTILGJENGELIG`). «Data fra MET Norge» står da ikke på siden. Resten av turforslaget vises som vanlig, også ved tidsavbrudd (5 s fra 5.2).
- **Formatering i `domene/tekst.py`:** nye `formater_ukedag(dato)` («lørdag») og `formater_dato_med_ukedag(dato)` («lørdag 28. november»), pluss en `BekledningsVisning`-dataklasse med ferdig tekst (overskrift, grunnlag, tips, meldingstekst, kreditering). Testet i `tests/domene/`.
- **Tekstene** står ordrett som i `EXPERIENCE.md` › Mikrotekst. De to meldingene er [ASSUMPTION]: se «Åpent» under.
- **CSS:** `side.css`, bruker eksisterende `caption`, `.melding-*` og tokens. Brytes på 360 px uten sidelengs rulling (NFR-3).
- **Tester** i `tests/web/test_bekledning.py` og `tests/domene/`: tips (alle fem og den rolige dagen via fixtures), begge meldingene, `PASSERT` (i dag etter 16.00, passert dato), turforslag fra historikken (for i dag, også over nivåtaket), «Nytt forslag» (fragment og vanlig side), ny innlasting uten nytt MET-kall, Tilstandspanel (ingen kall), krediteringen («Data fra MET Norge» nøyaktig én gang med tips, også fra historikken, aldri uten), kartkrediteringen uendret, og at tidsavbrudd gir resten av forslaget. Krav-ID FR-9, FR-10, FR-17 og NFR-7 som kommentar på `def`. MET byttes med fixtures fra 5.2: `FalskMet` og `ok()` flyttes til en felles `tests/tjenester/falsk_met.py` (importeres av både `test_met.py` og de nye testene), og webtestene patcher `turforslag.bekledning.hent_varsel` med `functools.partial(hent_varsel, klient=falsk.klient())` og `timezone.now` i `turforslag.bekledning`. Ingen nettverkskall.
- Eksisterende tester for Epic 1–4 består uendret. Kommentaren «Bekledningstips kommer senere» i `forslag.html` oppdateres.

**Ask First:**
- Hvis `_forslag_innhold.html`-endringen får eksisterende snapshot-/rekkefølgetester til å feile på en måte som tyder på at punkt 8 ikke kan stå mellom Forklaringspanelet og knappene.

**Never:**
- Ingen MET-kall fra nettleseren eller fra `domene/`. Ingen nye felt i `Soketilstand`. Ingen `style`-attributter. Ingen endring av `domene/tips.py` eller `tjenester/met.py` (utover det som er nødvendig for felles testhjelper i `tests/`). «Data fra MET Norge» skal ikke stå på kartet eller i basismalen.

</frozen-after-approval>

## Avklarte punkter (Hannah svarte «ok på alle» 2026-11-29)

1. **De to meldingene er [ASSUMPTION].** Epics sier at de brukes, men står som foreløpige i koden og PR-en til produkteier godkjenner. Forslag: du godkjenner dem nå (som alle andre [ASSUMPTION]-tekster 2026-11-28), så merkes de «Godkjent 2026-11-29, Mikrotekst» i koden og `EXPERIENCE.md`. Ellers legger jeg inn kommentaren `[ASSUMPTION] … foreløpig til produkteier har godkjent den` og nevner det i PR-en.
2. **Første ekte MET-kall.** Ingen test har kalt ekte MET. `MET_USER_AGENT` er satt hos Vercel (Production og Preview, sjekket). Forslag: etter merge åpner jeg produksjon og ser at tips (eller meldingen) vises, og retter 5.2 hvis det ekte svaret avviker. Hvis MET svarer 403/429 pga. User-Agent, ser Ola «Jeg får ikke hentet værvarselet …», og turforslaget virker som vanlig.

## Filer

- Nye: `turforslag/bekledning.py`, `turforslag/templates/turforslag/_bekledningstips.html`, `tests/web/test_bekledning.py`, `tests/tjenester/falsk_met.py`, tester for de nye `tekst.py`-funksjonene i `tests/domene/`.
- Endres: `turforslag/views.py` (kontekstnøkkel `bekledning` i `forslag` og `historikk_tur`), `turforslag/templates/turforslag/_forslag_innhold.html` (punkt 8) og `forslag.html` (kommentar), `turforslag/static/css/side.css`, `domene/tekst.py`, `tests/tjenester/test_met.py` (bruker felles hjelper), README (status, mappeliste), `docs/arkitektur.md` (hvis nødvendig), `EXPERIENCE.md` (godkjenning, hvis svar på punkt 1), `sprint-status.yaml`.
