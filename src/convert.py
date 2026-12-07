#!/usr/bin/env python3
import os
import re
import signal
import subprocess
import sys
from decimal import Decimal, localcontext, ROUND_HALF_UP

CUR = re.compile(r'[A-Z]{3}')
AMOUNT = re.compile(r'(0|[1-9][0-9]{0,11})(\.[0-9]{1,2})?')
RATE = re.compile(r'(0|[1-9][0-9]{0,11})(\.[0-9]{1,6})?')


def usage(msg):
    sys.stderr.write("convert: %s\nusage: convert --from <CUR> --to <CUR> <AMOUNT>\n" % msg)
    sys.exit(2)


def fmt(d):
    with localcontext() as ctx:
        ctx.prec = 60
        q = d.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    return format(q, 'f')


def emit(s, code=0):
    sys.stdout.write(s + "\n")
    sys.stdout.flush()
    sys.exit(code)


def get_rate(cmd, frm, to):
    try:
        p = subprocess.Popen([cmd, frm, to], stdin=subprocess.DEVNULL,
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
            p.kill()
            p.wait(timeout=1)
            p.stdout.close()
        except Exception:
            pass
        return None
    except Exception:
        return None
    if p.returncode != 0:
        return None
    try:
        text = out.decode('ascii')
    except UnicodeDecodeError:
        return None
    if text.endswith("\n"):
        text = text[:-1]
    if not RATE.fullmatch(text):
        return None
    return Decimal(text)


def main():
    a = sys.argv[1:]
    if len(a) != 5 or a[0] != '--from' or a[2] != '--to':
        usage("wrong arguments")
    frm, to, amt = a[1], a[3], a[4]
    if not CUR.fullmatch(frm) or not CUR.fullmatch(to):
        usage("bad currency")
    if not AMOUNT.fullmatch(amt):
        usage("bad amount")
    amount = Decimal(amt)
    if frm == to:
        emit('{"amount": "%s", "currency": "%s"}' % (fmt(amount), to))
    cmd = os.environ.get('RATES_CMD')
    if not cmd:
        usage("RATES_CMD is not set")
    rate = get_rate(cmd, frm, to)
    if rate is None:
        emit('{"error": "RATE_UNAVAILABLE"}', 1)
    with localcontext() as ctx:
        ctx.prec = 60
        prod = amount * rate
    emit('{"amount": "%s", "currency": "%s"}' % (fmt(prod), to))


main()
