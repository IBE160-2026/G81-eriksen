# Refleksjonsrapporten ferdig

## 2026-12-08 kl. 10:35 — Hannah Eriksen

### Oppgave
Fullføre refleksjonsrapporten (`docs/refleksjonsrapport.md`) fra 5.3 og ut, med Hannahs egne svar, før fristen 15. desember. Regelen var at jeg aldri skriver meninger i hennes navn: hun svarer, jeg formulerer i jeg-form og beholder innhold og stemme.

### Plan
- Ny gren per del fra `main`, 2–4 spørsmål om gangen, commit lokalt, så push og PR når hun ber om det (hun merger selv).
- Fakta (tall, kilder) hentes fra git og loggene; vurderinger kommer bare fra Hannah.
- Ordrette prompter til vedlegget hentes ut av de lagrede øktene (`~/.claude/projects/C--IBE160/*.jsonl`) med en subagent, og hvert sitat kontrolleres mot kildefilen før Hannah velger.

### Resultat
- **#148:** kapittel 5.3–5.5 (læring, arbeidsmarked med karriere, datasikkerhet). `.env`-punktet ble skrevet som KI sitt eget utsagn («ikke lest eller logget»), uten at det kan kontrolleres. Raden om fritekstadvarselen ble presisert på Hannahs ønske.
- **#149:** del 6 (kodekvalitet, standarder, fremtid). Hannah kunne ikke svare på om KI-kode er lettere å feilsøke enn egen kode, og teksten sier det.
- **#150:** 7.1–7.3.
- **#151:** 7.4 (Hannahs egen tekst, ordrett), 4.1, 3.2 og 3.3, student-ID og e-post, utkastnotatet fjernet, vedlegget med åtte utvalgte ordrette prompter (fra 622 meldinger i 34 økter, 5. november–8. desember; september/oktober er ikke bevart), del 2 kortet ned og tallene oppdatert (575 commits, 150 PR-er, 1207 tester, 79 logger), `bmad-retrospective` nevnt (ikke brukt) med tillegg i 7.2, dato 08.12.2026 og ordantall (ca. 5 220 uten vedlegg, ca. 5 810 med). Ingen plassholdere igjen.
- **Prompt-uttrekk:** `notater/hannahs-prompter.md` (gitignorert, 63 kB) laget av en subagent; ingen hemmeligheter funnet. Ikke i repoet.
- Feil jeg gjorde: i en oppsummering sa jeg at alle `[DIN REFLEKSJON]` var tatt, men 3.2 og 3.3 var oversett (rettet etter at jeg søkte i hele filen). Jeg sa også at den eldste lagrede økten var 6. november; den eldste er 5. november.

### Åpne punkter
- Rapporten er ca. 220 ord over malens 5 000 uten vedlegg. Kan kuttes i del 2 hvis Hannah vil under grensen.
- Hannah tar iPhone-testen (`docs/iphone-test-howto.md`); resultatet føres i `docs/iphone-test-resultat.md`, `docs/nettlesermatrise.md`, `docs/uu-og-mobil-resultat.md` og statusnotatene i 6.6 og 6.8 i `epics.md`.
- KI-testen med nøkkel (`docs/ki-testplan.md`) og siste axe-runde på sluttcommit gjenstår.
- Hannah må selv sjekke rapporten én gang til før innlevering (særlig at e-post og student-ID er riktig og at hun er fornøyd med formuleringene).
