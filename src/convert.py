#!/usr/bin/env python3
import os
import re
import subprocess
import sys
from decimal import Decimal, ROUND_HALF_UP, localcontext

CUR = re.compile(r'[A-Z]{3}')
AMOUNT = re.compile(r'(0|[1-9][0-9]{0,11})(\.[0-9]{1,2})?')
RATE = re.compile(r'(0|[1-9][0-9]{0,11})(\.[0-9]{1,6})?')


def usage(msg):
    sys.stderr.write("convert: %s\nusage: convert --from CUR --to CUR AMOUNT\n" % msg)
    sys.exit(2)


def fmt(d):
    with localcontext() as c:
        c.prec = 60
        return str(d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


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
    if src == dst:
        print('{"amount": "%s", "currency": "%s"}' % (fmt(amount), dst))
        return 0
    cmd = os.environ.get("RATES_CMD")
    if not cmd:
        usage("RATES_CMD not set")
    rate = None
    try:
        p = subprocess.run([cmd, src, dst], stdout=subprocess.PIPE,
                           stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL,
                           timeout=5)
        if p.returncode == 0:
            out = p.stdout.decode("ascii", "replace")
            if out.endswith("\n"):
                out = out[:-1]
            if RATE.fullmatch(out):
                rate = Decimal(out)
    except (OSError, subprocess.SubprocessError, ValueError):
        pass
    if rate is None:
        print('{"error": "RATE_UNAVAILABLE"}')
        return 1
    with localcontext() as c:
        c.prec = 60
        res = amount * rate
    print('{"amount": "%s", "currency": "%s"}' % (fmt(res), dst))
    return 0


sys.exit(main())
