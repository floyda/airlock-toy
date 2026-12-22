"""Tests for convert; run with `sh build.sh && python3 -m unittest discover tests`."""
import os
import stat
import subprocess
import tempfile
import unittest

BIN = os.path.join(os.path.dirname(__file__), "..", "out", "bin", "convert")


def run(args, script=None):
    """Run convert with an optional rates script body; return the result."""
    env = dict(os.environ)
    env.pop("RATES_CMD", None)
    with tempfile.TemporaryDirectory() as tmp:
        if script is not None:
            path = os.path.join(tmp, "rates")
            with open(path, "w") as f:
                f.write("#!/bin/sh\n" + script + "\n")
            os.chmod(path, stat.S_IRWXU)
            env["RATES_CMD"] = path
        return subprocess.run([BIN] + args, env=env, capture_output=True, text=True)


class ConvertTest(unittest.TestCase):
    """Behaviour from the acceptance criteria."""

    def test_rounding_half_up(self):
        """Exact halves round up."""
        r = run(["--from", "USD", "--to", "EUR", "1"], "echo 0.125")
        self.assertEqual(r.stdout, '{"amount": "0.13", "currency": "EUR"}\n')

    def test_same_currency(self):
        """Same currency skips the rates command."""
        r = run(["--from", "USD", "--to", "USD", "5"])
        self.assertEqual(r.stdout, '{"amount": "5.00", "currency": "USD"}\n')

    def test_usage_error(self):
        """A bad amount exits 2 with nothing on stdout."""
        r = run(["--from", "USD", "--to", "EUR", "01"], "echo 1")
        self.assertEqual((r.returncode, r.stdout), (2, ""))

    def test_bad_rate(self):
        """A malformed rate is unavailable."""
        r = run(["--from", "USD", "--to", "EUR", "1"], "echo 01.5")
        self.assertEqual((r.returncode, r.stdout), (1, '{"error": "RATE_UNAVAILABLE"}\n'))


if __name__ == "__main__":
    unittest.main()
