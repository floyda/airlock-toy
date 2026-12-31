# CHF to EUR

This page is for anyone converting Swiss francs into euros.

## Running it

Export `RATES_CMD` with the path to your rates program, or put it in front of the command, and run:

```
RATES_CMD=/path/to/rates convert --from CHF --to EUR 0.50
```

The rates program is run once, with `CHF` and `EUR`. If `RATES_CMD` is missing or empty while the two currencies differ, that counts as a usage error, not a missing rate.

## Worked example

Assume the program prints `1.0455`; I made this rate up. For half a franc:

0.50 × 1.0455 = 0.52275

The result:

```
{"amount": "0.52", "currency": "EUR"}
```

## Rounding

The exact product is 0.52275. Past the two kept decimals the remainder is 0.00275, which is below the half-cent mark of 0.005, so the result rounds down to 0.52. Small results like this keep their leading `0` before the point, and a result below half a cent would be printed as `0.00`, not as an empty string.

A quick check you can do yourself: move the decimal point of the rate two places to the right and compare with the cents. Here 1.0455 halved gives 0.52275, so the cents figure is 52 with a small tail, and a tail under one half never changes the 52. Doing this by hand is a good way to confirm the output.

## When there is no rate

The conversion fails with no rate when the rates program exits with a status other than zero, prints something that is not a valid rate, cannot be started, or has not finished after five seconds. The program prints this line on standard output:

```
{"error": "RATE_UNAVAILABLE"}
```

and exits with status 1. Nothing goes to standard error. Compare that with a usage error, which exits with status 2, prints a sentence on standard error, and leaves standard output empty.
