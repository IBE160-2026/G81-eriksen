# README i rent miljø (story 6.8 del 2, NFR-1)

Mål: appen installeres og startes etter README på under 20 minutter, uten ekte nøkler (NFR-1, AR-20).

## Windows 11, fersk klone (28.11.2026)

Testet slik: `git clone https://github.com/IBE160-2026/G81-eriksen.git` (commit 615ed8b) i en tom mappe, Python 3.14.7, og så bare kommandoene i README-delen «Windows». Ingen `.env` annet enn `copy .env.example .env`, ingen nøkler. Det kan hende pip hentet pakker fra en varm hurtigbuffer, så tidene er en nedre grense.

| Steg | Tid |
|---|---|
| `git clone` | 3 s |
| `python -m venv venv` | 7 s |
| `pip install -r requirements.txt` | 27 s |
| `migrate` | 2 s |
| `lastinn` (24 turer, 9 startpunkter, testbruker med 5 registreringer) | 1 s |
| Sum til appen kan startes | ca. 40 s |
| `pip install -r requirements-dev.txt` + `manage.py test` (855 tester, OK) + `ruff check` + `ruff format --check` | ca. 2 min |

`runserver`: `/`, `/logg-inn/`, `/static/kart.js` og `/static/css/side.css` ga 200, og tittelen er «Finn tur – Your Next Adventure». Innlogging og kjerneflyt i nettleser er ikke gjentatt her (dekket av brukertest og 6.6).

Resultat: bestått, langt under 20 minutter.

## Linux (Ubuntu 26.04 i WSL, Python 3.14.4)

`python3 -m venv venv` stoppet: «ensurepip is not available … apt install python3.14-venv». På Debian og Ubuntu må `python3-venv` være installert. Det er et avvik: README nevner det ikke. Rettet i README (merknad under «macOS og Linux»). Resten av løpet er ikke kjørt på Linux, fordi installasjon krever `sudo`.

## macOS og Ubuntu på rene maskiner i GitHub Actions (2026-12-04)

Fordi det var vanskelig å låne en Mac, ble README-stegene for «macOS og Linux» kjørt på rene maskiner i GitHub Actions: arbeidsflyten [`.github/workflows/readme-test.yml`](../.github/workflows/readme-test.yml), kjøring [47295031240](https://github.com/IBE160-2026/G81-eriksen/actions/runs/47295031240) på commit `c1d5457`. Hver maskin starter helt tom: ny klone, ingen `venv`, ingen `.env` og ingen database. Stegene er de samme som i README, i samme rekkefølge, og hvert steg er målt. Ingen nøkler eller hemmeligheter er brukt.

| | macOS | Ubuntu |
|---|---|---|
| Operativsystem | macOS 26.7.2 (bygg 25G332) | Ubuntu 26.04.1 LTS |
| Python | 3.14.10 | 3.14.10 |
| `python3 -m venv venv` | 4 s | 4 s |
| `pip install -r requirements.txt` | 11 s | 6 s |
| `cp .env.example .env` | 0 s | 0 s |
| `python manage.py migrate` | 2 s | 1 s |
| `python manage.py lastinn` (24 turer, testbruker med 5 registreringer) | 1 s | 1 s |
| **Sum til appen kan startes** | **18 s** | **12 s** |
| `runserver`: `/`, `/logg-inn/`, `/static/kart.js`, `/static/css/side.css` | 200, 200, 200, 200 | 200, 200, 200, 200 |
| Tittel på `/` | «Finn tur – Your Next Adventure» | «Finn tur – Your Next Adventure» |
| `pip install -r requirements-dev.txt` + `manage.py test` (1207 tester) | bestått | bestått |
| `ruff check .` og `ruff format --check .` | bestått | bestått |

Resultat: bestått på begge, langt under 20 minutter (NFR-1). Ingen avvik i README ble funnet.

**Hva dette ikke dekker:**

- **Ingen person fulgte README.** Stegene er skrevet inn som kommandoer og kjørt slik README sier, så formuleringene i README er ikke testet som tekst. Det som testes, er at kommandoene virker på en ren maskin.
- **Python er ikke «fra bunnen».** Maskinen får Python via `actions/setup-python` (3.14.10), og `git` og `curl` fantes fra før. README krever bare at Python finnes. Den manglende `python3-venv` på Debian og Ubuntu (se WSL-løpet over) vises derfor ikke her, siden Python fra `setup-python` har `ensurepip`.
- **Ingen nettleser.** Sidene er sjekket med `curl` (statuskode og tittel). Kjerneflyten i Safari og skjermleseren VoiceOver er ikke testet. Den hører til Mac-testen i [mac-test-howto.md](mac-test-howto.md) og [mac-test-resultat.md](mac-test-resultat.md), og gjenstår.
- **Node finnes på begge maskinene**, så JavaScript-testen i `tests/js/` ble kjørt som del av de 1207 testene. Uten Node hoppes den over.

## Ikke gjort (gjenstår i 6.8 del 2)

- Kjerneflyten i Safari på macOS og med VoiceOver (README-stegene er nå kjørt på en ren macOS, se over).
- «Rent» betyr her en ny klone på en tom maskin der Python og git finnes, ikke en maskin uten noe installert, og ikke en person som følger teksten.
