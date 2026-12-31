#!/usr/bin/env python3
"""convert: currency converter. See spec/SPEC.md."""
import os
import re
import signal
import subprocess
import sys

USAGE = "convert --from XXX --to YYY AMOUNT"
CUR = re.compile(r"[A-Z]{3}")
AMOUNT = re.compile(r"(0|[1-9][0-9]{0,11})(?:\.([0-9]{1,2}))?")
RATE = re.compile(r"(0|[1-9][0-9]{0,11})(?:\.([0-9]{1,6}))?")


def usage_error(why):
    sys.stderr.write("Error: %s; expected form: %s\n" % (why, USAGE))
    sys.exit(2)


def get_rate(cmd, src, dst):
    """Return (whole, frac) strings or None when no rate is available."""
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
        p.communicate()
        return None
    if p.returncode != 0:
        return None
    try:
        text = out.decode("ascii")
    except UnicodeDecodeError:
        return None
    if text.endswith("\n"):
        text = text[:-1]
    m = RATE.fullmatch(text)
    if not m:
        return None
    return m.group(1), m.group(2) or ""


def main(argv):
    if len(argv) != 5 or argv[0] != "--from" or argv[2] != "--to":
        usage_error("the arguments are wrong")
    src, dst, amt = argv[1], argv[3], argv[4]
    if not CUR.fullmatch(src):
        usage_error("the --from currency %r is not three capital letters" % src)
    if not CUR.fullmatch(dst):
        usage_error("the --to currency %r is not three capital letters" % dst)
    m = AMOUNT.fullmatch(amt)
    if not m:
        usage_error("the amount %r is not a valid amount" % amt)
    cents = int(m.group(1)) * 100 + int((m.group(2) or "").ljust(2, "0") or 0)
    if src == dst:
        result = cents
    else:
        cmd = os.environ.get("RATES_CMD", "")
        if not cmd:
            usage_error("RATES_CMD is not set")
        rate = get_rate(cmd, src, dst)
        if rate is None:
            print('{"error": "RATE_UNAVAILABLE"}')
            return 1
        micro = int(rate[0]) * 10**6 + int(rate[1].ljust(6, "0"))
        result = (cents * micro + 500000) // 10**6
    print('{"amount": "%d.%02d", "currency": "%s"}' % (result // 100, result % 100, dst))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
