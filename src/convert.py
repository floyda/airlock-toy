#!/usr/bin/env python3
"""convert: a currency converter. See spec/SPEC.md."""
import os
import re
import signal
import subprocess
import sys

CUR = re.compile(r"[A-Z]{3}")
AMOUNT = re.compile(r"(0|[1-9][0-9]{0,11})(\.[0-9]{1,2})?")
RATE = re.compile(r"(0|[1-9][0-9]{0,11})(\.[0-9]{1,6})?")


def usage(msg):
    sys.stderr.write("convert: %s\n" % msg)
    sys.stderr.write("usage: convert --from <CUR> --to <CUR> <AMOUNT>\n")
    sys.exit(2)


def scaled(text, digits):
    whole, _, frac = text.partition(".")
    frac = frac.ljust(digits, "0")
    return int(whole + frac)


def no_rate():
    sys.stdout.write('{"error": "RATE_UNAVAILABLE"}\n')
    sys.stdout.flush()
    sys.exit(1)


def get_rate(cmd, src, dst):
    try:
        p = subprocess.Popen([cmd, src, dst], stdin=subprocess.DEVNULL,
                             stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                             start_new_session=True)
    except (OSError, ValueError):
        return None
    try:
        out, _ = p.communicate(timeout=5)
    except subprocess.TimeoutExpired:
        try:
            os.killpg(p.pid, signal.SIGKILL)
        except OSError:
            p.kill()
        try:
            p.kill()
        except OSError:
            pass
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


def run():
    a = sys.argv
    if len(a) != 6 or a[1] != "--from" or a[3] != "--to":
        usage("wrong arguments")
    src, dst, amount = a[2], a[4], a[5]
    if not CUR.fullmatch(src):
        usage("bad --from currency")
    if not CUR.fullmatch(dst):
        usage("bad --to currency")
    if not AMOUNT.fullmatch(amount):
        usage("bad amount")
    cents = scaled(amount, 2)
    if src != dst:
        cmd = os.environ.get("RATES_CMD", "")
        if not cmd:
            usage("RATES_CMD is not set")
        rate = get_rate(cmd, src, dst)
        if rate is None:
            no_rate()
        # cents * rate(micro units) / 10^6, half up
        cents = (cents * scaled(rate, 6) + 500000) // 1000000
    sys.stdout.write('{"amount": "%d.%02d", "currency": "%s"}\n'
                     % (cents // 100, cents % 100, dst))
    sys.exit(0)


if __name__ == "__main__":
    run()
