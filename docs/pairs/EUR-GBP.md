# EUR to GBP

This page explains how to convert euros into pounds sterling.

## Running it

Point the `RATES_CMD` environment variable at your rates program, then call `convert` with `--from EUR --to GBP` and the amount, in that order.

```
RATES_CMD=/path/to/rates convert --from EUR --to GBP 80.50
```

The amount may have at most two decimals. The rates program is started a single time and is handed `EUR` and `GBP` as its two arguments. Whatever it prints on standard output, if it is a proper rate, becomes the multiplier.

## Worked example

Say the rates program answers `0.8432`. This figure is invented for illustration. With 80.50 euros:

80.50 × 0.8432 = 67.8776

`convert` answers:

```
{"amount": "67.88", "currency": "GBP"}
```

## Rounding

The multiplication is exact, so 67.8776 is known to the last digit before any rounding happens. Only then is it reduced to two decimals. The digits after the second place are 76, which is more than half a cent, so the result goes up to 67.88. Only an exact tie, such as 67.875, is pushed upward by the half-up rule; anything below the tie goes down.

## When there is no rate

Should the rates program fail, `convert` cannot go on. That covers a nonzero exit status, output that is not a rate, a program that will not start, and one still running after five seconds. In each case you see this on standard output, and the exit status is 1:

```
{"error": "RATE_UNAVAILABLE"}
```

Mistakes in the command line itself, such as a lowercase currency code, are reported differently: a sentence on standard error and exit status 2, with nothing on standard output.
