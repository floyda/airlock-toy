# EUR to GBP

How to change an amount in euros into pounds sterling with `convert`.

## Running it

The command line has a fixed shape: `--from`, a currency, `--to`, a currency, then the amount.

```
convert --from EUR --to GBP 19.99
```

Before running it, point the `RATES_CMD` environment variable at your rates program. `convert` starts that program once, passing `EUR` and `GBP` as its two arguments, and takes the rate from its standard output. Without `RATES_CMD` (or with it empty) the program refuses to run and exits with status 2.

## Worked example

Say the rates program prints `0.8575`. This figure is made up purely for illustration. For an amount of 19.99 the multiplication goes:

```
19.99 x 0.8575 = 17.141425
```

Rounded to two decimals that is 17.14, so the output is:

```
{"amount": "17.14", "currency": "GBP"}
```

The exit status is 0, and nothing goes to standard error.

## Rounding

Everything is computed with exact integer arithmetic, and the single rounding step happens at the end. Here the digits after the cent are 1425, far below one half, so the value rounds down to 17.14. The rule only gives way to rounding up when the leftover is half a cent or more: an exact half, like 0.125, goes up to 0.13, never to the even neighbour.

## When there is no rate

Whenever the rates program cannot supply a usable rate, you will see this single line on standard output:

```
{"error": "RATE_UNAVAILABLE"}
```

and the exit status will be 1. The cases are: the program returned a nonzero status, printed something that is not a plain number (for instance a negative number, an exponent, or two lines), could not be started at all, or was still running after five seconds and had to be stopped. A bad command line is different: that gives status 2 with a message on standard error and nothing on standard output.
