#!/usr/bin/env python3
"""Convert an amount of money between currencies using an external rates command."""
import os
import re
import signal
import subprocess
import sys
from typing import List, NoReturn, Tuple

CURRENCY = re.compile(r"[A-Z]{3}")
AMOUNT = re.compile(r"(0|[1-9][0-9]{0,11})(?:\.([0-9]{1,2}))?")
RATE = re.compile(r"(0|[1-9][0-9]{0,11})(?:\.([0-9]{1,6}))?\n?")


def usage(message: str) -> NoReturn:
    """Report a usage error on standard error and exit with status 2."""
    sys.stderr.write("convert: %s\n" % message)
    sys.stderr.write("usage: convert --from <CUR> --to <CUR> <AMOUNT>\n")
    sys.exit(2)


def parse_args(argv: List[str]) -> Tuple[str, str, str]:
    """Return (from, to, amount) from the arguments, or exit on a usage error."""
    if len(argv) != 5 or argv[0] != "--from" or argv[2] != "--to":
        usage("wrong arguments")
    src, dst, amount = argv[1], argv[3], argv[4]
    if not CURRENCY.fullmatch(src) or not CURRENCY.fullmatch(dst):
        usage("bad currency")
    if not AMOUNT.fullmatch(amount):
        usage("bad amount")
    return src, dst, amount


def scaled(text: str, digits: int) -> int:
    """Return the number in text as an integer scaled by 10**digits."""
    whole, _, frac = text.partition(".")
    return int(whole + frac.ljust(digits, "0"))


class NoRate(Exception):
    """The rates command gave no rate; the message says why."""


def start(command: str, src: str, dst: str) -> "subprocess.Popen[bytes]":
    """Start the rates command, or raise NoRate if it cannot be started."""
    try:
        return subprocess.Popen(
            [command, src, dst],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
    except (OSError, ValueError) as err:
        raise NoRate("the rates command could not start: %s" % err)


def stop(proc: "subprocess.Popen[bytes]") -> None:
    """Kill the rates command and its process group, and reap it."""
    try:
        os.killpg(proc.pid, signal.SIGKILL)
    except OSError:
        proc.kill()
    proc.wait()
    proc.stdout.close()


def collect(proc: "subprocess.Popen[bytes]") -> bytes:
    """Return the output of the rates command, or raise NoRate on failure or timeout."""
    try:
        out, _ = proc.communicate(timeout=5)
    except subprocess.TimeoutExpired:
        stop(proc)
        raise NoRate("the rates command took too long (over 5 seconds)")
    if proc.returncode != 0:
        raise NoRate("the rates command failed with exit status %d" % proc.returncode)
    return out


def check_rate(out: bytes) -> str:
    """Return the rate text in out, or raise NoRate if it is not a rate."""
    try:
        text = out.decode("ascii")
    except UnicodeDecodeError:
        text = None
    if text is None or not RATE.fullmatch(text):
        raise NoRate("the rates command printed something that is not a rate")
    return text.rstrip("\n")


def fetch_rate(command: str, src: str, dst: str) -> str:
    """Run the rates command and return its rate text, or raise NoRate."""
    return check_rate(collect(start(command, src, dst)))


def main() -> None:
    """Run the program."""
    src, dst, amount = parse_args(sys.argv[1:])
    if src == dst:
        product = scaled(amount, 2)
        scale = 1
    else:
        command = os.environ.get("RATES_CMD", "")
        if not command:
            usage("RATES_CMD is not set")
        try:
            rate = fetch_rate(command, src, dst)
        except NoRate as err:
            sys.stderr.write("convert: %s\n" % err)
            print('{"error": "RATE_UNAVAILABLE"}')
            sys.exit(1)
        product = scaled(amount, 2) * scaled(rate, 6)
        scale = 10**6
    cents = (2 * product + scale) // (2 * scale)
    print('{"amount": "%d.%02d", "currency": "%s"}' % (cents // 100, cents % 100, dst))


if __name__ == "__main__":
    main()
