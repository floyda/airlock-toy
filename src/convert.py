#!/usr/bin/env python3
"""Convert an amount of money between currencies using an external rates command."""
import os
import re
import signal
import subprocess
import sys

CURRENCY = re.compile(r"[A-Z]{3}")
AMOUNT = re.compile(r"(0|[1-9][0-9]{0,11})(?:\.([0-9]{1,2}))?")
RATE = re.compile(r"(0|[1-9][0-9]{0,11})(?:\.([0-9]{1,6}))?\n?")


def usage(message):
    """Report a usage error on standard error and exit with status 2."""
    sys.stderr.write("convert: %s; the expected form is: convert --from XXX --to YYY AMOUNT\n" % message)
    sys.exit(2)


def parse_args(argv):
    """Return (from, to, amount) from the arguments, or exit on a usage error."""
    if len(argv) != 5 or argv[0] != "--from" or argv[2] != "--to":
        usage("the arguments are wrong or out of order")
    src, dst, amount = argv[1], argv[3], argv[4]
    if not CURRENCY.fullmatch(src) or not CURRENCY.fullmatch(dst):
        usage("a currency must be exactly three capital letters A to Z")
    if not AMOUNT.fullmatch(amount):
        usage("the amount must be a plain number with up to 12 digits and at most 2 decimals")
    return src, dst, amount


def scaled(text, digits):
    """Return the number in text as an integer scaled by 10**digits."""
    whole, _, frac = text.partition(".")
    return int(whole + frac.ljust(digits, "0"))


def fetch_rate(command, src, dst):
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


def main():
    """Run the program."""
    src, dst, amount = parse_args(sys.argv[1:])
    if src == dst:
        product = scaled(amount, 2)
        scale = 1
    else:
        command = os.environ.get("RATES_CMD", "")
        if not command:
            usage("the RATES_CMD environment variable is not set")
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
