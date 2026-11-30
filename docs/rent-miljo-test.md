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
| `lastinn` (18 turer, 7 startpunkter, testbruker med 5 registreringer) | 1 s |
| Sum til appen kan startes | ca. 40 s |
| `pip install -r requirements-dev.txt` + `manage.py test` (855 tester, OK) + `ruff check` + `ruff format --check` | ca. 2 min |

`runserver`: `/`, `/logg-inn/`, `/static/kart.js` og `/static/css/side.css` ga 200, og tittelen er «Finn tur – Your Next Adventure». Innlogging og kjerneflyt i nettleser er ikke gjentatt her (dekket av brukertest og 6.6).

Resultat: bestått, langt under 20 minutter.

## Linux (Ubuntu 26.04 i WSL, Python 3.14.4)

`python3 -m venv venv` stoppet: «ensurepip is not available … apt install python3.14-venv». På Debian og Ubuntu må `python3-venv` være installert. Det er et avvik: README nevner det ikke. Rettet i README (merknad under «macOS og Linux»). Resten av løpet er ikke kjørt på Linux, fordi installasjon krever `sudo`.

## Ikke gjort (gjenstår i 6.8 del 2)

- Full kjøring på macOS eller Linux (README krever to operativsystemer, og Windows er det ene). Må gjøres av Hannah eller en annen på en maskin uten utviklingsmiljø.
- «Rent» her betyr ny mappe og ny venv på en maskin der Python og git allerede finnes, ikke en nyinstallert maskin.
