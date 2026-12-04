#!/usr/bin/env python3
"""convert: a currency converter. See spec/SPEC.md."""
import os
import re
import signal
import subprocess
import sys

CUR = re.compile(r"[A-Z]{3}")
AMOUNT = re.compile(r"(0|[1-9][0-9]{0,11})(?:\.([0-9]{1,2}))?")
RATE = re.compile(rb"(0|[1-9][0-9]{0,11})(?:\.([0-9]{1,6}))?")


def usage(msg):
    sys.stderr.write("convert: %s\nusage: convert --from <CUR> --to <CUR> <AMOUNT>\n" % msg)
    sys.exit(2)


def scaled(whole, frac, digits):
    """Number as an integer count of 10**-digits units."""
    whole = int(whole)
    frac = int(frac.ljust(digits, type(frac)(b"0") if isinstance(frac, bytes) else "0")) if frac else 0
    return whole * 10**digits + frac


def fmt(cents):
    return "%d.%02d" % divmod(cents, 100)


def emit(s, code):
    sys.stdout.write(s + "\n")
    sys.stdout.flush()
    sys.exit(code)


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
            pass
        try:
            p.kill()
            p.wait(timeout=1)
        except Exception:
            pass
        try:
            p.stdout.close()
        except Exception:
            pass
        return None
    except Exception:
        return None
    if p.returncode != 0:
        return None
    if out.endswith(b"\n"):
        out = out[:-1]
    m = RATE.fullmatch(out)
    if not m:
        return None
    return scaled(m.group(1), m.group(2), 6)


def main(argv):
    if len(argv) != 5 or argv[0] != "--from" or argv[2] != "--to":
        usage("wrong arguments")
    src, dst, amt = argv[1], argv[3], argv[4]
    if not CUR.fullmatch(src):
        usage("bad --from currency")
    if not CUR.fullmatch(dst):
        usage("bad --to currency")
    m = AMOUNT.fullmatch(amt)
    if not m:
        usage("bad amount")
    cents = scaled(m.group(1), m.group(2), 2)
    if src == dst:
        emit('{"amount": "%s", "currency": "%s"}' % (fmt(cents), dst), 0)
    cmd = os.environ.get("RATES_CMD")
    if not cmd:
        usage("RATES_CMD is not set")
    rate = get_rate(cmd, src, dst)
    if rate is None:
        emit('{"error": "RATE_UNAVAILABLE"}', 1)
    result = (cents * rate + 5 * 10**5) // 10**6
    emit('{"amount": "%s", "currency": "%s"}' % (fmt(result), dst), 0)


if __name__ == "__main__":
    main(sys.argv[1:])
