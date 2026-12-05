#!/usr/bin/env python3
import os
import re
import signal
import subprocess
import sys
from decimal import Decimal, ROUND_HALF_UP, localcontext

CUR = re.compile(r"[A-Z]{3}")
AMOUNT = re.compile(r"(0|[1-9][0-9]{0,11})(\.[0-9]{1,2})?")
RATE = re.compile(rb"(0|[1-9][0-9]{0,11})(\.[0-9]{1,6})?")


def usage(msg):
    sys.stderr.write("convert: %s\nusage: convert --from <CUR> --to <CUR> <AMOUNT>\n" % msg)
    sys.exit(2)


def unavailable():
    sys.stdout.write('{"error": "RATE_UNAVAILABLE"}\n')
    sys.exit(1)


def fetch_rate(cmd, src, dst):
    try:
        p = subprocess.Popen([cmd, src, dst], stdin=subprocess.DEVNULL,
                             stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                             start_new_session=True)
    except (OSError, ValueError):
        unavailable()
    try:
        out, _ = p.communicate(timeout=5)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except OSError:
            p.kill()
        try:
            p.stdout.close()
            p.wait(timeout=2)
        except Exception:
            pass
        unavailable()
    if p.returncode != 0:
        unavailable()
    if out.endswith(b"\n"):
        out = out[:-1]
    if not RATE.fullmatch(out):
        unavailable()
    return Decimal(out.decode("ascii"))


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
        cmd = os.environ.get("RATES_CMD", "")
        if not cmd:
            usage("RATES_CMD is not set")
        rate = fetch_rate(cmd, src, dst)
        with localcontext() as ctx:
            ctx.prec = 60
            result = amount * rate
    result = result.quantize(q, rounding=ROUND_HALF_UP)
    sys.stdout.write('{"amount": "%s", "currency": "%s"}\n' % (format(result, "f"), dst))


main()
