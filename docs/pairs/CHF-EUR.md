# CHF to EUR

This page shows how to convert Swiss francs into euros with `convert`.

## Running it

A typical call:

```
convert --from CHF --to EUR 1000
```

The order is fixed: `--from`, a currency, `--to`, a currency, and the amount. Before the call, set the environment variable `RATES_CMD` to the path of your rates program. For this pair `convert` runs it one time with the arguments `CHF` and `EUR`, then reads the rate from what it prints. When the variable is unset or empty, you get a usage error, status 2, and the rates program is never started.

## Worked example

Suppose the rates program prints `1.04`. This number is made up for the example. For 1000 francs:

```
1000 x 1.04 = 1040
```

The product is a whole number, so nothing needs rounding. The output still shows two decimals, so `.00` is added. The program prints:

```
{"amount": "1040.00", "currency": "EUR"}
```

and exits with status 0.

## Rounding

The product is calculated exactly and rounded just once, at the end, to two decimals. Parts below half a cent are dropped, and parts of half a cent or more are carried up. Because 1000 times 1.04 has no fractional cents, the result here is exact. If the rate had been 1.0449 and the amount 1 franc, the product 1.0449 would have been rounded down to 1.04, and a rate of 1.045 would have given 1.05.

## When there is no rate

If there is no rate to be had, standard output shows

```
{"error": "RATE_UNAVAILABLE"}
```

and the exit status is 1. The cases are: the rates program exits with a nonzero status; it prints something other than a plain rate; it cannot be started, for instance because the path is wrong; or it is still running after five seconds and gets stopped. Standard error is left empty, since this is not a usage error.
