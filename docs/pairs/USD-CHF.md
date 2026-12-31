# USD to CHF

Read this page to convert US dollars into Swiss francs.

## Running it

Set `RATES_CMD` to an executable that reports rates, and run:

```
RATES_CMD=/path/to/rates convert --from USD --to CHF 1000
```

The three parts must appear in the order `--from`, `--to`, amount. The rates program is started once and given `USD` and `CHF` as its arguments. It should print a rate and exit with status 0.

## Worked example

Pretend the rates program prints `0.88149`; the figure is made up. For 1000 dollars:

1000 × 0.88149 = 881.49

Which gives:

```
{"amount": "881.49", "currency": "CHF"}
```

## Rounding

Here the multiplication by 1000 simply moves the decimal point, so the exact product already has only two decimals. There is nothing to round away, and the answer is printed as it stands. The rounding rule matters only when the product has more than two decimals. In those cases the value is cut to two places, with an exact half going up and anything else going to the nearer cent.

## When there is no rate

Without a rate, no conversion is possible. This is the situation when the rates program ends with a nonzero status, prints text that is not a valid rate, does not exist or cannot be executed, or is still going after five seconds. `convert` then prints

```
{"error": "RATE_UNAVAILABLE"}
```

on standard output and ends with status 1. It does not matter what the program wrote to standard error; that is ignored. Wrong arguments are handled apart, giving status 2 and a message on standard error.
