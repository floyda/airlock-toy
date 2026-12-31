# USD to EUR

Converting US dollars into euros with `convert`.

## Running it

```
convert --from USD --to EUR 7.77
```

First export `RATES_CMD` so that it holds the path to a rates program. When the currencies differ, `convert` runs `$RATES_CMD USD EUR` exactly once and reads the rate from standard output. If `RATES_CMD` is not set, or is an empty string, the command stops with a usage message and status 2.

## Worked example

Take a rate of `0.92`, which I made up for this example. With 7.77 dollars:

```
7.77 x 0.92 = 7.1484
```

The exact figure is 7.1484, so the part beyond the cents is 0.0084 of a cent unit, well short of a half. Wait, more simply: the third decimal is 8, which is above five, so the second decimal goes from 8 to 9 with a carry, and 7.1484 becomes 7.15. The program prints:

```
{"amount": "7.15", "currency": "EUR"}
```

Status 0 follows.

## Rounding

The sum is evaluated with exact integers, not floating point, so a product like this cannot drift by a hair in either direction. After that one rounding to two decimals is applied. Values past the half cent go up, values short of it go down, and a value sitting exactly on the half cent goes up too. So 7.1450 would give 7.15, and 7.1449 would give 7.14.

## When there is no rate

If the rates program does not give a proper rate, the output is

```
{"error": "RATE_UNAVAILABLE"}
```

with exit status 1. This is what you get for a nonzero exit status of the rates program, for output that is not a plain number (extra spaces, a plus sign, an exponent, a second blank line), for a program that will not start, and for one that is still going after five seconds. None of these write to standard error.
