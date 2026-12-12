# iPhone-test og siste axe-runde

## 2026-12-12 kl. 19:26 — Hannah Eriksen

### Oppgave
Fullføre sluttkontrollen før fristen 15. desember: føre Hannahs iPhone-test, rydde Neon og Vercel, og kjøre siste test- og axe-runde på sluttcommit (inkludert sidevelgeren i Historikk og de tilstandene som ikke var dekket første gang).

### Plan
- iPhone-test: Hannah tar den selv etter `docs/iphone-test-howto.md`, og jeg fører resultatet i `iphone-test-resultat.md`, nettlesermatrisen, UU-resultatet og statusnotatene i `epics.md` (6.6 og 6.8).
- Neon: «Clean up branches» via Vercel Storage › Open in Neon, så redeploy av preview som feilet.
- Axe: axe-core 4.10.2 med Playwright mot den publiserte siden (CSP slått av i testnettleseren), sidevelgeren lokalt mot en midlertidig database utenfor repoet, så tastatur, testsuite og ruff.

### Resultat
- **#153:** iPhone 17, iOS 27.2, A–D uten funn (vanlig bruk, berøring og kart, tekststørrelse, VoiceOver). iOS-tekststørrelsen påvirker ikke nettsider (forventet); aA og zoom opptil 200 % ser bra ut. Safari iOS-raden i nettlesermatrisen er fylt ut med merknad om at de ni stegene ikke er kjørt etter listen. Statusnotatene i `epics.md` oppdatert.
- **Neon** ryddet (9 preview-grener, bare `main` igjen), preview for #153 redeployet Ready. Direkte Neon-URL krever egen innlogging; gå via Vercel Storage.
- **#154:** siste runde. axe: 30 kombinasjoner (lys 1280 og 360, mørk 1280), sidevelgeren lokalt (12), mørk 360 og tilstandspanelene (21), alle 0 brudd. Tastatur og kartprikker (automatisk): alle elementer nås med synlig fokusring, alle 9 prikker velger startpunkt med Enter, «Nytt forslag» flytter fokus til ny h1. 1207 tester OK, ruff rent. Fargekontrast står som «incomplete» på Søk (kartet), som tidligere.
- Feil jeg gjorde: en tom `python -I -` startet en interaktiv sesjon i bakgrunnen (stoppet umiddelbart, ingen skade). Første axe-forsøk feilet fordi appens CSP blokkerte skriptet; løst med `bypassCSP` i testnettleseren, uten endring på serveren. Jeg skrev først at den lokale databasen var slettet før jeg hadde slettet den; den ble slettet rett etterpå.

### Åpne punkter
- KI-testen med nøkkel (`docs/ki-testplan.md`): Hannah kjører den, nøkkelen aldri i chat.
- Hannah leser refleksjonsrapporten én gang til før innlevering (frist 15. desember).
- Ikke testet (krever utstyr): NVDA på PC, TalkBack og Chrome på Android, Safari og VoiceOver på macOS, test med fysisk tastatur, Lighthouse.
- De ni stegene i nettlesermatrisen er ikke kjørt i Safari iOS etter listen.
