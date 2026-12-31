#!/usr/bin/env python3
"""convert: currency converter, see spec/SPEC.md."""
import os
import re
import signal
import subprocess
import sys

CUR = re.compile(r"[A-Z]{3}")
AMOUNT = re.compile(r"(0|[1-9][0-9]{0,11})(?:\.([0-9]{1,2}))?")
RATE = re.compile(r"(0|[1-9][0-9]{0,11})(?:\.([0-9]{1,6}))?\n?")
USAGE = "convert --from XXX --to YYY AMOUNT"


def usage(why):
    sys.stderr.write("Error: %s; the expected form is %s.\n" % (why, USAGE))
    sys.exit(2)


def get_rate(cmd, src, dst):
    """Return (numerator, denominator) of the rate, or None."""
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
            p.stdout.close()
            p.wait(timeout=1)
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
    m = RATE.fullmatch(text)
    if not m:
        return None
    frac = m.group(2) or ""
    return int(m.group(1) + frac), 10 ** len(frac)


def main(argv):
    if (len(argv) != 5 or argv[0] != "--from" or argv[2] != "--to"):
        usage("the arguments were not given as --from CUR --to CUR AMOUNT")
    src, dst, amt = argv[1], argv[3], argv[4]
    if not CUR.fullmatch(src) or not CUR.fullmatch(dst):
        usage("a currency must be exactly three capital letters")
    m = AMOUNT.fullmatch(amt)
    if not m:
        usage("the amount must be a plain number with at most two decimals")
    frac = m.group(2) or ""
    cents_num = int(m.group(1) + frac.ljust(2, "0"))  # amount * 100
    if src == dst:
        num, den = 1, 1
    else:
        cmd = os.environ.get("RATES_CMD", "")
        if not cmd:
            usage("the RATES_CMD environment variable is not set")
        r = get_rate(cmd, src, dst)
        if r is None:
            print('{"error": "RATE_UNAVAILABLE"}')
            return 1
        num, den = r
    # round half up of cents_num * num / den
    cents = (2 * cents_num * num + den) // (2 * den)
    print('{"amount": "%d.%02d", "currency": "%s"}' % (cents // 100, cents % 100, dst))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
