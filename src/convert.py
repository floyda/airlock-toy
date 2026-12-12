#!/usr/bin/env python3
"""Convert an amount of money between currencies."""
import os
import re
import signal
import subprocess
import sys
from fractions import Fraction

CUR = re.compile(r"[A-Z]{3}")
AMOUNT = re.compile(r"(?:0|[1-9][0-9]{0,11})(?:\.[0-9]{1,2})?")
RATE = re.compile(r"(?:0|[1-9][0-9]{0,11})(?:\.[0-9]{1,6})?")


def usage(msg):
    """Report a usage error and exit with status 2."""
    sys.stderr.write("convert: %s\nusage: convert --from <CUR> --to <CUR> <AMOUNT>\n" % msg)
    sys.exit(2)


def fetch_rate(cmd, src, dst):
    """Run the rates command and return the rate text, or None."""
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
            p.communicate(timeout=2)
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
    return text


def main(argv):
    """Run the program and return the exit status."""
    if len(argv) != 5 or argv[0] != "--from" or argv[2] != "--to":
        usage("wrong arguments")
    src, dst, amount = argv[1], argv[3], argv[4]
    if not CUR.fullmatch(src) or not CUR.fullmatch(dst):
        usage("bad currency")
    if not AMOUNT.fullmatch(amount):
        usage("bad amount")
    amt = Fraction(amount)
    if src != dst:
        cmd = os.environ.get("RATES_CMD", "")
        if not cmd:
            usage("RATES_CMD is not set")
        rate = fetch_rate(cmd, src, dst)
        if rate is None:
            print('{"error": "RATE_UNAVAILABLE"}')
            return 1
        amt = amt * Fraction(rate)
    cents = (amt * 100 + Fraction(1, 2)).__floor__()
    print('{"amount": "%d.%02d", "currency": "%s"}' % (cents // 100, cents % 100, dst))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
