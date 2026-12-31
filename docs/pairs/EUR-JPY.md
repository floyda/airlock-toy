# EUR to JPY

This page explains converting euros to Japanese yen.

## Running it

Write the command like this:

```
convert --from EUR --to JPY 0.5
```

The order of the arguments never changes. Also make sure `RATES_CMD` holds the path of an executable that can report rates. `convert` calls it with `EUR` and `JPY`, one time, and uses whatever plain number it prints. If the variable is missing the run ends with a usage error, status 2, before any rate is requested.

## Worked example

Imagine the rates program prints `160.25`, a number invented for this page. Converting half a euro:

```
0.5 x 160.25 = 80.125
```

Here the exact answer lies precisely halfway between 80.12 and 80.13. The rule is that exact halves round up, so the output is:

```
{"amount": "80.13", "currency": "JPY"}
```

Exit status 0.

## Rounding

Yen have no minor unit in everyday use, but `convert` does not special-case that: every result carries exactly two decimals, so you may see amounts such as `80.13` or `16025.00`. The product is exact, and a tie at the half cent always goes up, as the example shows. A result below one yen is written with a leading `0`, for example `0.13`, and large results have no thousands separators.

## When there is no rate

If no usable rate arrives, `convert` writes

```
{"error": "RATE_UNAVAILABLE"}
```

to standard output and exits with status 1. This happens when the rates program ends with a status other than zero, when its output is anything but a rate in plain notation, when the file named by `RATES_CMD` does not exist or cannot be launched, and when it runs past five seconds, at which point it is stopped. Standard error stays empty in all of these cases, because none of them counts as a usage error.
