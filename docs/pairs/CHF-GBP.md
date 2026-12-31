# CHF to GBP

This page covers converting Swiss francs to pounds sterling with `convert`.

## Running it

The command line is:

```
convert --from CHF --to GBP 0.45
```

Always write `--from` first, then `--to`, then the amount. A rates program must be named in the `RATES_CMD` environment variable. Because the currencies differ, `convert` runs that program once with `CHF` and `GBP` as its two arguments, and the number it prints is the rate. When `RATES_CMD` is unset or empty, `convert` writes a message to standard error and exits with status 2, and the rates program is not run.

## Worked example

Imagine the rates program prints `0.875`. It is an invented rate. For 0.45 francs:

```
0.45 x 0.875 = 0.39375
```

The first two decimals are 0.39, and what remains is 0.00375 of a pound, which is 0.375 of a cent. That is under half a cent, so the result is not raised. The program prints:

```
{"amount": "0.39", "currency": "GBP"}
```

and exits with status 0. A whole part of zero is printed as a single `0`.

## Rounding

Small amounts show the rule clearly. The exact product is found with integers, and only then reduced to two decimals. Under half a cent is dropped, as in this case. Exactly half a cent goes up, so 0.385 would print as 0.39. Since every step before the last is exact, the answer never depends on binary floating point.

## When there is no rate

When no rate is available, the output on standard output is

```
{"error": "RATE_UNAVAILABLE"}
```

and the exit status is 1. This applies to a nonzero exit of the rates program, to output that is not a plain rate, to a program that cannot be started, and to one that is still running after five seconds. Standard error stays empty.
