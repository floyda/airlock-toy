#!/usr/bin/env python3
"""convert: currency converter. See spec/SPEC.md."""
import os
import re
import subprocess
import sys

CUR = re.compile(r"[A-Z]{3}")
AMOUNT = re.compile(r"(0|[1-9][0-9]{0,11})(\.[0-9]{1,2})?")
RATE = re.compile(r"(0|[1-9][0-9]{0,11})(\.[0-9]{1,6})?")
# The whole-part digit limit is 12 digits in total.


def usage(msg):
    sys.stderr.write("convert: %s\n" % msg)
    sys.exit(2)


def dec(m):
    """Return (numerator, scale) for a matched number."""
    whole, frac = m.group(1), (m.group(2) or "")[1:]
    return int(whole + frac), len(frac)


def unavailable():
    sys.stdout.write('{"error": "RATE_UNAVAILABLE"}\n')
    sys.exit(1)


def get_rate(cmd, a, b):
    try:
        p = subprocess.Popen([cmd, a, b], stdin=subprocess.DEVNULL,
                             stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    except (OSError, ValueError):
        unavailable()
    try:
        out, _ = p.communicate(timeout=5)
    except subprocess.TimeoutExpired:
        p.kill()
        p.stdout.close()
        p.wait()
        unavailable()
    if p.returncode != 0:
        unavailable()
    try:
        text = out.decode("ascii")
    except UnicodeDecodeError:
        unavailable()
    if text.endswith("\n"):
        text = text[:-1]
    m = RATE.fullmatch(text)
    if not m:
        unavailable()
    return m


def main():
    args = sys.argv[1:]
    if len(args) != 5 or args[0] != "--from" or args[2] != "--to":
        usage("usage: convert --from <CUR> --to <CUR> <AMOUNT>")
    src, dst, amt = args[1], args[3], args[4]
    if not CUR.fullmatch(src) or not CUR.fullmatch(dst):
        usage("bad currency")
    am = AMOUNT.fullmatch(amt)
    if not am:
        usage("bad amount")
    an, asc = dec(am)
    if src == dst:
        rn, rsc = 1, 0
    else:
        cmd = os.environ.get("RATES_CMD", "")
        if not cmd:
            usage("RATES_CMD is not set")
        rm = get_rate(cmd, src, dst)
        rn, rsc = dec(rm)
    num = an * rn
    den = 10 ** (asc + rsc)
    cents = (num * 100 * 2 + den) // (2 * den)
    sys.stdout.write('{"amount": "%d.%02d", "currency": "%s"}\n'
                     % (cents // 100, cents % 100, dst))


main()
