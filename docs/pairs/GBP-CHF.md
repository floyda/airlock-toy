# GBP to CHF

Here is how to get Swiss francs from an amount in pounds sterling.

## Running it

The command is:

```
convert --from GBP --to CHF 33.33
```

Put `--from` before `--to`, and the amount after both. As for the rate, `convert` asks the program named in the `RATES_CMD` environment variable. It starts that program exactly once, passing `GBP` and `CHF`, and uses the rate printed. If `RATES_CMD` is unset or empty, `convert` stops with a usage error, writes a sentence on standard error and exits with status 2.

## Worked example

Assume the rates program prints `1.1`, an invented figure. For 33.33 pounds:

```
33.33 x 1.1 = 36.663
```

Cut to cents this is 36.66, and what is left over is 0.003, or three tenths of a cent. That is below one half, so nothing is added. The program prints:

```
{"amount": "36.66", "currency": "CHF"}
```

and exits with status 0.

## Rounding

All the arithmetic is exact and done on whole numbers, so there is no float error. After multiplying, the result is rounded once to two decimals. If the leftover is under half a cent, it is dropped, as with 36.663 here. If it is exactly half a cent, the result goes up, so 36.665 would print as 36.67. If it is above half a cent, it also goes up.

## When there is no rate

When the rates program offers no usable rate, the program prints

```
{"error": "RATE_UNAVAILABLE"}
```

to standard output and exits with status 1. This covers a nonzero exit status, output that is not a plain number, a program that cannot be launched, and one that runs on past five seconds. Standard error stays empty.
