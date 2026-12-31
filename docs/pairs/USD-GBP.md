# USD to GBP

This page is about changing US dollars into pounds sterling with `convert`.

## Running it

The command line has a fixed shape. The source currency follows `--from`, the target follows `--to`, and the amount comes last:

```
convert --from USD --to GBP 250
```

Before you call it, put the path of a rates program in the `RATES_CMD` environment variable. `convert` starts that program one time with the two arguments `USD` and `GBP`, and the rate is whatever plain number it writes to standard output. A missing or empty `RATES_CMD` is a usage error, which means exit status 2 and a message on standard error.

## Worked example

Pretend the rates program prints `0.7925`. I invented that number, so do not treat it as a quote. For 250 dollars:

```
250 x 0.7925 = 198.125
```

The product has three decimals, one more than we can show. It ends in a 5 with nothing after it, so it sits exactly on the midpoint between 198.12 and 198.13. The program prints:

```
{"amount": "198.13", "currency": "GBP"}
```

and exits with status 0.

## Rounding

Multiplication is done exactly, using whole numbers, and rounding happens once at the very end. The rule for a tie is to round up, which is why 198.125 becomes 198.13 and not 198.12. A value below the midpoint, such as 198.1249, is cut down to 198.12, and anything above it goes up.

## When there is no rate

Whenever the rates program gives no usable rate, `convert` writes this single line to standard output:

```
{"error": "RATE_UNAVAILABLE"}
```

The exit status is 1. Four things lead there: the rates program exits with a nonzero status, it prints something that is not a valid rate, it cannot be launched at all, or it runs past five seconds and is stopped. This is deliberately not treated as a usage error, so the exit status is not 2.
