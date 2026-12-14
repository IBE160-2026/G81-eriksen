# README, beskyttelse og rapport

## 2026-12-14 kl. 17:16 — Hannah Eriksen

### Oppgave
Siste dag før fristen: rydde Neon, gjøre README klar for sensor (KI-nøkkel og tilgang), beskytte produksjonssiden med Vercel-innlogging og en delelenke, og gjøre refleksjonsrapporten ferdig (KI-testen, språk, tall og lengde ned mot 5 000 ord).

### Plan
- Hannah godkjente hver tekst og hvert kutt før commit; push og PR bare på hennes forespørsel.
- Rapportendringer på egne grener, og VS Code-fanen lukket mens jeg redigerte.

### Resultat
- **Neon** ryddet (7 preview-grener slettet, bare `main` igjen).
- **#159:** sesjonslogg 918 (KI-testen).
- **#160:** README forklarer hvor KI-nøkkelen lages, omstart etter `.env`, modellen `claude-haiku-5-5`, grensen på 20 kall per time (inkognitovinduer deler økt), og at KI-testen er kjørt.
- **Beskyttelse:** Vercel Authentication endret fra `all_except_custom_domains` til `all` (Vercel-innstilling, ikke kode). Delelenke («Anyone with the link») laget av Hannah, fordi Share-dialogen hang i Chrome-automatiseringen. **#161:** lenken i README linje 3. Kontrollert med curl uten innlogging: uten lenke 302 til Vercel-innlogging, med lenke 200 «Finn tur» og andre sider etterpå; virker også etter ny produksjonsutrulling.
- **#162:** rapporten fikk punkt om KI-testen i 3.3 (Hannahs svar), 22 kolon midt i setninger byttet, gjenglemt merknad i 5.2 fjernet, kutt K1–K11.
- **#163:** tall oppdatert per 14.12 (629 av 635 commits, 162 PR-er, 83 logger, 1209 tester), Hannahs egne endringer, etiketter som ikke står i emnets mal fjernet, «Belegg:» fjernet og setningene gjort hele. Ordantall ca. 5 000 (ca. 5 600 med vedlegg).
- **Hendelse:** en VS Code-fane med gammel versjon av rapporten ble lagret over tre av mine commits. Oppdaget før commit; Hannahs ene endring ble beholdt og mine endringer hentet tilbake (4953c03). Ingenting gikk tapt.

### Åpne punkter
- Hannah leser rapporten en siste gang før innlevering 15. desember.
- Delelenken i README gjør siden åpen for alle som leser det offentlige repoet; trekkes lenken tilbake i Vercel, må README oppdateres.
