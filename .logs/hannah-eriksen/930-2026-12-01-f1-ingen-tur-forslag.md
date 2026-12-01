# F1: «ingen tur» gir konkrete forslag

## 2026-12-01 — Hannah Eriksen

### Oppgave
Brukertest-funn F1: «Utsikt fra Grorud stasjon, 2,5 t» ga ingen tur. Hannah ba om å ta F1.

### Plan
- ut.no-søk etter korte utsiktsturer fra Grorud stasjon (agent): ingen oppfyller kravene (første punkt ≤ 500 m, bygbar mot Turrutebasen, ≤ 2,5 t). Nærmeste: Røverkollen-rundtur (119726041, start 1,1 km fra stasjonen, hull 245/155 m).
- Hannah valgte å forbedre forslagene (a: navngi startpunkt, c: ordlyd) i stedet for ny tur. Spec: [spec-f1](../../_bmad-output/implementation-artifacts/spec-f1-ingen-tur-gir-konkrete-forslag.md).

### Resultat
- Gren `implementering/f1-utsikt-grorud` fra main db6421f. `foresla_endringer` (`domene/utvalg.py`): startpunktforslaget er et POST-forslag med stedsnavn («Prøv fra Vettakollen stasjon», `endre_sok` fikk gren for startpunkt), turtypeforslaget har tid («Prøv marka (1 t 20 min)»). `er_lenke` fjernet, panelmalen har bare POST-knapper. F1-test mot ekte data (`tests/domene/test_f1_ekte_data.py`).
- 1186 tester, ruff check og format OK (kjørt av hovedsesjonen). Spec `in-review`.
- Avvik fra spec-ordlyden: tid skrives «1 t 20 min» (appens format), stedet heter «Vettakollen stasjon» (data), og «Prøv uten startpunkt» vises bare når stedsnavn mangler.

### Åpne punkter
- Hannah godkjenner tekstene «Prøv fra <sted>» og «Prøv <turtype> (<tid>)» ([ASSUMPTION]) og tolkningen av «Prøv uten startpunkt».
- Panelet er ikke sett i Chrome for F1-søket; Hannah ser det i forhåndsvisningen.
- Blindveien ved nivåtak-panelet (`bare_over_nivatak`, f.eks. 600 min) viser fortsatt ingen forslag (utsatt).
- F3 (fornøydhet 1) ikke fulgt opp.
- Ikke pushet; PR når Hannah ber om det.
