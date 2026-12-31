# GBP to EUR

This page deals with changing pounds sterling into euros.

## Running it

Place the path of your rates program in `RATES_CMD`, then run:

```
RATES_CMD=/path/to/rates convert --from GBP --to EUR 60
```

The currencies are written as three capital letters each. The rates program is called a single time with the arguments `GBP` and `EUR`, and its answer is read from standard output.

## Worked example

Say the program prints `1.1666`, a rate I invented. Converting 60 pounds:

60 × 1.1666 = 69.996

The result is:

```
{"amount": "70.00", "currency": "EUR"}
```

## Rounding

The exact product is 69.996. Rounding to two decimals means choosing between 69.99 and 70.00. The leftover 0.006 is more than half a cent, so the value rises to 70.00. Notice that the printed amount keeps both decimal digits, so you see `70.00` and not `70`. The whole part has no leading zeros and no thousands separators, which matters for larger sums.

## When there is no rate

When the rates program cannot supply a rate, `convert` says so in one line of JSON. This covers a nonzero exit status, output that is not a valid rate, a program that cannot be started, such as a path to a file that does not exist, and a program that has not finished within five seconds. The line is:

```
{"error": "RATE_UNAVAILABLE"}
```

It goes to standard output, and the exit status is 1. A usage error is not the same: it prints a sentence on standard error, leaves standard output empty, and exits with status 2.
