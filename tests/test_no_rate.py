"""Tests that convert says on standard error why no rate is available."""
import os
import subprocess
import tempfile
import unittest

CONVERT = os.path.join(os.path.dirname(__file__), "..", "out", "bin", "convert")


def run_with(script: str) -> "subprocess.CompletedProcess[str]":
    """Run convert with a rates command made from the shell script text."""
    with tempfile.TemporaryDirectory() as tmp:
        path = os.path.join(tmp, "rates")
        with open(path, "w") as f:
            f.write("#!/bin/sh\n" + script + "\n")
        os.chmod(path, 0o755)
        return run_path(path)


def run_path(path: str) -> "subprocess.CompletedProcess[str]":
    """Run convert with RATES_CMD set to path."""
    env = dict(os.environ, RATES_CMD=path)
    return subprocess.run(
        [CONVERT, "--from", "USD", "--to", "EUR", "10"],
        env=env, capture_output=True, text=True, timeout=30,
    )


class NoRateReason(unittest.TestCase):
    """Each reason for no rate gives one line on standard error."""

    def check(self, result: "subprocess.CompletedProcess[str]", words: str) -> None:
        """Check stdout, status and the single stderr line."""
        self.assertEqual(result.stdout, '{"error": "RATE_UNAVAILABLE"}\n')
        self.assertEqual(result.returncode, 1)
        self.assertEqual(len(result.stderr.splitlines()), 1)
        self.assertIn(words, result.stderr)

    def test_cannot_start(self) -> None:
        """A missing rates command could not start."""
        self.check(run_path("/nonexistent/rates"), "could not start")

    def test_failed(self) -> None:
        """A non-zero exit status is a failure."""
        self.check(run_with("echo 1.5; exit 3"), "failed")

    def test_too_slow(self) -> None:
        """A command still running after 5 seconds took too long."""
        self.check(run_with("sleep 20"), "took too long")

    def test_not_a_rate(self) -> None:
        """Output that is not a rate is reported."""
        self.check(run_with("echo abc"), "not a rate")


if __name__ == "__main__":
    unittest.main()
