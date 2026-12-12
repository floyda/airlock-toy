#!/usr/bin/env python3
"""convert: a currency converter. See spec/SPEC.md."""
import os
import re
import subprocess
import sys
from decimal import ROUND_HALF_UP, Decimal, localcontext

CURRENCY = re.compile(r"[A-Z]{3}")
AMOUNT = re.compile(r"(0|[1-9][0-9]{0,11})(\.[0-9]{1,2})?")
RATE = re.compile(r"(0|[1-9][0-9]{0,11})(\.[0-9]{1,6})?")


def usage(message):
    """Report a usage error on standard error and exit with status 2."""
    sys.stderr.write("convert: %s\nusage: convert --from <CUR> --to <CUR> <AMOUNT>\n" % message)
    sys.exit(2)


def no_rate():
    """Report that no rate is available and exit with status 1."""
    sys.stdout.write('{"error": "RATE_UNAVAILABLE"}\n')
    sys.stdout.flush()
    sys.exit(1)


def fetch_rate(cmd, src, dst):
    """Run the rates command and return the rate as a Decimal, or None."""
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
            os.killpg(proc.pid, 9)
        except OSError:
            proc.kill()
        try:
            proc.communicate(timeout=1)
        except Exception:
            pass
        return None
    except Exception:
        return None
    if proc.returncode != 0:
        return None
    try:
        text = out.decode("ascii")
    except UnicodeDecodeError:
        return None
    if text.endswith("\n"):
        text = text[:-1]
    if not RATE.fullmatch(text):
        return None
    return Decimal(text)


def money(value):
    """Round a Decimal to two places, halves up, and format it."""
    return str(value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def main(argv):
    """Run the converter with the given arguments."""
    if len(argv) != 5 or argv[0] != "--from" or argv[2] != "--to":
        usage("wrong arguments")
    src, dst, amount = argv[1], argv[3], argv[4]
    if not CURRENCY.fullmatch(src) or not CURRENCY.fullmatch(dst):
        usage("bad currency")
    if not AMOUNT.fullmatch(amount):
        usage("bad amount")
    with localcontext() as ctx:
        ctx.prec = 100
        if src == dst:
            result = money(Decimal(amount))
        else:
            cmd = os.environ.get("RATES_CMD", "")
            if not cmd:
                usage("RATES_CMD is not set")
            rate = fetch_rate(cmd, src, dst)
            if rate is None:
                no_rate()
            result = money(Decimal(amount) * rate)
    sys.stdout.write('{"amount": "%s", "currency": "%s"}\n' % (result, dst))


if __name__ == "__main__":
    main(sys.argv[1:])
