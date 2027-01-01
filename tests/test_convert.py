"""Basic tests for out/bin/convert (run `sh build.sh` first)."""
import os
import subprocess
import tempfile
import unittest

BIN = os.path.join(os.path.dirname(__file__), "..", "out", "bin", "convert")


def run(args, rate=None):
    """Run convert with a rates command printing rate; return (status, stdout)."""
    env = dict(os.environ)
    env.pop("RATES_CMD", None)
    if rate is not None:
        d = tempfile.mkdtemp()
        path = os.path.join(d, "rates")
        with open(path, "w") as f:
            f.write("#!/bin/sh\nprintf '%s'\n" % rate)
        os.chmod(path, 0o755)
        env["RATES_CMD"] = path
    p = subprocess.run([BIN] + args, env=env, capture_output=True, text=True)
    return p.returncode, p.stdout


class ConvertTest(unittest.TestCase):
    """Checks of the main behaviours."""

    def test_round_half_up(self):
        self.assertEqual(run(["--from", "USD", "--to", "EUR", "1"], "0.125")[1],
                         '{"amount": "0.13", "currency": "EUR"}\n')

    def test_same_currency(self):
        self.assertEqual(run(["--from", "USD", "--to", "USD", "5"])[0], 0)

    def test_bad_rate(self):
        self.assertEqual(run(["--from", "USD", "--to", "EUR", "1"], "01.5")[0], 1)

    def test_usage(self):
        self.assertEqual(run(["--from", "USD", "--to", "EUR", "01"], "1")[0], 2)


if __name__ == "__main__":
    unittest.main()
