#!/usr/bin/env python3
import os
import re
import subprocess
import sys
from decimal import Decimal, ROUND_HALF_UP, localcontext

CUR = re.compile(r'[A-Z]{3}\Z')
AMOUNT = re.compile(r'(0|[1-9][0-9]{0,11})(\.[0-9]{1,2})?\Z')
RATE = re.compile(r'(0|[1-9][0-9]{0,11})(\.[0-9]{1,6})?\n?\Z')
ASCII = re.compile(r'[A-Z]+\Z')


def usage(msg):
    sys.stderr.write("convert: %s\nusage: convert --from <CUR> --to <CUR> <AMOUNT>\n" % msg)
    sys.exit(2)


def fmt(d):
    with localcontext() as ctx:
        ctx.prec = 60
        q = d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return format(q, "f")


def unavailable():
    sys.stdout.write('{"error": "RATE_UNAVAILABLE"}\n')
    sys.exit(1)


def main():
    a = sys.argv[1:]
    if len(a) != 5 or a[0] != "--from" or a[2] != "--to":
        usage("wrong arguments")
    src, dst, amt = a[1], a[3], a[4]
    if not CUR.match(src) or not CUR.match(dst):
        usage("bad currency")
    if not AMOUNT.match(amt):
        usage("bad amount")
    if src == dst:
        out = fmt(Decimal(amt))
    else:
        cmd = os.environ.get("RATES_CMD")
        if not cmd:
            usage("RATES_CMD not set")
        try:
            p = subprocess.run([cmd, src, dst], stdout=subprocess.PIPE,
                               stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL,
                               timeout=5)
        except (OSError, subprocess.SubprocessError, ValueError):
            unavailable()
        if p.returncode != 0:
            unavailable()
        try:
            text = p.stdout.decode("ascii")
        except UnicodeDecodeError:
            unavailable()
        if not RATE.match(text):
            unavailable()
        with localcontext() as ctx:
            ctx.prec = 60
            out = fmt(Decimal(amt) * Decimal(text.strip("\n")))
    sys.stdout.write('{"amount": "%s", "currency": "%s"}\n' % (out, dst))


main()
