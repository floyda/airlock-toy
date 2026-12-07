#!/usr/bin/env python3
import os
import re
import signal
import subprocess
import sys
import tempfile
from decimal import Decimal, ROUND_HALF_UP, localcontext

CUR = re.compile(r"[A-Z]{3}")
AMOUNT = re.compile(r"(?:0|[1-9][0-9]{0,11})(?:\.[0-9]{1,2})?")
RATE = re.compile(rb"(?:0|[1-9][0-9]{0,11})(?:\.[0-9]{1,6})?")


def usage(msg):
    sys.stderr.write("convert: %s\nusage: convert --from <CUR> --to <CUR> <AMOUNT>\n" % msg)
    sys.exit(2)


def unavailable():
    sys.stdout.write('{"error": "RATE_UNAVAILABLE"}\n')
    sys.stdout.flush()
    sys.exit(1)


def get_rate(cmd, src, dst):
    # stdout goes to a temp file, not a pipe, so stray grandchildren cannot hold us up.
    with tempfile.TemporaryFile() as f:
        try:
            p = subprocess.Popen([cmd, src, dst], stdin=subprocess.DEVNULL,
                                 stdout=f, stderr=subprocess.DEVNULL,
                                 start_new_session=True)
        except Exception:
            return None
        try:
            p.wait(timeout=5)
        except subprocess.TimeoutExpired:
            for kill in (lambda: os.killpg(p.pid, signal.SIGKILL), p.kill):
                try:
                    kill()
                except Exception:
                    pass
            try:
                p.wait(timeout=2)
            except Exception:
                pass
            return None
        f.seek(0)
        out = f.read(100)
    if p.returncode != 0:
        return None
    if out.endswith(b"\n"):
        out = out[:-1]
    if not RATE.fullmatch(out):
        return None
    return Decimal(out.decode("ascii"))


def main():
    a = sys.argv[1:]
    if len(a) != 5 or a[0] != "--from" or a[2] != "--to":
        usage("wrong arguments")
    src, dst, amt = a[1], a[3], a[4]
    if not CUR.fullmatch(src):
        usage("bad --from currency")
    if not CUR.fullmatch(dst):
        usage("bad --to currency")
    if not AMOUNT.fullmatch(amt):
        usage("bad amount")
    amount = Decimal(amt)
    cent = Decimal("0.01")
    if src == dst:
        result = amount
    else:
        cmd = os.environ.get("RATES_CMD", "")
        if not cmd:
            usage("RATES_CMD is not set")
        rate = get_rate(cmd, src, dst)
        if rate is None:
            unavailable()
        with localcontext() as ctx:
            ctx.prec = 60
            result = (amount * rate).quantize(cent, rounding=ROUND_HALF_UP)
    result = result.quantize(cent, rounding=ROUND_HALF_UP)
    sys.stdout.write('{"amount": "%s", "currency": "%s"}\n' % (format(result, "f"), dst))


main()
