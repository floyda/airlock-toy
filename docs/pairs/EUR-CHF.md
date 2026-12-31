# EUR to CHF

This page is about converting euros to Swiss francs.

## Running it

The command needs `RATES_CMD` to name an executable that knows the exchange rate. After that, write the options in the fixed order: source, target, amount.

```
RATES_CMD=/path/to/rates convert --from EUR --to CHF 45
```

Behind the scenes `convert` runs your rates program one time with the arguments `EUR` and `CHF`, and waits up to five seconds for it to finish.

## Worked example

Let the rates program print `0.9625`; I invented this rate. Converting 45 euros:

45 × 0.9625 = 43.3125

The output is:

```
{"amount": "43.31", "currency": "CHF"}
```

## Rounding

After the exact multiplication, 43.3125 has four decimals. Rounding keeps two. The part beyond the cents is 25 hundredths of a cent, well under a half, so it is dropped and the value stays at 43.31. If that remainder had been exactly 50 hundredths, as in 43.315, the result would have gone up to 43.32, because halves always round up. Rates with up to six decimals are accepted, and the arithmetic stays exact for all of them.

## When there is no rate

If the rates program exits with anything but zero, prints junk instead of a rate, is missing, or runs past five seconds, `convert` has no rate to use. It then prints the following line on standard output and exits with status 1:

```
{"error": "RATE_UNAVAILABLE"}
```

This is not the same as a usage error. Those come with exit status 2, a sentence on standard error, and nothing at all on standard output.
