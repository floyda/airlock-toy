# CHF to USD

Use `convert` to turn Swiss francs into US dollars as described below.

## Running it

Here is the call:

```
convert --from CHF --to USD 6.25
```

Keep to the order of the flags and put the amount last. The rate is read from a separate program whose path you place in `RATES_CMD`. `convert` starts it once as `CHF USD` and takes the number it prints as the rate. If `RATES_CMD` is not set, or is empty, the result is a usage error and status 2, with no output on standard output.

## Worked example

Let the rates program print `1.1125`. I picked this number; it is not a real quote. For 6.25 francs:

```
6.25 x 1.1125 = 6.953125
```

The first two decimals are 6.95, and the remainder is 0.003125 of a dollar, which is about a third of a cent. That is less than half a cent, so the result stays at 6.95. The program prints:

```
{"amount": "6.95", "currency": "USD"}
```

with exit status 0.

## Rounding

The multiplication is exact and uses integers, never floats, so a long product like 6.953125 keeps every digit until the final step. Then one rounding to two decimals is done. Less than a half cent is dropped, as above. Exactly half a cent is rounded up. More than half a cent is rounded up too. Only the final result is rounded, and never any step before it.

## When there is no rate

If the rates program fails to give a rate, `convert` prints

```
{"error": "RATE_UNAVAILABLE"}
```

on standard output and exits with status 1. A nonzero exit from the rates program, output that is not a valid rate, a program that will not start and a program that does not finish within five seconds are all handled this way. Nothing goes to standard error.
