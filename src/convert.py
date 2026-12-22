#!/usr/bin/env python3
"""Convert an amount of money between currencies using an external rates command."""
import os
import re
import signal
import subprocess
import sys
from typing import NoReturn, Optional

CURRENCY = re.compile(r"[A-Z]{3}")
AMOUNT = re.compile(r"(0|[1-9][0-9]{0,11})(?:\.([0-9]{1,2}))?")
RATE = re.compile(r"(0|[1-9][0-9]{0,11})(?:\.([0-9]{1,6}))?\n?")


def usage(message: str) -> NoReturn:
    """Report a usage error on standard error and exit with status 2."""
    sys.stderr.write("convert: %s\n" % message)
    sys.stderr.write("usage: convert --from <CUR> --to <CUR> <AMOUNT>\n")
    sys.exit(2)


def check_shape(argv: list[str]) -> None:
    """Exit with a usage error unless the flags and operand are in place."""
    if len(argv) != 5:
        usage("expected 5 arguments (--from <CUR> --to <CUR> <AMOUNT>), got %d" % len(argv))
    if argv[0] != "--from":
        usage("argument 1 is %r, expected --from" % argv[0])
    if argv[2] != "--to":
        usage("argument 3 is %r, expected --to" % argv[2])


def check_currency(flag: str, value: str) -> None:
    """Exit with a usage error unless value is a currency."""
    if not CURRENCY.fullmatch(value):
        usage("%s currency %r is bad, expected exactly three capital letters A-Z" % (flag, value))


def check_amount(value: str) -> None:
    """Exit with a usage error unless value is an amount."""
    if not AMOUNT.fullmatch(value):
        usage(
            "AMOUNT %r is bad, expected a plain number of 1 to 12 digits, optionally "
            "a point and 1 or 2 digits, with no sign and no leading zero" % value
        )


def parse_args(argv: list[str]) -> tuple[str, str, str]:
    """Return (from, to, amount) from the arguments, or exit on a usage error."""
    check_shape(argv)
    check_currency("--from", argv[1])
    check_currency("--to", argv[3])
    check_amount(argv[4])
    return argv[1], argv[3], argv[4]


def scaled(text: str, digits: int) -> int:
    """Return the number in text as an integer scaled by 10**digits."""
    whole, _, frac = text.partition(".")
    return int(whole + frac.ljust(digits, "0"))


def fetch_rate(command: str, src: str, dst: str) -> Optional[str]:
    """Run the rates command and return its rate text, or None if unavailable."""
    try:
        proc = subprocess.Popen(
            [command, src, dst],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
    except (OSError, ValueError):
        return None
    try:
        out, _ = proc.communicate(timeout=5)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except OSError:
            proc.kill()
        proc.wait()
        proc.stdout.close()
        return None
    if proc.returncode != 0:
        return None
    try:
        text = out.decode("ascii")
    except UnicodeDecodeError:
        return None
    if not RATE.fullmatch(text):
        return None
    return text.rstrip("\n")


def main() -> None:
    """Run the program."""
    src, dst, amount = parse_args(sys.argv[1:])
    if src == dst:
        product = scaled(amount, 2)
        scale = 1
    else:
        command = os.environ.get("RATES_CMD", "")
        if not command:
            usage("environment variable RATES_CMD is not set, expected the path of the rates program")
        rate = fetch_rate(command, src, dst)
        if rate is None:
            print('{"error": "RATE_UNAVAILABLE"}')
            sys.exit(1)
        product = scaled(amount, 2) * scaled(rate, 6)
        scale = 10**6
    cents = (2 * product + scale) // (2 * scale)
    print('{"amount": "%d.%02d", "currency": "%s"}' % (cents // 100, cents % 100, dst))


if __name__ == "__main__":
    main()
