"""Black-box checks for the WordChecker stdin/stdout protocol."""

import os
import subprocess
import tempfile
import unittest
from collections import Counter
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def score(secret, guess):
    """Reserve exact matches before spending the remaining letter counts."""
    left = Counter(s for s, g in zip(secret, guess) if s != g)
    marks = []
    for s, g in zip(secret, guess):
        if s == g:
            marks.append("+")
        elif left[g]:
            marks.append("|")
            left[g] -= 1
        else:
            marks.append("/")
    return "".join(marks)


class WordCheckerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        tmp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(tmp.cleanup)
        cls.binary = Path(tmp.name) / "wordchecker"
        subprocess.run(
            [os.environ.get("CC", "cc"), "-std=gnu11", "-fsigned-char", "-O2",
             str(ROOT / "progetto.c"), "-o", str(cls.binary)],
            check=True,
        )

    def check_session(self, inputs, expected):
        result = subprocess.run(
            [str(self.binary)], input=inputs, text=True, capture_output=True,
            check=True, timeout=5,
        )
        self.assertEqual(result.stdout, "\n".join(expected) + "\n")

    def test_example(self):
        self.check_session(
            (ROOT / "examples/session.in").read_text(),
            ["+|/|/", "3", "ample", "angle", "apple", "/|+++", "1", "ok"],
        )

    def test_insertions_and_round_reset(self):
        # Only two of the three additions fit the clues. All persist next round.
        self.check_session(
            "3\ncat\nbat\ndog\n+nuova_partita\ncat\n2\nbat\n"
            "+inserisci_inizio\nmat\nhat\nfig\n+inserisci_fine\n"
            "+stampa_filtrate\nyak\ndog\n"
            "+inserisci_inizio\nrat\n+inserisci_fine\n"
            "+nuova_partita\nfig\n2\n+stampa_filtrate\nbat\nfig\n",
            ["/++", "1", "cat", "hat", "mat", "not_exists", "///", "3", "ko",
             "bat", "cat", "dog", "fig", "hat", "mat", "rat", "///", "2", "ok"],
        )

    def test_ascii_order_and_case(self):
        self.check_session(
            "3\nZ_A\n_AZ\n-Az\nA1_\na_A\n1Az\n"
            "+nuova_partita\nA1_\n2\n+stampa_filtrate\n1Az\nA1_\n",
            ["-Az", "1Az", "A1_", "Z_A", "_AZ", "a_A", "||/", "1", "ok"],
        )

    def test_all_three_letter_pairs_over_abc(self):
        words = ["".join(w) for w in product("abc", repeat=3)]
        for secret in words:
            with self.subTest(secret=secret):
                inputs = ["3", *words]
                expected = []
                for guess in words:
                    inputs.extend(["+nuova_partita", secret, "2", guess])
                    if guess != secret:
                        clue = score(secret, guess)
                        # The reference implementation replays the guess against
                        # every word, independently of the C candidate filter.
                        matches = [w for w in words if score(w, guess) == clue]
                        inputs.extend(["+stampa_filtrate", secret])
                        expected.extend([clue, str(len(matches)), *matches])
                    expected.append("ok")
                self.check_session("\n".join(inputs) + "\n", expected)


if __name__ == "__main__":
    unittest.main()
