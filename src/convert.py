#!/usr/bin/env python3
"""convert: a currency converter. See spec/SPEC.md."""
import json
import os
import re
import signal
import subprocess
import sys
from decimal import ROUND_HALF_UP, Decimal, localcontext

CURRENCY = re.compile(r"[A-Z]{3}")
AMOUNT = re.compile(r"(0|[1-9][0-9]{0,11})(\.[0-9]{1,2})?")
RATE = re.compile(rb"(0|[1-9][0-9]{0,11})(\.[0-9]{1,6})?\n?")


def usage(message):
    """Report a usage error on standard error and exit with status 2."""
    sys.stderr.write("convert: %s\nusage: convert --from CUR --to CUR AMOUNT\n" % message)
    sys.exit(2)


def parse_args(argv):
    """Return (from, to, amount) from the arguments, or exit on a usage error."""
    if len(argv) != 5 or argv[0] != "--from" or argv[2] != "--to":
        usage("wrong arguments")
    src, dst, amount = argv[1], argv[3], argv[4]
    if not CURRENCY.fullmatch(src) or not CURRENCY.fullmatch(dst):
        usage("bad currency")
    if not AMOUNT.fullmatch(amount):
        usage("bad amount")
    return src, dst, amount


def fetch_rate(cmd, src, dst):
    """Run the rates command and return the rate text, or None if unavailable."""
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
        out, _ = proc.communicate(timeout=5)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(proc.pid, signal.SIGKILL)
        except OSError:
            proc.kill()
        proc.wait()
        return None
    if proc.returncode != 0 or not RATE.fullmatch(out):
        return None
    return out.decode("ascii").rstrip("\n")


def money(value):
    """Format a Decimal rounded half up to two places."""
    return format(value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP), "f")


def main():
    """Run the program and return the exit status."""
    src, dst, amount = parse_args(sys.argv[1:])
    if src == dst:
        result = money(Decimal(amount))
    else:
        cmd = os.environ.get("RATES_CMD")
        if not cmd:
            usage("RATES_CMD is not set")
        rate = fetch_rate(cmd, src, dst)
        if rate is None:
            sys.stdout.write('{"error": "RATE_UNAVAILABLE"}\n')
            return 1
        with localcontext() as ctx:
            ctx.prec = 60
            result = money(Decimal(amount) * Decimal(rate))
    sys.stdout.write(json.dumps({"amount": result, "currency": dst}) + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
