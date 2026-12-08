#!/usr/bin/env python3
"""convert: a currency converter. See spec/SPEC.md."""
import os
import re
import signal
import subprocess
import sys

CUR = re.compile(rb"[A-Z]{3}")
AMOUNT = re.compile(rb"(0|[1-9][0-9]{0,11})(?:\.([0-9]{1,2}))?")
RATE = re.compile(rb"(0|[1-9][0-9]{0,11})(?:\.([0-9]{1,6}))?")


def usage(msg):
    sys.stderr.write("convert: %s\n" % msg)
    sys.stderr.write("usage: convert --from <CUR> --to <CUR> <AMOUNT>\n")
    sys.exit(2)


def enc(s):
    return os.fsencode(s)


def unavailable():
    sys.stdout.write('{"error": "RATE_UNAVAILABLE"}\n')
    sys.stdout.flush()
    sys.exit(1)


def scaled(m, places):
    whole, frac = m.group(1), m.group(2) or b""
    frac = frac + b"0" * (places - len(frac))
    return int(whole + frac)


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
            p.communicate(timeout=1)
        except Exception:
            pass
        return None
    if p.returncode != 0:
        return None
    if out.endswith(b"\n"):
        out = out[:-1]
    m = RATE.fullmatch(out)
    if not m:
        return None
    return scaled(m, 6)


def main(argv):
    if len(argv) != 5 or argv[0] != "--from" or argv[2] != "--to":
        usage("wrong arguments")
    src, dst, amt = argv[1], argv[3], argv[4]
    if not CUR.fullmatch(enc(src)):
        usage("bad --from currency")
    if not CUR.fullmatch(enc(dst)):
        usage("bad --to currency")
    m = AMOUNT.fullmatch(enc(amt))
    if not m:
        usage("bad amount")
    a = scaled(m, 2)  # cents
    if src == dst:
        total = a
    else:
        cmd = os.environ.get("RATES_CMD")
        if not cmd:
            usage("RATES_CMD is not set")
        r = get_rate(cmd, src, dst)
        if r is None:
            unavailable()
        # value in cents * 1e6 units; round half up to cents
        total = (a * r + 500000) // 1000000
    s = "%d.%02d" % (total // 100, total % 100)
    sys.stdout.write('{"amount": "%s", "currency": "%s"}\n' % (s, dst))
    sys.stdout.flush()


main(sys.argv[1:])
