#!/usr/bin/env python3
import os
import re
import signal
import subprocess
import sys
from decimal import Decimal, ROUND_HALF_UP, localcontext

CUR = re.compile(r"[A-Z]{3}", re.ASCII)
AMOUNT = re.compile(r"(0|[1-9][0-9]{0,11})(\.[0-9]{1,2})?", re.ASCII)
RATE = re.compile(rb"(0|[1-9][0-9]{0,11})(\.[0-9]{1,6})?\n?")


def usage(msg):
    sys.stderr.write("convert: %s\nusage: convert --from <CUR> --to <CUR> <AMOUNT>\n" % msg)
    sys.exit(2)


def fmt(d):
    with localcontext() as c:
        c.prec = 60
        return str(d.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))


def unavailable():
    sys.stdout.write('{"error": "RATE_UNAVAILABLE"}\n')
    sys.exit(1)


def get_rate(cmd, a, b):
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
    if p.returncode != 0 or not RATE.fullmatch(out):
        return None
    return Decimal(out.decode().strip())


def main():
    args = sys.argv[1:]
    if len(args) != 5 or args[0] != "--from" or args[2] != "--to":
        usage("wrong arguments")
    src, dst, amt = args[1], args[3], args[4]
    if not CUR.fullmatch(src) or not CUR.fullmatch(dst):
        usage("bad currency")
    if not AMOUNT.fullmatch(amt):
        usage("bad amount")
    if src == dst:
        result = Decimal(amt)
    else:
        cmd = os.environ.get("RATES_CMD", "")
        if not cmd:
            usage("RATES_CMD is not set")
        rate = get_rate(cmd, src, dst)
        if rate is None:
            unavailable()
        with localcontext() as c:
            c.prec = 60
            result = Decimal(amt) * rate
    sys.stdout.write('{"amount": "%s", "currency": "%s"}\n' % (fmt(result), dst))


main()
