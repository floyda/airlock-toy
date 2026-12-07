#!/bin/sh
# Basic smoke tests: sh tests/run.sh (after sh build.sh)
cd "$(dirname "$0")/.." || exit 1
export RATES_CMD=$PWD/tests/rates_ok.sh
out=$(RATE=0.125 out/bin/convert --from USD --to EUR 1)
[ "$out" = '{"amount": "0.13", "currency": "EUR"}' ] || { echo FAIL rounding; exit 1; }
RATE=01.5 out/bin/convert --from USD --to EUR 1 >/dev/null; [ $? = 1 ] || { echo FAIL badrate; exit 1; }
out/bin/convert --from USD --to EUR 1.234 >/dev/null 2>&1; [ $? = 2 ] || { echo FAIL usage; exit 1; }
echo ok
