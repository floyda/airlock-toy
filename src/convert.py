#!/usr/bin/env python3
import os
import re
import signal
import subprocess
import sys
from decimal import Decimal, ROUND_HALF_UP, localcontext

CUR = re.compile(r"[A-Z]{3}")
AMOUNT = re.compile(r"(0|[1-9][0-9]{0,11})(\.[0-9]{1,2})?")
RATE = re.compile(r"(0|[1-9][0-9]{0,11})(\.[0-9]{1,6})?")


def usage(msg):
    sys.stderr.write("convert: %s\nusage: convert --from <CUR> --to <CUR> <AMOUNT>\n" % msg)
    sys.exit(2)


def unavailable():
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
    if p.returncode != 0:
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


def main():
    a = sys.argv[1:]
    if len(a) != 5 or a[0] != "--from" or a[2] != "--to":
        usage("wrong arguments")
    src, dst, amt = a[1], a[3], a[4]
    if not CUR.fullmatch(src) or not CUR.fullmatch(dst):
        usage("bad currency")
    if not AMOUNT.fullmatch(amt):
        usage("bad amount")
    if src == dst:
        rate = Decimal(1)
    else:
        cmd = os.environ.get("RATES_CMD", "")
        if not cmd:
            usage("RATES_CMD is not set")
        rate = get_rate(cmd, src, dst)
        if rate is None:
            unavailable()
    with localcontext() as c:
        c.prec = 60
        s = str((Decimal(amt) * rate).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP))
    sys.stdout.write('{"amount": "%s", "currency": "%s"}\n' % (s, dst))


main()
