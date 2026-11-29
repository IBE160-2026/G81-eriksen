---
title: 'Story 5.1 (P2): Bekledningstipsene lages etter faste regler'
type: 'feature'
created: '2026-11-29'
status: 'in-review'
baseline_commit: '07df97da11a245589b4ea6fc910699b9323bbe61'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/planning-artifacts/epics.md'
---

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** Turforslaget har ingen bekledningstips. Reglene fra FR-9 må finnes som ren, testet logikk før MET kobles på (5.2) og tipsene vises (5.3).

**Approach:** Ny modul `domene/tips.py` med dataklasser for værvarselet, uttak av kl. 10–16 Europe/Oslo, tipsreglene fra FR-9 og planlegging av når varsel skal hentes (FR-10). Ingen database, nett eller klokke i modulen.

## Boundaries & Constraints

**Always:**
- Bare standardbiblioteket (`zoneinfo` er med). Den eksisterende `tests/domene/test_bare_standardbibliotek.py` plukker opp modulen automatisk.
- `@dataclass(frozen=True)`: `Timeverdi(tidspunkt, temperatur_c, vind_ms, nedbor_mm)` (tidspunkt i UTC, `nedbor_mm` kan være `None`), `Varsel(timeverdier)` (tom liste gir `ValueError`) og `IngenVarsel(grunn)`. `Grunn` er `StrEnum` med `FOR_LANGT_FREM` og `UTILGJENGELIG` (AD-9, AR-11).
- `timeverdier_for_dag(timeverdier, dato)`: tidspunktene fra kl. 10.00 til og med kl. 16.00 Europe/Oslo den datoen, omregnet med `zoneinfo`. Tom tuple når ingen tidspunkt treffer. Dager med sommertid-/vintertidsovergang (28. mars og 31. oktober 2027) gir riktig tidsrom.
- `lag_bekledningstips(timeverdier)`: nedbør er summen for tidspunktene kl. 10.00–15.00 (perioder som starter i tidsrommet; manglende verdi teller 0 mm). Laveste og høyeste temperatur og største vind gjelder kl. 10–16.
- Tipsene er ordrett fra FR-9, i denne rekkefølgen: «Fare for nedbør – husk regntøy» (nedbør ≥ 0,5 mm), «Kaldt – ta med lue, votter og et varmt mellomlag» (laveste under 5 °C), «Ta med et ekstra lag» (laveste 5,0–15,0 °C, begge grenser med), «Varmt – ta med drikke og solbeskyttelse» (høyeste over 20 °C), «Mye vind – ta med vindtett jakke» (vind ≥ 8 m/s), og alltid «Gode sko og litt mat og drikke». «Kaldt …» og «Ta med et ekstra lag» vises aldri samtidig.
- `varselplan(dato, na)`: `HENT`, `FOR_LANGT_FREM` (mer enn 10 dager etter i dag) eller `PASSERT` (før i dag, eller i dag og klokka er 16.00 eller senere Europe/Oslo). Nåtidspunktet sendes inn.
- Tester i `tests/domene/test_tips.py` (`unittest.TestCase`, krav-ID som kommentar på `def`-linja, ingen database/nett/klokke): alle grenseverdier i story 5.1, de to sommertid-/vintertidsdagene, 09–15 UTC om vinteren og 08–14 UTC om sommeren, 16.00 UTC om vinteren utenfor, femtips-dagen (3 °C, 21 °C, 2 mm, 9 m/s) og den rolige dagen, og `varselplan` på 15.59, 16.00, i går, +10 og +11 dager.
- Krav-ID-er (FR-9, FR-10, AD-9, AR-11, NFR-6) i modul-docstring og som kommentar, som i `domene/ki_grense.py`.

**Ask First:**
- Hvis tipstekstene i `EXPERIENCE.md` › Mikrotekst avviker fra FR-9.

**Never:**
- Ingen kall til MET, ingen Django-import, ingen bruk av klokka i `domene/`, ingen visning i malene (5.2 og 5.3).
- Ikke endre andre moduler enn dokumentasjon (mappeoversikt, arkitektur, README-statusen, `sprint-status.yaml`).

</frozen-after-approval>

## Open Questions (avklares med Hannah før implementering)

1. **Navn på planen fra `varselplan`.** Story sier bare `HENT`, `FOR_LANGT_FREM`, `PASSERT`. `Grunn` har ikke `PASSERT`/`HENT`, så det trengs en egen `StrEnum`. Forslag: `Varselplan` med disse tre medlemmene.
2. **Parameternavn for «nå».** Story bruker `naa`, men repoet bruker `na` (`kan_sende_ki`). Forslag: `na`, for samsvar med koden (identifikatorer uten æøå, én skrivemåte).
3. **Tidspunkt uten tidssone.** Forslag: `Timeverdi` krever tidssone-bevisst tidspunkt og kaster `ValueError` ellers, og `timeverdier_for_dag`/`varselplan` gjør det samme for `na`. Slik kan ikke en lokal klokke snike seg inn som UTC.
4. **`lag_bekledningstips` med tom tuple.** Story sier ikke hva som skjer. Forslag: `ValueError` (kalleren sjekker at dagen har verdier; ingen verdier betyr «ingen varsel», ikke «rolig dag»). Alternativ: bare «Gode sko …».
5. **Nedbør når alle tidspunkt 10–15 mangler verdi.** Forslag: 0 mm (følger av «manglende verdi teller 0 mm»). Temperatur og vind mangler aldri i `Timeverdi`.
6. **«Mer enn 10 dager»** regnes i kalenderdager i Europe/Oslo (dato − dagens dato i Oslo). PRD sier «ca. 9–10 dager»; story låser 10. Forslag: følg story.

## Filer

- Ny: `domene/tips.py`, `tests/domene/test_tips.py`.
- Oppdateres: `docs/arkitektur.md` (rad for `domene/`), `README.md` (mappeoversikt, epic-tabellen når storyen er ferdig), `_bmad-output/implementation-artifacts/sprint-status.yaml` (`5-1` til `review`/`done`).
- `tzdata`: ligger ikke i `requirements.txt`; Django trekker den inn på Windows, og `zoneinfo` med `Europe/Oslo` brukes allerede i `tjenester/ki/`. Verifiseres i testkjøringen.
