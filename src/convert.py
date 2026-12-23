#!/usr/bin/env python3
"""convert: a currency converter. See spec/SPEC.md."""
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
    sys.stderr.write("Usage error: %s. Expected form: %s\n" % (why, USAGE))
    sys.exit(2)


def parse_digits(m, places):
    frac = m.group(2) or ""
    return int(m.group(1) + frac.ljust(places, "0")[:places])


def get_rate(src, dst):
    cmd = os.environ.get("RATES_CMD")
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
            p.communicate(timeout=2)
        except Exception:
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
    m = RATE.fullmatch(text)
    if not m:
        return None
    return parse_digits(m, 6)


def main():
    a = sys.argv[1:]
    if len(a) != 5 or a[0] != "--from" or a[2] != "--to":
        usage_error("the arguments are not in the required order")
    src, dst, amt = a[1], a[3], a[4]
    if not CUR.fullmatch(src):
        usage_error("the --from currency must be exactly three capital letters")
    if not CUR.fullmatch(dst):
        usage_error("the --to currency must be exactly three capital letters")
    m = AMOUNT.fullmatch(amt)
    if not m:
        usage_error("the amount must be a plain number with at most two decimal places")
    cents = parse_digits(m, 2)
    if src == dst:
        result = cents
    else:
        if not os.environ.get("RATES_CMD"):
            usage_error("the RATES_CMD environment variable is not set")
        rate = get_rate(src, dst)
        if rate is None:
            print('{"error": "RATE_UNAVAILABLE"}')
            sys.exit(1)
        # cents * rate(micro) = value * 1e8; round half up to cents
        result = (cents * rate + 500000) // 1000000
    print('{"amount": "%d.%02d", "currency": "%s"}' % (result // 100, result % 100, dst))


if __name__ == "__main__":
    main()
