"""Tests for the usage error messages of convert."""
import os
import subprocess
import sys
import unittest
from typing import Optional

PROGRAM = os.path.join(os.path.dirname(__file__), "..", "src", "convert.py")


def run(args: list[str], rates: Optional[str] = None) -> subprocess.CompletedProcess[str]:
    """Run convert with args and return the completed process."""
    env = {k: v for k, v in os.environ.items() if k != "RATES_CMD"}
    if rates is not None:
        env["RATES_CMD"] = rates
    return subprocess.run(
        [sys.executable, PROGRAM] + args, capture_output=True, text=True, env=env
    )


class UsageMessages(unittest.TestCase):
    """Each usage error names the wrong argument and what was expected."""

    def check(self, args: list[str], *words: str, rates: Optional[str] = None) -> None:
        """Assert a usage error whose message contains every word."""
        proc = run(args, rates)
        self.assertEqual(proc.returncode, 2)
        self.assertEqual(proc.stdout, "")
        for word in words:
            self.assertIn(word, proc.stderr)

    def test_too_few(self) -> None:
        """A missing argument is reported with the expected count."""
        self.check(["--from", "USD"], "expected 5 arguments", "got 2")

    def test_no_arguments(self) -> None:
        """No arguments at all is reported."""
        self.check([], "expected 5 arguments", "got 0")

    def test_first_flag(self) -> None:
        """A wrong first flag is named."""
        self.check(["--to", "USD", "--from", "EUR", "1"], "argument 1", "--to", "expected --from")

    def test_second_flag(self) -> None:
        """A wrong second flag is named."""
        self.check(["--from", "USD", "--into", "EUR", "1"], "argument 3", "--into", "expected --to")

    def test_bad_from(self) -> None:
        """A bad --from currency is named."""
        self.check(["--from", "usd", "--to", "EUR", "1"], "--from", "'usd'", "three capital letters")

    def test_bad_to(self) -> None:
        """A bad --to currency is named."""
        self.check(["--from", "USD", "--to", "EURO", "1"], "--to", "'EURO'", "three capital letters")

    def test_bad_amount(self) -> None:
        """A bad amount is named."""
        self.check(["--from", "USD", "--to", "EUR", "1.234"], "AMOUNT", "'1.234'", "1 or 2 digits")

    def test_rates_cmd_unset(self) -> None:
        """A missing RATES_CMD is named."""
        self.check(["--from", "USD", "--to", "EUR", "1"], "RATES_CMD", "not set")


if __name__ == "__main__":
    unittest.main()
