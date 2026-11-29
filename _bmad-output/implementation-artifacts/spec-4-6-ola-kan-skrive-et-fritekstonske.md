---
title: 'Story 4.6 (P2): Ola kan skrive et fritekstønske'
type: 'feature'
created: '2026-11-29'
status: 'in-review'
baseline_commit: 'dcaa14f'
route: 'dispatch'
review_loop_iteration: 1
context:
  - '{project-root}/_bmad-output/planning-artifacts/epics.md'
  - '{project-root}/_bmad-output/implementation-artifacts/epic-4-context.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Søk har ingen plass til et ønske med egne ord. Feltet, valideringen og telleren må være på plass før KI kan tolke ønsket (4.7), uten at noe vises for Ola eller endrer søket før da (FR-4, PRD §7.1).

**Approach:** Innstillingen `FRITEKST_AKTIV = False` i `settings`. Med `True` får `SokForm` feltet `onske` (etter Startpunkt) og Søk viser en `<textarea>` med teller (JavaScript) og feilvisning. Valideringen (200 tegn, `\r\n` → `\n`, trim) ligger i en ren funksjon i `domene/`. Ønsket valideres, men lagres og brukes ikke.

## Boundaries & Constraints

**Always:**
- `FRITEKST_AKTIV = False` i `config/settings.py` (ved KI-grensene). Med `False` har skjemaet ikke feltet, Søk er som før, og en manipulert POST med `onske` gir ingen feil og lagrer ingenting (Django ignorerer ukjente felt). Testene slår feltet på med `override_settings`.
- **Domene:** ny `domene/onske.py` (bare standardbiblioteket, krav-ID i docstring): `MAKS_ONSKE = 200`, `rens_onske(tekst) -> str` (`\r\n` og `\r` til `\n`, trim av mellomrom og linjeskift først og sist; bare mellomrom gir `""`) og `lengde_onske(tekst) -> int` (antall kodepunkter via `len()` på renset tekst). Testet i `tests/domene/`.
- **Skjema:** `onske = CharField(required=False, strip=False)` uten `max_length`, bare når `FRITEKST_AKTIV`. `clean_onske` bruker `rens_onske` og kaster feilen «Ønsket kan ha høyst 200 tegn. Nå har det {n}.» over 200. Feltet står sist i `FELTREKKEFOLGE` (etter Startpunkt) bare når det finnes, så `forste_feil` gir det fokus (`aria-invalid="true"`, `aria-describedby` med feil først, «!»-ikon i `_feltfeil.html`), også uten JavaScript og i en manipulert POST. `til_sok()` og `Sok` røres ikke; `Soketilstand` får ingen nye felt (AD-5). Et gyldig søk med ønske gir samme søk, rangering, begrunnelse og Forklaringspanel som uten ønske, og ingen melding om ignorert ønske.
- **Mal:** ny `_tekstomrade.html` (ikke endre `_tekstfelt.html`) med `<textarea>`: etikett «Fritekstønske (valgfritt)», plassholder «For eksempel "rundt 5 km" eller "forbi et vann"», hjelpetekst «Jeg prøver å ta hensyn til ønsket ditt.», ingen `maxlength`. Inkluderes i `sok.html` etter Startpunkt og før «Finn en tur», bare når `skjema.onske` finnes. Ingen `style`-attributter (AR-17).
- **JavaScript** (`forbedring.js`, samme stil: ES5, `try/catch`, bygges i DOM så siden virker uten): telleren «{n} / 200 tegn» (starter på «0 / 200 tegn») under feltet, kodepunkttelling lik serveren (`Array.from` med reserve, `\r\n` → `\n`, trim; et emoji er ett tegn), og en egen `aria-live="polite"`-region (bygd av JS ved siden av feltet) som leser opp «Ønsket kan ha høyst 200 tegn.» én gang når grensen passeres, og nullstilles når n ≤ 200. Uten JavaScript vises ingen teller.
- **CSS** i `side.css`: `textarea` får samme stil som `select`/`input` i `.skjemafelt` (kant, avrunding, fokus, feilkant, plassholderfarge), `min-height` for minst 3 linjer, `resize: vertical`, `font-family: inherit`, og berøringsmål/kontrast som ellers.
- **Tester:** `tests/web/test_sok.py` (utvides, `Skjema`-hjelperen lærer `textarea`) og ev. `tests/web/test_fritekst.py`: skjult med `False` (ingen `<textarea`, ingen «Fritekstønske», manipulert POST gir 302 og ingenting lagret), vist med `override_settings(FRITEKST_AKTIV=True)` (etikett, plassholder, hjelpetekst, etter Startpunkt, ingen `maxlength`, ingen teller uten JS), grensen (200 ok, 201 feil med «Nå har det 201.», `\r\n` og mellomrom først/sist, bare mellomrom er tomt, emoji teller som ett), feilvisning (`aria-invalid`, fokus, «!»-ikon, `feltfeil` én gang) også i manipulert POST, og at et gyldig ønske gir samme redirect og samme forslag som uten. Krav-ID FR-4 på `def`. Eksisterende tester for 4.1–4.5 består uendret.
- Dokumentasjon: README (P2-tabellen, statuslinjer), `epic-4-context.md` (hvis den nevner 4.6 som planlagt), `sprint-status.yaml` (4-6 → review), kommentarene «ingen fritekst» i `domene/sok.py`, `sok.html` og `test_sok.py`.

**Ask First:**
- Hvis `forbedring.js`-telleren ikke lar seg bygge uten å røre den eksisterende live-regionen `[data-lastestatus]`.

**Never:**
- Ingen lagring av ønsket (verken i økta, `Soketilstand` eller database), ingen KI-kall, ingen endring av rangeringen. Ikke slå `FRITEKST_AKTIV` på (det gjør 4.7). Ingen `maxlength` på feltet. Ønsket skal ikke logges.

</frozen-after-approval>

## Avklarte punkter (Hannah svarte «ok på alle» 2026-11-29)

1. **To [ASSUMPTION]-tekster.** Feilmeldingen «Ønsket kan ha høyst 200 tegn. Nå har det {n}.» og opplesningen «Ønsket kan ha høyst 200 tegn.» står som foreløpige. Forslag: du godkjenner dem nå (som alle andre tekster 2026-11-28/29), så merkes de «Godkjent 2026-11-29, Mikrotekst» i koden og i `EXPERIENCE.md` l.157. Ellers merkes de foreløpige i koden og nevnes i PR-en.
2. **Tegntelling og sammensatte emoji (til orientering, ingen handling).** JS og Python teller begge kodepunkter, så de er alltid like. Et enkelt emoji er ett tegn, men sammensatte emoji (for eksempel familie eller hudtone med ZWJ) består av flere kodepunkter og teller flere. Det er konsistent og trygt (aldri streng på serveren enn i nettleseren).

## Filer

- Nye: `domene/onske.py`, `tests/domene/test_onske.py`, `turforslag/templates/turforslag/_tekstomrade.html`, ev. `tests/web/test_fritekst.py`.
- Endres: `config/settings.py`, `turforslag/forms.py`, `turforslag/templates/turforslag/sok.html`, `turforslag/static/forbedring.js`, `turforslag/static/css/side.css`, `tests/web/test_sok.py`, `domene/sok.py` (kommentar), README, `epic-4-context.md`, `sprint-status.yaml`, `EXPERIENCE.md` (godkjenning).
