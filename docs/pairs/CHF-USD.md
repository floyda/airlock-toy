# CHF to USD

This page shows how to change Swiss francs into US dollars.

## Running it

Tell `convert` where the rates program lives by setting `RATES_CMD`, then run:

```
RATES_CMD=/path/to/rates convert --from CHF --to USD 15
```

Currencies are three capital letters, and the amount is a plain number. The rates program is run one time with `CHF` and `USD`, and its standard output is read as the rate.

## Worked example

Suppose the rate printed is `1.135`, a figure I invented. For 15 francs:

15 × 1.135 = 17.025

The program answers:

```
{"amount": "17.03", "currency": "USD"}
```

## Rounding

This product is another exact tie: 17.025 lies exactly between 17.02 and 17.03. Because halves are rounded up, the printed amount is 17.03. Many tools that use binary floating point would show 17.02 here, because 17.025 cannot be stored exactly in binary. `convert` avoids that by doing the arithmetic on whole numbers, so the tie is seen correctly and resolved upward every time.

By hand, 10 × 1.135 is 11.35 and 5 × 1.135 is 5.675, and 11.35 plus 5.675 gives 17.025 once more. Seeing the tie appear in your own sum tells you in advance that the program will round it upward to 17.03.

## When there is no rate

A missing rate means the rates program failed to supply one. The program may have exited with a nonzero status, printed anything but a valid rate, been impossible to start, or run for more than five seconds. For all of these `convert` prints

```
{"error": "RATE_UNAVAILABLE"}
```

on standard output, with exit status 1. If the trouble is instead with the arguments you typed, you get exit status 2, a message on standard error, and an empty standard output; the rates program is not run at all.
