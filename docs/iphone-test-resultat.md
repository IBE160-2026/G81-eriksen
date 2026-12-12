# Resultat: test på iPhone (Safari og VoiceOver)

Fremgangsmåte: [iphone-test-howto.md](iphone-test-howto.md). Testplan: [uu-og-mobil-testplan.md](uu-og-mobil-testplan.md).

| Felt | Verdi |
|---|---|
| Testet av | Hannah Eriksen |
| Dato | Meldt 12.12.2026 |
| iPhone-modell | iPhone 17 |
| iOS-versjon | 27.2 |
| Side som testes | `https://your-next-adventure.vercel.app/` |

## Oppsummering per test

| Test | Resultat (ingen funn / funn) | Merknad |
|---|---|---|
| A: Vanlig bruk i Safari | Ingen funn | |
| B: Berøring og kart | Ingen funn | |
| C: Retning, tekststørrelse og mørk modus | Ingen funn i appen | iOS-innstillingen for tekststørrelse endrer ikke teksten på nettsiden. Det er normalt for nettsider i Safari (appen bruker px-størrelser og ikke «Dynamisk skrift»). Forstørring med **aA** i adressefeltet (opptil 200 %) og knip-zoom ser bra ut. Liggende retning og mørkt utseende: ingen funn |
| D: VoiceOver | Ingen funn | Meldt av Hannah 12.12.2026. Ingen avvikende opplesing er notert |

## Funn

| Test (A–D) | Side | Hva skjedde | Forventet | Skjermbilde |
|---|---|---|---|---|
| – | – | Ingen funn i A–C | – | – |

## VoiceOver, ordrett opplesing av det som avviker

| Side | Element | VoiceOver sa | Burde sagt |
|---|---|---|---|
| | | | |

## Ikke testet

Safari på macOS, VoiceOver på macOS og tastaturnavigasjon i Safari er ikke testet (mangler Mac). Se `mac-test-howto.md` hvis noen får tilgang senere.
