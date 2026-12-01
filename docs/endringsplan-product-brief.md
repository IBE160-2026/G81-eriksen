# Endringsplan for product brief – Your Next Adventure

> Arbeidsnotat fra oktober, lagt i repoet 2026-12-01 (lå før i `notater/`, som ikke er i git). Hva som er fulgt opp, står i [PRD §9](../_bmad-output/planning-artifacts/prds/prd-G81-eriksen-2026-10-29/prd.md) og endringsloggen.
> Gjelder: `docs/product-brief-your-next-adventure-en.md` (commit `65465e9`)
> Kilder: `docs/tilbakemelding-product-brief.md` (faglærer, 2026-10-06) og
> *Sensorveiledning IBE160 – Del 1 applikasjon og prosess* (høst 2026)
> Laget: 2026-10-19

---

## Del A – Endringer anbefalt i tilbakemeldingen

### Samlet vurdering
- **Godt utgangspunkt med justeringer.** Vanskelighetsgrad: **middels**. Gjennomførbart **med justert omfang**.
- Bra: Problemet er konkret og lett å kjenne seg igjen i, og «out of scope»-listen er tydelig.

### De tre viktigste endringene
1. **Bestem hvor turdataene kommer fra.** Ikke la KI-en finne på ruter og tidsestimater, fordi det er vanskelig å kontrollere og kan være farlig. Bruk en fast, kuratert turdatabase med 20–50 turer i ett område, eller åpne kartdata. KI-en tolker hva brukeren ønsker, og velger og forklarer turer fra databasen.
2. **Gjør suksesskriteriene testbare.** «Noticeably more accurate» og «test users rate as relevant» kan ikke måles. Skriv dem om til regler, for eksempel: *en bruker som har vurdert tre lette skogsturer som «for lett», får ikke foreslått en lett skogstur først.*
3. **Avgrens område og brukergruppe for v1.** Velg ett område (for eksempel Molde-regionen) og én primærbruker.

### Endringer del for del
| Del av briefen | Status | Hva som bør gjøres |
|---|---|---|
| Executive Summary | OK | – (men se B1) |
| The Problem | OK | – |
| The Solution | Juster | Legg til én setning om hvor turdataene kommer fra |
| What Makes This Different | OK | – |
| Who This Serves | Juster | Velg én primærbruker og ett område |
| Success Criteria | **Endre** | Gjør kriteriene for personalisering og relevans om til testbare regler |
| Scope | **Endre** | Legg inn turdatakilden og avgrens v1 geografisk |
| Vision | OK | Mer avansert «læring» kan flyttes hit |

### Andre forslag fra tilbakemeldingen
- [ ] **Personaliseringen er regelbasert i v1.** Brukerens egne vurderinger justerer for eksempel hvilken vanskelighetsgrad som foreslås, og brukeren får se hvorfor et forslag passer.
- [ ] **Testmodus for språkmodellen** med forhåndslagrede svar eller en regelbasert reserve, slik at sensor kan kjøre appen uten nøkler.
- [ ] **Testbruker med ferdig turhistorikk**, slik at sensor kan se personaliseringen.
- [ ] **Gratis tjenester uten nøkkel** for kart og vær (for eksempel Leaflet/OpenStreetMap og MET/Yr). *→ hører hjemme i arkitekturdokumentet*
- [ ] **Personvern:** Nevn kort at innlogging og turhistorikk er personopplysninger.
- [ ] **Mobilbruk:** Tenk på bruk ute på tur, selv om v1 er en nettside.
- [ ] **Repo:** `.env.example` for nøkler, og egne mapper for turdatabase og testdata. *→ hører hjemme i arkitekturdokumentet og README*
- [ ] **Prosess:** Legg inn originalen (norsk v1) i repoet, og oppdater briefen der, slik at historikken viser utviklingen.

### Neste steg ifølge tilbakemeldingen
1. Bestem datagrunnlag og område, og skriv det inn i **Solution** og **Scope**.
2. Skriv om suksesskriteriene til testbare regler, og lag en testbruker med eksempelhistorikk.
3. Velg språkmodell, kartbibliotek og værkilde i arkitekturen, og beskriv hvordan sensor kan kjøre appen uten nøkler.

---

## Del B – Endringer som sensorveiledningen tilsier

### Hvordan anbefalingene treffer kriteriene
| Anbefalt endring | Kriterium (vekt) | Hvorfor veiledningen støtter den |
|---|---|---|
| Kjent turdatabase | 2 Funksjonalitet (20 %), 3 Testing (15 %), 1 Prosess (30 %) | Gruppen skal kunne *kontrollere at KI-generert kode gjør det den skal*. Appen skal være stabil og tåle feil input. Valget er en *dokumentert beslutning med begrunnelse*. |
| Testbare suksesskriterier | 3 Testing (15 %), 2 Funksjonalitet (20 %) | Testene skal teste *meningsfull logikk*. Sensor tester kjerneflytene du har lovet. |
| Avgrens område og bruker | 2 Funksjonalitet (20 %), 4 Design (10 %) | Appen vurderes mot det du har lovet. Designvalg skal være *tilpasset målgruppen*. |
| Briefen oppdateres i repoet | 1 Prosess (30 %) | BMAD-dokumentene skal være *faktisk brukt og oppdatert, ikke bare generert én gang*. |
| Regelbasert personalisering | 2 (20 %), 3 (15 %) | Gir *ikke-trivielle regler* som kan testes. Prosjektet blir ikke for enkelt. |
| Testmodus og testbruker | 6 README (10 %) | *«Testdata eller testbrukere ved behov»*. Hvis appen ikke kan kjøres, begrenser det også kriterium 2. |
| Teknologi og repostruktur | 5 (10 %), 6 (10 %), 7 (5 %) | Riktig, men dette hører hjemme i arkitekturdokumentet og README, ikke i briefen. |
| Personvern | 3 (15 %) | *Bevissthet om sikkerhet*. Én setning i briefen er nok. |

### Ekstra endringer veiledningen tilsier (ikke nevnt i tilbakemeldingen)
- [ ] **B1. Endre ordene «lærer» og «blir smartere».** Executive Summary og Solution sier *learns* og *gets smarter*. Hvis personaliseringen er regelbasert, beskriver briefen noe annet enn koden. Det er et varseltegn i veiledningen: *«planleggingsdokumentene beskriver en annen app enn den som er levert»*. Endre også *«trust the suggestions without question»* i Vision.
- [ ] **B2. Feilhåndtering og tomtilstander.** Beskriv kort hva brukeren ser når ingen tur passer, når værdata mangler, eller når språkmodellen ikke svarer. *(Kriterium 3 og 4)*
- [ ] **B3. Mobil og universell utforming.** Én linje om at nettsiden skal fungere på mobil og følge grunnleggende krav til universell utforming (kontrast, tastatur, skjemaetiketter). *(Kriterium 4)*
- [ ] **B4. Behold testbrukerne som manuell testplan.** Ikke slett kriteriet om testbrukere. Gjør det om til en enkel manuell test, for eksempel at 3–5 personer prøver kjerneflyten, og legg de automatiske, regelbaserte kriteriene ved siden av. Veiledningen godtar *dokumenterte manuelle tester*. *(Kriterium 3)*
- [ ] **B5. Sørg for at endringene synes i historikken.** Små commits med beskrivende meldinger, og lagrede prompts eller KI-økter. *(Kriterium 1)*

### Varseltegn i veiledningen som er relevante nå
- Planleggingsdokumentene beskriver en annen app enn den som er levert. → Hold briefen oppdatert når planen endrer seg.
- Planleggingsdokumentene ser ut til å være laget én gang og ikke brukt videre. → Oppdater briefen synlig i repoet.
- Dokumentasjonen av KI-bruk er generell og kan ikke knyttes til konkrete endringer. → Lagre prompten som brukes til endringene.

---

## Del C – Rekkefølge og prioritet

**Arbeidsrekkefølge**
1. Commit den norske originalen (v1) uendret i repoet (kilde: `C:\IBE160\BMAD\.docs\product-brief-your-next-adventure-v1-no.md`).
2. Gjør endringene i små commits: datagrunnlag → testbare kriterier → avgrensning → ordbruk og tillegg (B1–B3).
3. Legg til en kort endringslogg i briefen, eller en egen beslutningsfil: hva som ble endret, og hvorfor.
4. Lagre prompten eller KI-økten som ble brukt.

**Prioritet etter vekt i sensorveiledningen**
1. Dokumentert oppdatering av briefen i repoet – kriterium 1 (30 %)
2. Kjent datagrunnlag og testbare kriterier – kriterium 2 og 3 (20 % + 15 %)
3. Avgrensning av område og primærbruker – kriterium 2 og 4
4. Små tillegg: ordbruk, feilhåndtering, mobil og universell utforming, personvern
5. Teknologi og repostruktur – venter til arkitekturdokumentet og README

### Åpne valg jeg må ta
- [ ] Hvilket område skal v1 dekke? (forslag: Molde-regionen)
- [ ] Hvem er primærbrukeren? (for eksempel nybegynner, erfaren turgåer eller tilreisende)
- [ ] Datakilde: egen kuratert liste eller åpne kartdata? Hvor mange turer?
- [ ] Hvilke regler skal personaliseringen ha i v1?
- [ ] Skal jeg jobbe i den norske eller den engelske versjonen av briefen?
