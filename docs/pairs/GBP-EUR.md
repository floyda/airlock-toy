# GBP to EUR

A short guide to converting pounds sterling into euros with `convert`.

## Running it

Write the command with the source currency after `--from`, the target after `--to`, and the amount last:

```
convert --from GBP --to EUR 80
```

`convert` needs a rate from somewhere else, so `RATES_CMD` must name a rates program. Because pounds and euros are different currencies, `convert` runs `$RATES_CMD GBP EUR` a single time and uses the number it prints. An unset or empty `RATES_CMD` ends the run at once with a usage error and exit status 2.

## Worked example

Say the rates program answers `1.165`. I made this rate up; it is only there to show the sum. For 80 pounds:

```
80 x 1.165 = 93.2
```

The product has just one decimal, so no rounding is needed, and a trailing zero is added to reach two places. The program prints:

```
{"amount": "93.20", "currency": "EUR"}
```

and exits with status 0.

## Rounding

Rounding only matters when the exact product has more than two decimals. The product is computed with exact integer arithmetic, not floats, and is then rounded once. Anything under half a cent is dropped. Exactly half a cent goes up, so 93.205 would be printed as 93.21. Here the sum was already a round figure, so the printed result equals the exact product.

## When there is no rate

If the rates program cannot give a rate, you get this line on standard output:

```
{"error": "RATE_UNAVAILABLE"}
```

The exit status is 1. Reasons include a nonzero exit status from the rates program, text that is not a plain number such as `+1.165` or `1.165e0`, a program that does not exist or cannot be run, and a program that takes more than five seconds. Standard error is left empty.
