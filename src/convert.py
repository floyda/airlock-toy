#!/usr/bin/env python3
"""convert: a currency converter. See spec/SPEC.md."""
import os
import re
import signal
import subprocess
import sys
from decimal import ROUND_HALF_UP, Decimal, localcontext

CURRENCY = re.compile(r"[A-Z]{3}")
AMOUNT = re.compile(r"(0|[1-9][0-9]{0,11})(\.[0-9]{1,2})?")
RATE = re.compile(r"(0|[1-9][0-9]{0,11})(\.[0-9]{1,6})?")
TIMEOUT = 5


def usage(message):
    """Report a usage error and exit with status 2."""
    sys.stderr.write("convert: %s\nusage: convert --from <CUR> --to <CUR> <AMOUNT>\n" % message)
    sys.exit(2)


def get_rate(rates_cmd, source, target):
    """Run the rates command and return the rate as a string, or None."""
    try:
        proc = subprocess.Popen(
            [rates_cmd, source, target],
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
        proc.communicate()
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
    return text


def main(argv):
    """Run the program with the given arguments and return the exit status."""
    if len(argv) != 5 or argv[0] != "--from" or argv[2] != "--to":
        usage("wrong arguments")
    source, target, amount = argv[1], argv[3], argv[4]
    if not CURRENCY.fullmatch(source) or not CURRENCY.fullmatch(target):
        usage("bad currency")
    if not AMOUNT.fullmatch(amount):
        usage("bad amount")
    value = Decimal(amount)
    if source != target:
        rates_cmd = os.environ.get("RATES_CMD", "")
        if not rates_cmd:
            usage("RATES_CMD is not set")
        rate = get_rate(rates_cmd, source, target)
        if rate is None:
            sys.stdout.write('{"error": "RATE_UNAVAILABLE"}\n')
            return 1
        with localcontext() as ctx:
            ctx.prec = 60
            value = value * Decimal(rate)
    result = value.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    sys.stdout.write('{"amount": "%s", "currency": "%s"}\n' % (format(result, "f"), target))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
