# GBP to JPY

This page explains how to change pounds sterling into Japanese yen with `convert`.

## Running it

Run it like this:

```
convert --from GBP --to JPY 12.5
```

The flags and the amount always go in that order. The rate is not built in. You supply it through `RATES_CMD`, which has to be the path of an executable. `convert` calls it once, as `GBP JPY`, and reads one number from its standard output. Leave `RATES_CMD` unset, or set it to an empty string, and `convert` complains on standard error and exits with status 2 without running anything.

## Worked example

Let us say the rates program prints `190.5`. It is a made-up value for illustration only. For 12.5 pounds:

```
12.5 x 190.5 = 2381.25
```

The product has exactly two decimals, so it is kept as it is. The program prints:

```
{"amount": "2381.25", "currency": "JPY"}
```

with exit status 0. The number is written with no thousands separator, so it is 2381.25 and not 2,381.25.

## Rounding

With this pair the rate is big, so the product grows quickly, but the rule stays the same. The exact product is rounded to two places once, using exact integers. A tail below half a cent is discarded, and a tail of exactly half a cent is rounded upward. In this example the product already has two decimals, so no rounding takes place and the printed figure is exact.

## When there is no rate

If the rates program does not provide a rate, `convert` prints

```
{"error": "RATE_UNAVAILABLE"}
```

on standard output and exits with status 1. The causes are a status other than 0 from the rates program, output that is not a valid rate, a program that cannot be started, and a program that has not finished after five seconds. Standard error is empty because this is not a usage error.
