# USD to GBP

Use this page when you want pounds sterling from US dollars.

## Running it

Make `RATES_CMD` hold the path to the rates program, and call `convert` like this:

```
RATES_CMD=/path/to/rates convert --from USD --to GBP 300
```

`--from` comes first, then `--to`, then the amount. Since the currencies are different, `convert` launches the rates program once, passing `USD` and `GBP`. If `RATES_CMD` is unset or empty here, that is a usage error.

## Worked example

Let the rates program print `0.79125`, a number I made up. With 300 dollars:

300 × 0.79125 = 237.375

The line that comes out:

```
{"amount": "237.38", "currency": "GBP"}
```

## Rounding

This one is a true tie. The exact product, 237.375, sits exactly between 237.37 and 237.38. A calculation in floating point might land a hair below the tie and give 237.37, but `convert` works with exact integers, so it sees the tie as it is and applies the half-up rule: the result is 237.38. This is the behaviour to expect for every exact half, no matter how large the amount.

## When there is no rate

There are four ways to end up without a rate: the rates program exits nonzero, it prints something that is not a rate, it cannot be started at all, or it has not finished after five seconds and is stopped. The reply is always the same single line on standard output, together with exit status 1:

```
{"error": "RATE_UNAVAILABLE"}
```

Nothing is written to standard error in this case. Usage errors work differently and exit with status 2.
