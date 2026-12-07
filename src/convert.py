#!/usr/bin/env python3
import os
import re
import signal
import subprocess
import sys
from decimal import Decimal, ROUND_HALF_UP, localcontext

CUR = re.compile(r"[A-Z]{3}")
AMOUNT = re.compile(r"(0|[1-9][0-9]{0,11})(\.[0-9]{1,2})?")
RATE = re.compile(rb"(0|[1-9][0-9]{0,11})(\.[0-9]{1,6})?\n?")


def usage(msg):
    sys.stderr.write("convert: %s\nusage: convert --from <CUR> --to <CUR> <AMOUNT>\n" % msg)
    sys.exit(2)


def no_rate():
    sys.stdout.write('{"error": "RATE_UNAVAILABLE"}\n')
    sys.exit(1)


def get_rate(cmd, src, dst):
    try:
        p = subprocess.Popen([cmd, src, dst], stdin=subprocess.DEVNULL,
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
            p.communicate(timeout=1)
        except Exception:
            pass
        return None
    except Exception:
        return None
    if p.returncode != 0 or not RATE.fullmatch(out):
        return None
    return Decimal(out.decode().strip("\n"))


def main():
    a = sys.argv[1:]
    if len(a) != 5 or a[0] != "--from" or a[2] != "--to":
        usage("wrong arguments")
    src, dst, amt = a[1], a[3], a[4]
    if not CUR.fullmatch(src) or not CUR.fullmatch(dst):
        usage("bad currency")
    if not AMOUNT.fullmatch(amt):
        usage("bad amount")
    amount = Decimal(amt)
    q = Decimal("0.01")
    if src == dst:
        result = amount
    else:
        cmd = os.environ.get("RATES_CMD")
        if not cmd:
            usage("RATES_CMD is not set")
        rate = get_rate(cmd, src, dst)
        if rate is None:
            no_rate()
        with localcontext() as c:
            c.prec = 60
            result = (amount * rate).quantize(q, rounding=ROUND_HALF_UP)
    result = result.quantize(q, rounding=ROUND_HALF_UP)
    sys.stdout.write('{"amount": "%s", "currency": "%s"}\n' % (format(result, "f"), dst))


main()
