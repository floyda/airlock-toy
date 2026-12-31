# USD to CHF

Use this page when you want Swiss francs for a sum in US dollars.

## Running it

The call looks like this:

```
convert --from USD --to CHF 15.55
```

`--from` comes first, then `--to`, then the amount. You must also tell `convert` where to find rates: set `RATES_CMD` to the path of a program. For this pair `convert` runs it once as `USD CHF`, and reads the rate it writes out. When `RATES_CMD` is not set, or is set to nothing, the result is a usage error with status 2, and no rates program is run.

## Worked example

Let the rates program print `0.884`. This value is made up for the example. For 15.55 dollars the sum is:

```
15.55 x 0.884 = 13.7462
```

Keeping two decimals gives 13.74, and the part left over is 0.0062 of a franc. Since 0.62 of a cent is more than half of one, the result goes up to 13.75. The program prints:

```
{"amount": "13.75", "currency": "CHF"}
```

with exit status 0.

## Rounding

No floating point is used. The amount and the rate are treated as exact decimal numbers, multiplied, and rounded one time. A leftover under half a cent is dropped, a leftover of exactly half a cent is rounded up, and a leftover above half a cent is rounded up as well. So only the case of less than half is rounded down; 13.7449 would be 13.74.

## When there is no rate

When the rates program gives nothing usable, `convert` prints

```
{"error": "RATE_UNAVAILABLE"}
```

on standard output and exits with status 1. A nonzero exit from the rates program, a printed value that is not a plain rate, a program that cannot be started and a program that is still running after five seconds all count. The message is not a usage error and standard error stays empty.
