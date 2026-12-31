# CHF to JPY

This page covers converting Swiss francs into Japanese yen.

## Running it

Point `RATES_CMD` at the program that reports rates, then run `convert` with `--from`, `--to` and the amount, in that order:

```
RATES_CMD=/path/to/rates convert --from CHF --to JPY 8.88
```

The rates program runs once, receiving `CHF` and `JPY`. The amount may have up to twelve digits before the point and up to two after it.

## Worked example

Let the program print `170.125`, a rate made up for this page. For 8.88 francs:

8.88 × 170.125 = 1510.71

The line printed is:

```
{"amount": "1510.71", "currency": "JPY"}
```

## Rounding

Working it out: 8 × 170.125 is 1361, and 0.88 × 170.125 is 149.71, which add up to 1510.71. The product is exact at two decimals, so rounding leaves it alone. Notice that the rate itself has three decimals but the result still needs only two. No thousands separator is added, so a larger result would be printed as, say, `1510.71` and never as `1,510.71`.

To check such a result by hand, multiply the whole francs and the cents separately and add them, as done above. If the sum has more than two decimals, look only at the third one: five or more sends the cent up, and fewer leaves it. Strictly, an exact tie needs nothing after that five, but any digits after it also push the cent upward.

## When there is no rate

If the rates program does not hand back a valid rate, `convert` cannot convert. That includes a nonzero exit status, other output than a rate, a program that cannot be started, and a program still running when five seconds have passed. The printed line is:

```
{"error": "RATE_UNAVAILABLE"}
```

It appears on standard output and the exit status is 1. Errors in the arguments are handled differently, with exit status 2 and an explanation on standard error.
