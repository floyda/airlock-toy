#!/usr/bin/env python3
import os
import re
import signal
import subprocess
import sys

USAGE = "convert --from XXX --to YYY AMOUNT"
CUR = re.compile(r"[A-Z]{3}\Z")
AMOUNT = re.compile(r"(0|[1-9][0-9]{0,11})(\.[0-9]{1,2})?\Z")
RATE = re.compile(r"(0|[1-9][0-9]{0,11})(\.[0-9]{1,6})?\Z")


def usage(why):
    sys.stderr.write("Error: %s; expected form: %s\n" % (why, USAGE))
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
        p.wait()
        p.stdout.close()
        return None
    except Exception:
        return None
    if p.returncode != 0:
        return None
    if out.endswith(b"\n"):
        out = out[:-1]
    try:
        text = out.decode("ascii")
    except UnicodeDecodeError:
        return None
    if not RATE.match(text):
        return None
    return text


def main():
    a = sys.argv[1:]
    if len(a) != 5 or a[0] != "--from" or a[2] != "--to":
        usage("the arguments are wrong")
    src, dst, amt = a[1], a[3], a[4]
    if not CUR.match(src) or not src.isascii():
        usage("the --from currency must be three capital letters")
    if not CUR.match(dst) or not dst.isascii():
        usage("the --to currency must be three capital letters")
    if not amt.isascii() or not AMOUNT.match(amt):
        usage("the amount is not a valid number")
    if src == dst:
        r = "1"
    else:
        cmd = os.environ.get("RATES_CMD", "")
        if not cmd:
            usage("RATES_CMD is not set")
        r = get_rate(cmd, src, dst)
        if r is None:
            unavailable()
    # exact integer arithmetic
    def scaled(s):
        w, _, f = s.partition(".")
        return int(w + f), len(f)
    ai, ad = scaled(amt)
    ri, rd = scaled(r)
    num = ai * ri * 100
    den = 10 ** (ad + rd)
    cents = (2 * num + den) // (2 * den)
    sys.stdout.write('{"amount": "%d.%02d", "currency": "%s"}\n'
                     % (cents // 100, cents % 100, dst))


main()
