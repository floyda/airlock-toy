"""Tests for convert; run with `sh build.sh && python3 -m unittest discover tests`."""
import os
import subprocess
import tempfile
import unittest

BIN = os.path.join(os.path.dirname(__file__), "..", "out", "bin", "convert")


def run(args, rate_output=None, status=0):
    """Run convert with a fake rates command printing rate_output; return the result."""
    env = dict(os.environ)
    env.pop("RATES_CMD", None)
    with tempfile.TemporaryDirectory() as tmp:
        if rate_output is not None:
            path = os.path.join(tmp, "rates")
            with open(path, "w") as f:
                f.write("#!/bin/sh\nprintf '%s' '" + rate_output + "'\nexit " + str(status) + "\n")
            os.chmod(path, 0o755)
            env["RATES_CMD"] = path
        return subprocess.run([BIN] + args, env=env, capture_output=True, text=True)


class ConvertTest(unittest.TestCase):
    """Behaviour from the specification."""

    def test_rounding_half_up(self):
        """A value exactly halfway rounds up."""
        r = run(["--from", "USD", "--to", "EUR", "1"], "0.125")
        self.assertEqual(r.stdout, '{"amount": "0.13", "currency": "EUR"}\n')

    def test_same_currency(self):
        """The same currency needs no rates command."""
        r = run(["--from", "USD", "--to", "USD", "5"])
        self.assertEqual(r.stdout, '{"amount": "5.00", "currency": "USD"}\n')

    def test_bad_rate(self):
        """A rate with two trailing newlines is no rate."""
        r = run(["--from", "USD", "--to", "EUR", "1"], "1.5\n\n")
        self.assertEqual((r.returncode, r.stdout), (1, '{"error": "RATE_UNAVAILABLE"}\n'))

    def test_usage(self):
        """A bad amount is a usage error."""
        r = run(["--from", "USD", "--to", "EUR", "01"], "1")
        self.assertEqual((r.returncode, r.stdout), (2, ""))


if __name__ == "__main__":
    unittest.main()
