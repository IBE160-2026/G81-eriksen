"""Falsk MET-transport og lagrede svar, delt av tjeneste- og webtestene (AD-13, AR-15)."""

from pathlib import Path

import httpx2

FIXTURES = Path(__file__).resolve().parents[1] / "fixtures" / "met"
UA = "YourNextAdventure/0.1 https://github.com/IBE160-2026/G81-eriksen"
EXPIRES = "Tue, 01 Dec 2026 08:30:00 GMT"
LAST_MODIFIED = "Tue, 01 Dec 2026 06:00:00 GMT"


def les(navn: str) -> bytes:
    return (FIXTURES / navn).read_bytes()


def ok(navn="200_timeverdier.json", status=200, expires=EXPIRES, last_modified=LAST_MODIFIED):
    headers = {
        "Expires": expires,
        "Last-Modified": last_modified,
        "Content-Type": "application/json",
    }
    return httpx2.Response(status, content=les(navn), headers=headers)


class FalskMet:
    """Transport som teller kallene og svarer med de lagrede svarene i rekkefølge."""

    def __init__(self, *svar, under_kall=None):
        self.svar = list(svar)
        self.foresporsler: list[httpx2.Request] = []
        self.under_kall = under_kall

    @property
    def antall(self) -> int:
        return len(self.foresporsler)

    def __call__(self, foresporsel: httpx2.Request) -> httpx2.Response:
        self.foresporsler.append(foresporsel)
        if self.under_kall:
            self.under_kall()
        svar = self.svar.pop(0) if len(self.svar) > 1 else self.svar[0]
        if isinstance(svar, Exception):
            raise svar
        return svar

    def klient(self) -> httpx2.Client:
        return httpx2.Client(transport=httpx2.MockTransport(self))
