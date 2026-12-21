#!/usr/bin/env python3
"""Convert an amount between currencies using an external rates command."""
import os
import re
import signal
import subprocess
import sys
import tempfile

USAGE = "convert --from XXX --to YYY AMOUNT"
CUR = re.compile(r"[A-Z]{3}\Z")
AMOUNT = re.compile(r"(0|[1-9][0-9]{0,11})(?:\.([0-9]{1,2}))?\Z")
RATE = re.compile(r"(0|[1-9][0-9]{0,11})(?:\.([0-9]{1,6}))?\n?\Z")


def usage(why):
    """Exit with a usage error that states why."""
    sys.stderr.write("Error: %s, so use the form: %s\n" % (why, USAGE))
    sys.exit(2)


def unavailable():
    """Report that no rate is available and exit."""
    sys.stdout.write('{"error": "RATE_UNAVAILABLE"}\n')
    sys.stdout.flush()
    sys.exit(1)


def scaled(m, places):
    """Return the matched number as an integer scaled by 10**places."""
    frac = (m.group(2) or "").ljust(places, "0")
    return int(m.group(1) + frac)


def fmt(cents):
    """Format an amount in cents as a decimal string."""
    return "%d.%02d" % divmod(cents, 100)


def get_rate(cmd, src, dst):
    """Run the rates command and return the rate match, or None."""
    with tempfile.TemporaryFile() as out:
        try:
            p = subprocess.Popen([cmd, src, dst], stdin=subprocess.DEVNULL,
                                 stdout=out, stderr=subprocess.DEVNULL,
                                 start_new_session=True)
        except (OSError, ValueError):
            return None
        try:
            rc = p.wait(timeout=5)
        except subprocess.TimeoutExpired:
            try:
                os.killpg(p.pid, signal.SIGKILL)
            except OSError:
                p.kill()
            p.wait()
            return None
        if rc != 0:
            return None
        out.seek(0)
        data = out.read(1000)
    return RATE.match(data.decode("latin-1"))


def main(argv):
    """Convert the amount given in argv and print the JSON result."""
    if len(argv) != 5 or argv[0] != "--from" or argv[2] != "--to":
        usage("the arguments must be --from CUR --to CUR AMOUNT in that order")
    src, dst, amt = argv[1], argv[3], argv[4]
    if not CUR.match(src):
        usage("the --from currency %s is not three capital letters" % ascii(src))
    if not CUR.match(dst):
        usage("the --to currency %s is not three capital letters" % ascii(dst))
    am = AMOUNT.match(amt)
    if not am:
        usage("the amount %s is not a plain number with at most two decimals" % ascii(amt))
    cents = scaled(am, 2)
    if src == dst:
        result = cents
    else:
        cmd = os.environ.get("RATES_CMD")
        if not cmd:
            usage("RATES_CMD is not set")
        rm = get_rate(cmd, src, dst)
        if not rm:
            unavailable()
        # cents * rate(micro) / 1e6, halves round up
        result = (cents * scaled(rm, 6) + 500000) // 1000000
    sys.stdout.write('{"amount": "%s", "currency": "%s"}\n' % (fmt(result), dst))


if __name__ == "__main__":
    main(sys.argv[1:])
