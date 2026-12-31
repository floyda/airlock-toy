# EUR to USD

This page covers turning euros into US dollars with `convert`.

## Running it

Give the source currency after `--from`, the target after `--to`, and then the amount, always in that order:

```
convert --from EUR --to USD 12.34
```

The program needs to know where to get a rate. Set the environment variable `RATES_CMD` to the path of a rates program before you call it. `convert` runs that program with two arguments, `EUR` and `USD`, and reads the rate from what it prints. If `RATES_CMD` is unset or empty, you get a usage error and exit status 2.

## Worked example

Suppose the rates program answers `1.0875` for this pair. That number is invented for the example and is not a market quote. With an amount of 12.34 the sum is:

```
12.34 x 1.0875 = 13.41975
```

The result is then rounded to two decimal places, which gives 13.42. The program prints:

```
{"amount": "13.42", "currency": "USD"}
```

and exits with status 0. The `currency` member is always the `--to` currency, here USD.

## Rounding

The product is worked out exactly, with whole numbers and no floating point, so there are no stray binary errors. Only the last step rounds. In the example the dropped part is 0.00975 of a dollar, which is nearer to a whole cent up than down, so the cent goes up. If the dropped part were exactly half a cent, the result would round up as well, so 0.125 would become 0.13.

## When there is no rate

If the rates program fails, `convert` cannot answer. That covers a nonzero exit status, output that is not a plain number, a program that cannot be started, and one that takes longer than five seconds. In every one of these cases the program prints this on standard output:

```
{"error": "RATE_UNAVAILABLE"}
```

and exits with status 1. This is not a usage error, so nothing is written to standard error.
