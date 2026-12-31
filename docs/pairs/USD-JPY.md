# USD to JPY

This is the page for converting US dollars into Japanese yen.

## Running it

First tell `convert` where to find the rates program through `RATES_CMD`. Then give the arguments in the required sequence:

```
RATES_CMD=/path/to/rates convert --from USD --to JPY 0.75
```

An amount may be as small as `0.01` and may have a whole part of `0` but no other leading zeros. The rates program is run once, as `<RATES_CMD> USD JPY`.

## Worked example

Assume the program prints `149.5`, a rate invented for this page. For 0.75 dollars:

0.75 × 149.5 = 112.125

The output:

```
{"amount": "112.13", "currency": "JPY"}
```

## Rounding

The product, 112.125, has three decimals and ends in a 5 with nothing after it, so it is a tie between 112.12 and 112.13. The half-up rule picks 112.13. Yen are normally quoted in whole numbers, but `convert` does not special-case any currency: the answer always carries exactly two decimals, and the same rounding applies to every target.

## When there is no rate

If the rates program gives no usable rate, `convert` reports it instead of guessing. That happens on any nonzero exit status, on standard output that is not a rate (for instance with a leading plus sign, an exponent, or two trailing newlines), when the program cannot be started, and when it runs longer than five seconds. What you get is:

```
{"error": "RATE_UNAVAILABLE"}
```

printed on standard output, with exit status 1. By contrast, a bad option or a malformed amount leads to a message on standard error and exit status 2.
