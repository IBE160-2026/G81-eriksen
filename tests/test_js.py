"""Kjører JavaScript-testene i `tests/js/` med Node (AR-18, FR-4).

Repoet har ingen `package.json` og ingen JS-avhengigheter, så testene bruker Node sin
innebygde testkjører (`node --test`). Finnes ikke Node, hoppes testen over, og de samme
tilfellene er likevel sjekket mot Python i `tests/domene/test_onske.py`.
"""

import shutil
import subprocess
import unittest
from pathlib import Path

ROT = Path(__file__).resolve().parents[1]
NODE = shutil.which("node")


@unittest.skipUnless(NODE, "Node finnes ikke, så JavaScript-testene hoppes over")
class JavaScriptTest(unittest.TestCase):
    def test_tegntelleren_i_forbedring_js(self):  # FR-4, AR-18
        resultat = subprocess.run(
            [NODE, "--test", "tests/js/forbedring.test.cjs"],
            cwd=ROT,
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=60,
        )
        self.assertEqual(resultat.returncode, 0, resultat.stdout + resultat.stderr)
