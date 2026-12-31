# EUR to USD

This page covers turning euros into US dollars with `convert`.

## Running it

Give the source currency after `--from`, the target after `--to`, and then the amount. The order is fixed, so nothing may come before `--from` or between the pieces. Because the two currencies differ, `convert` needs the `RATES_CMD` environment variable to name a program that reports the rate.

```
RATES_CMD=/path/to/rates convert --from EUR --to USD 250
```

`convert` starts that program once, with the two arguments `EUR` and `USD`, and reads the rate from what it prints.

## Worked example

Suppose the rates program prints `1.0825`, a rate I made up for this page. You ask for 250 euros.

250 × 1.0825 = 270.625

The program prints one line of JSON:

```
{"amount": "270.63", "currency": "USD"}
```

## Rounding

The product is worked out exactly, never in floating point, and only then cut to two decimals. In this example the third decimal is a 5 with nothing after it, so the value sits exactly halfway between 270.62 and 270.63. A tie like that always goes up, which gives 270.63. Had the product been 270.6249, it would have gone down to 270.62.

## When there is no rate

If the rates program exits with a nonzero status, prints something that is not a valid rate, cannot be started, or takes longer than five seconds, there is no rate. Then `convert` prints this line on standard output and exits with status 1:

```
{"error": "RATE_UNAVAILABLE"}
```

A malformed command line is a different matter. It gets a message on standard error and status 2, and the rates program is never started.
