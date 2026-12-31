# GBP to CHF

Use this page for converting pounds sterling into Swiss francs.

## Running it

Start by pointing `RATES_CMD` at your rates program. The call is then:

```
RATES_CMD=/path/to/rates convert --from GBP --to CHF 33.33
```

The rates program is launched exactly once and is told `GBP` and `CHF`. Whatever it writes to standard error is ignored; only standard output and the exit status count.

## Worked example

Let the program print `1.1`, a rate made up for this page. For 33.33 pounds:

33.33 × 1.1 = 36.663

The printed line:

```
{"amount": "36.66", "currency": "CHF"}
```

## Rounding

The exact product 36.663 has a third decimal of 3. That is less than a half, so the value is rounded down to 36.66. A rate such as `1.1` is accepted with a single decimal; rates need not have six. Whatever length they have, the multiplication is carried out with whole numbers, so the digits we see here are exactly the true ones, and no rounding error can creep in before the final step.

## When there is no rate

If no rate can be had, the result is an error line and not a number. The triggers are a nonzero exit status from the rates program, standard output that is not a proper rate, a program that cannot be started, and a run that lasts beyond five seconds. This is what appears on standard output:

```
{"error": "RATE_UNAVAILABLE"}
```

The exit status is 1. Usage errors are separate and exit with status 2 after writing a message to standard error.
