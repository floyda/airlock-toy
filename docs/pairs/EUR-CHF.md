# EUR to CHF

Use this page when you want to convert euros into Swiss francs.

## Running it

```
convert --from EUR --to CHF 40
```

Put the currencies and the amount in this exact order. The environment variable `RATES_CMD` has to name the rates program; `convert` launches it a single time with the arguments `EUR` and `CHF`, then reads one number from its output. An unset or empty `RATES_CMD` is reported as a usage error with exit status 2.

An amount may be a whole number, as here, or carry one or two decimals. Anything else, like `40.001` or `-40`, is rejected before the rates program is started.

## Worked example

Let the rates program print `0.9625`. That is a made-up figure, not a real quote. For 40 euros:

```
40 x 0.9625 = 38.5
```

The product is already a whole number of cents, so there is nothing to round away. The program prints the value with two decimals:

```
{"amount": "38.50", "currency": "CHF"}
```

and finishes with status 0.

## Rounding

Because the multiplication is exact, a result like this one passes through unchanged apart from padding to two decimals. Rounding only matters when the exact product has more than two decimals. In that case the third decimal decides: below five rounds down, five or above rounds up, and a product ending exactly in a half cent, such as 0.125, is always taken up to 0.13.

## When there is no rate

Any failure to obtain a rate gives the same answer. On standard output you get

```
{"error": "RATE_UNAVAILABLE"}
```

and the process exits with status 1. The triggers are a nonzero exit from the rates program, output that is not a plain number, a program that cannot be started, and a program still running after five seconds. Nothing is written to standard error in these situations.
