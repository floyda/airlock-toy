#!/usr/bin/env python3
import os
import re
import signal
import subprocess
import sys
from decimal import Decimal, ROUND_HALF_UP, localcontext

CUR = re.compile(r"[A-Z]{3}")
AMOUNT = re.compile(r"(?:0|[1-9][0-9]{0,11})(?:\.[0-9]{1,2})?")
RATE = re.compile(rb"(?:0|[1-9][0-9]{0,11})(?:\.[0-9]{1,6})?")


def usage(msg):
    sys.stderr.write("convert: %s\n" % msg)
    sys.stderr.write("usage: convert --from <CUR> --to <CUR> <AMOUNT>\n")
    sys.exit(2)


def unavailable():
    sys.stdout.write('{"error": "RATE_UNAVAILABLE"}\n')
    sys.exit(1)


def fmt(d):
    with localcontext() as ctx:
        ctx.prec = 100
        return str(d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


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
    if p.returncode != 0:
        return None
    if out.endswith(b"\n"):
        out = out[:-1]
    if not RATE.fullmatch(out):
        return None
    return out.decode("ascii")


def main():
    a = sys.argv[1:]
    if len(a) != 5 or a[0] != "--from" or a[2] != "--to":
        usage("wrong arguments")
    src, dst, amount = a[1], a[3], a[4]
    if not CUR.fullmatch(src):
        usage("bad --from currency")
    if not CUR.fullmatch(dst):
        usage("bad --to currency")
    if not AMOUNT.fullmatch(amount):
        usage("bad amount")
    if src == dst:
        print('{"amount": "%s", "currency": "%s"}' % (fmt(Decimal(amount)), dst))
        return
    cmd = os.environ.get("RATES_CMD", "")
    if not cmd:
        usage("RATES_CMD is not set")
    rate = get_rate(cmd, src, dst)
    if rate is None:
        unavailable()
    with localcontext() as ctx:
        ctx.prec = 100
        prod = Decimal(amount) * Decimal(rate)
    print('{"amount": "%s", "currency": "%s"}' % (fmt(prod), dst))


main()
