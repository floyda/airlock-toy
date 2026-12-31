# USD to EUR

This page shows how to turn US dollars into euros.

## Running it

Export or prefix `RATES_CMD` with the location of your rates program and run `convert` with the options in order:

```
RATES_CMD=/path/to/rates convert --from USD --to EUR 19.99
```

The amount is a plain number with no sign and at most two decimals. The rates program is invoked once, with `USD` as its first argument and `EUR` as its second.

## Worked example

Suppose that program prints `0.923`, a rate made up for this example. For 19.99 dollars:

19.99 × 0.923 = 18.45077

The result is:

```
{"amount": "18.45", "currency": "EUR"}
```

## Rounding

Multiplying exactly gives 18.45077. To reach two decimals we look at what follows 18.45, which is 0.00077. That is far below half a cent, so the figure is rounded down to 18.45. The rule for exact halves, which is to round up, does not come into play here, because this product is not a tie. Ties only occur when the remainder is exactly 0.005 of a unit, as with 18.455.

## When there is no rate

No rate is available when the rates program returns a nonzero exit status, writes something other than a valid rate on standard output, cannot be started, or fails to finish within five seconds, at which point it is stopped. In all of these situations `convert` prints:

```
{"error": "RATE_UNAVAILABLE"}
```

on standard output and exits with status 1. Command-line mistakes, by contrast, give exit status 2 and a short explanation on standard error.
