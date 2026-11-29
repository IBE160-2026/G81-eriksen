"""Fritekstønsket i søket: rensing og lengde (FR-4, NFR-8).

Nettleseren sender linjeskift som `\r\n`, og tellingen i `forbedring.js` bruker kodepunkter, så
serveren renser teksten og teller på samme måte: 200 tegn i nettleseren er 200 tegn her.
"""

MAKS_ONSKE = 200


def rens_onske(tekst: str) -> str:  # FR-4
    """`\\r\\n` og `\\r` blir `\\n`, og mellomrom og linjeskift først og sist fjernes.

    Et ønske med bare mellomrom blir en tom tekst.
    """
    return tekst.replace("\r\n", "\n").replace("\r", "\n").strip()


def lengde_onske(tekst: str) -> int:  # FR-4
    """Antall tegn (kodepunkter) i det rensede ønsket. Et emoji er ett tegn."""
    return len(rens_onske(tekst))
