---
title: 'Story 5.2 (P2): Værvarselet hentes fra MET via en buffer'
type: 'feature'
created: '2026-11-29'
status: 'in-review'
baseline_commit: '29c5d98'
route: 'dispatch'
review_loop_iteration: 1
context:
  - '{project-root}/_bmad-output/planning-artifacts/epics.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-5-1-bekledningstipsene-lages-etter-faste-regler.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Appen har bekledningsreglene (5.1), men ingen måte å få et værvarsel på. All kontakt med MET må gå gjennom én tjeneste som følger MET-vilkårene og aldri lar et MET-avbrudd stoppe turforslaget (FR-10, AD-9, AR-11).

**Approach:** `tjenester/met.py` med `hent_varsel(lat, lon, hoyde_m, dato) -> Varsel | IngenVarsel`, en buffer i modellen `Vaerbuffer` (Neon/SQLite) per avrundet koordinat og høyde, `If-Modified-Since`, 5 sekunders tidsavbrudd og 60 sekunders ventetid etter feil. Ingen visning i malene (det er 5.3).

## Boundaries & Constraints

**Always:**
- **Kall:** Locationforecast 2.0 `compact`, `lat` og `lon` rundet til 4 desimaler (aldri 5 eller flere i adressen), `altitude` lik `hoyde_m` i hele meter. Bare `tjenester/met.py` inneholder `api.met.no`. `tjenester/` importerer aldri `turforslag/` (AR-2).
- **User-Agent:** `settings.MET_USER_AGENT` uendret. Mangler eller er den tom: ingen kall, `IngenVarsel(UTILGJENGELIG)` og en advarsel i loggen.
- **Modell `Vaerbuffer`** i appen `tjenester` (migrasjon `0002`): `lat` og `lon` som `DecimalField(max_digits=8, decimal_places=4)`, `hoyde_m`, `timeverdier` (`JSONField`, hele tidsserien), `expires`, `last_modified` (teksten fra svaret), `siste_feil` (tidspunkt). Unik nøkkel på `lat`, `lon`, `hoyde_m`. Virker på SQLite og Postgres. Ingen andre tabeller.
- **Buffer:** `expires` frem i tid → bufferen brukes for alle datoer, MET kalles ikke. `expires` passert → kall med `If-Modified-Since` fra lagret `last_modified`. 304 beholder timeverdiene og oppdaterer `expires` (og `last_modified` hvis svaret har den). 200 og 203 erstatter timeverdier, `expires` og `last_modified`. 203 gir i tillegg en advarsel i loggen.
- **Tolking:** hvert tidspunkt blir en `Timeverdi` (UTC, `air_temperature`, `wind_speed`, nedbør fra `next_1_hours`, ellers fra `next_6_hours`, ellers `None`). Resultatet er `Varsel(timeverdier_for_dag(...))`. Ingen tidspunkt kl. 10–16 Oslo for datoen gir `IngenVarsel(FOR_LANGT_FREM)`.
- **Feil:** tidsavbrudd over 5 s, nettfeil, statuskode som ikke er 200, 203 eller 304 (for eksempel 403, 429, 500, 503) og svar som ikke kan tolkes gir `IngenVarsel(UTILGJENGELIG)`. Ingenting kastes til view. Utløpt buffer brukes ikke til tips, men blir stående for neste `If-Modified-Since`. Et ugyldig svar lagres ikke. Feilen logges med statuskode eller årsak, uten personopplysninger.
- **Ventetid:** etter en feil mot en koordinat kalles ikke MET på nytt innen `settings.MET_VENTETID_ETTER_FEIL_S = 60`; tjenesten gir `IngenVarsel(UTILGJENGELIG)` med en gang. Tidspunktet lagres i `siste_feil`.
- **Samtidighet:** ingen transaksjon eller lås mens MET-kallet pågår. Skriving med `update_or_create` på den unike nøkkelen. To samtidige kall gir én rad uten krasj.
- **Tester** i `tests/tjenester/test_met.py` (krav-ID FR-9/FR-10 på `def`-linja) med lagrede svar i `tests/fixtures/met/` (200 med timeverdier, 200 med bare 6-timersverdier, 304, 429, 500, ugyldig JSON) og en falsk transport som teller kallene. De dekker avrunding (59.912345 → 59.9123), User-Agent (også tom/mangler), buffer, `If-Modified-Since`, 304 og 200, 203, ventetid etter feil, tidsavbrudd, `FOR_LANGT_FREM`, og samtidig skriving (rad opprettet mellom lesing og skriving, én rad til slutt, fortsatt `Varsel`). Test at `api.met.no` bare står i `tjenester/met.py`.
- Dokumentasjon: `docs/arkitektur.md`, README (kreditering «Data from MET Norway» hører til 5.3), `.env.example` er uendret, `tjenester/apps.py`-docstring, `sprint-status.yaml`.

**Ask First:**
- Hvis `httpx2` ikke kan låses i `requirements.txt` og `pyproject.toml` uten at `test_kildetre.py` eller byggingen på Vercel feiler.

**Never:**
- Ingen MET-kall fra nettleseren, fra maler eller fra `domene/`. Ingen ekte nettkall i testene. Ingen e-post i User-Agent. Ingen visning av tips (5.3). Ikke endre `domene/tips.py`.

</frozen-after-approval>

## Avklarte åpne punkter (Hannah svarte «ok på alle» 2026-11-29)

1. **HTTP-klient.** `requirements.txt` har ingen HTTP-pakke. `httpx2` 2.16.2 ligger i venv som avhengighet av `anthropic`, og testene importerer den allerede. Forslag: bruk `httpx2` direkte, lås den som egen linje (`httpx2==2.16.2`) i `requirements.txt` og `pyproject.toml`, og test med `httpx2.MockTransport` (samme mønster som `tests/tjenester/test_ki.py`). Alternativ: `urllib` fra standardbiblioteket med en injisert transportfunksjon (ingen ny pakke, men mer hjemmelaget kode).
2. **Hvordan testene styrer klient og klokke.** Forslag: `hent_varsel(lat, lon, hoyde_m, dato, *, klient=None, na=None)`. Uten `klient` lages en `httpx2.Client(timeout=5.0)` per kall, og uten `na` brukes `timezone.now()`. Slik som `EkteKi(http_client=...)`.
3. **Svar uten `Expires`.** MET sender normalt `Expires`, men spec sier ikke hva som skjer hvis den mangler eller ikke kan leses. Forslag: da regnes `expires` som nå + 10 minutter (aldri tom, så bufferen ikke kalles ved hver forespørsel).
4. **Feil før noe er lagret.** Ventetiden bor i `Vaerbuffer.siste_feil`, men raden finnes ikke ennå ved første feil. Forslag: raden opprettes da med tom `timeverdier` (`[]`), `expires` tom (null) og `siste_feil` satt, og `timeverdier` og `expires` er derfor tillatt tomme i modellen. En rad med tom tidsserie brukes aldri til tips.

## Filer

- Nye: `tjenester/met.py`, `tjenester/migrations/0002_vaerbuffer.py`, `tests/tjenester/test_met.py`, `tests/fixtures/met/*.json`.
- Endres: `tjenester/models.py`, `config/settings.py` (`MET_VENTETID_ETTER_FEIL_S`), `requirements.txt` og `pyproject.toml` (hvis `httpx2` låses), `docs/arkitektur.md`, `tjenester/apps.py`, `sprint-status.yaml`.
