#!/usr/bin/env python3
"""convert: a currency converter. See spec/SPEC.md."""
import os
import re
import signal
import subprocess
import sys

CURRENCY = re.compile(r"[A-Z]{3}")
AMOUNT = re.compile(r"(0|[1-9][0-9]{0,11})(?:\.([0-9]{1,2}))?")
RATE = re.compile(rb"(0|[1-9][0-9]{0,11})(?:\.([0-9]{1,6}))?\n?")
TIMEOUT = 5


def usage(message):
    """Report a usage error on standard error and exit with status 2."""
    sys.stderr.write("convert: %s\n" % message)
    sys.stderr.write("usage: convert --from <CUR> --to <CUR> <AMOUNT>\n")
    sys.exit(2)


def parse_args(argv):
    """Return (from, to, amount) from the argument list, or exit on a usage error."""
    if len(argv) != 5 or argv[0] != "--from" or argv[2] != "--to":
        usage("wrong arguments")
    src, dst, amount = argv[1], argv[3], argv[4]
    for cur in (src, dst):
        if not CURRENCY.fullmatch(cur):
            usage("bad currency: %r" % cur)
    if not AMOUNT.fullmatch(amount):
        usage("bad amount: %r" % amount)
    return src, dst, amount


def scaled(whole, frac, digits):
    """Return the number as an integer scaled by 10**digits."""
    frac = (frac or "").ljust(digits, "0")
    return int(whole + frac)


def get_rate(cmd, src, dst):
    """Run the rates command; return (whole, frac) strings, or None if no rate."""
    try:
        proc = subprocess.Popen(
            [cmd, src, dst],
            stdin=subprocess.DEVNULL,
            stdout=subprocess.PIPE,
            stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
    except (OSError, ValueError):
        return None
    try:
        out, _ = proc.communicate(timeout=TIMEOUT)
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
    match = RATE.fullmatch(out)
    if not match:
        return None
    return match.group(1).decode(), (match.group(2) or b"").decode()


def format_cents(cents):
    """Format an integer number of cents as a string with two decimals."""
    return "%d.%02d" % divmod(cents, 100)


def main():
    """Run the converter."""
    src, dst, amount = parse_args(sys.argv[1:])
    whole, _, frac = amount.partition(".")
    if src == dst:
        result = format_cents(scaled(whole, frac, 2))
    else:
        cmd = os.environ.get("RATES_CMD")
        if not cmd:
            usage("RATES_CMD is not set")
        rate = get_rate(cmd, src, dst)
        if rate is None:
            sys.stdout.write('{"error": "RATE_UNAVAILABLE"}\n')
            return 1
        product = scaled(whole, frac, 2) * scaled(rate[0], rate[1], 6)
        # product is scaled by 10**8; round to 10**2, halves up
        result = format_cents((product + 5 * 10**5) // 10**6)
    sys.stdout.write('{"amount": "%s", "currency": "%s"}\n' % (result, dst))
    return 0


if __name__ == "__main__":
    sys.exit(main())
