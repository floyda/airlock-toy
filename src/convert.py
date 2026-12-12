#!/usr/bin/env python3
"""convert: a currency converter driven by an external rates command."""
import os
import re
import signal
import subprocess
import sys
from decimal import Decimal, localcontext

CUR = re.compile(r"[A-Z]{3}")
AMOUNT = re.compile(r"(0|[1-9][0-9]{0,11})(\.[0-9]{1,2})?")
RATE = re.compile(rb"(0|[1-9][0-9]{0,11})(\.[0-9]{1,6})?")


def usage(msg):
    """Report a usage error on standard error and exit with status 2."""
    sys.stderr.write("convert: %s\nusage: convert --from <CUR> --to <CUR> <AMOUNT>\n" % msg)
    sys.exit(2)


def fmt(d):
    """Round a Decimal half-up to two places and format it."""
    with localcontext() as ctx:
        ctx.prec = 60
        q = d.quantize(Decimal("0.01"), rounding="ROUND_HALF_UP")
    return format(q, "f")


def emit(s, code=0):
    """Print one line on standard output and exit with the given status."""
    sys.stdout.write(s + "\n")
    sys.stdout.flush()
    sys.exit(code)


def get_rate(cmd, a, b):
    """Run the rates command and return the rate as a Decimal, or None."""
    try:
        p = subprocess.Popen([cmd, a, b], stdin=subprocess.DEVNULL,
                             stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                             start_new_session=True)
    except Exception:
        return None
    try:
        out, _ = p.communicate(timeout=5)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except Exception:
            p.kill()
        try:
            p.communicate(timeout=2)
        except Exception:
            pass
        return None
    except Exception:
        return None
    if p.returncode != 0:
        return None
    if out.endswith(b"\n"):
        out = out[:-1]
    if not RATE.fullmatch(out):
        return None
    return Decimal(out.decode())


def main():
    """Parse the arguments, fetch the rate and print the result."""
    args = sys.argv[1:]
    if len(args) != 5 or args[0] != "--from" or args[2] != "--to":
        usage("wrong arguments")
    src, dst, amt = args[1], args[3], args[4]
    if not CUR.fullmatch(src) or not CUR.fullmatch(dst):
        usage("bad currency")
    if not AMOUNT.fullmatch(amt):
        usage("bad amount")
    amount = Decimal(amt)
    if src == dst:
        emit('{"amount": "%s", "currency": "%s"}' % (fmt(amount), dst))
    cmd = os.environ.get("RATES_CMD", "")
    if not cmd:
        usage("RATES_CMD is not set")
    rate = get_rate(cmd, src, dst)
    if rate is None:
        emit('{"error": "RATE_UNAVAILABLE"}', 1)
    with localcontext() as ctx:
        ctx.prec = 60
        result = amount * rate
    emit('{"amount": "%s", "currency": "%s"}' % (fmt(result), dst))


main()
