# CHF to JPY

This is the page for turning Swiss francs into Japanese yen with `convert`.

## Running it

Use this form:

```
convert --from CHF --to JPY 8.45
```

The two flags come first, in that order, and the amount ends the line. Next, make `RATES_CMD` point at a rates program. `convert` runs it once with the arguments `CHF` and `JPY`, and reads the rate from its standard output. Should `RATES_CMD` be unset or empty, the run fails as a usage error, with status 2 and a message on standard error.

## Worked example

Let the rates program print `170.125`. The figure is made up and is not a market rate. For 8.45 francs:

```
8.45 x 170.125 = 1437.55625
```

The first two decimals give 1437.55, and the remainder is 0.00625, or 0.625 of a cent. That is more than half a cent, so the result goes up to 1437.56. The program prints:

```
{"amount": "1437.56", "currency": "JPY"}
```

and the exit status is 0.

## Rounding

Rates may have up to six decimals, and amounts up to two, so the exact product can have up to eight. `convert` keeps all of them while multiplying, using whole numbers, and rounds once at the end. A tail below half a cent is cut off, a tail of exactly half a cent is rounded up, and a larger tail is rounded up as well. In the example above the tail is 0.625 of a cent, so it is rounded up.

## When there is no rate

If the rates program gives no usable rate, `convert` prints this line on standard output:

```
{"error": "RATE_UNAVAILABLE"}
```

and exits with status 1. This happens when the rates program exits with a nonzero status, prints something that is not a plain rate, cannot be started, or has not finished after five seconds. The usage-error path is not taken, so nothing is written to standard error.
