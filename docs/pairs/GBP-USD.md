# GBP to USD

Notes on converting British pounds into US dollars with `convert`.

## Running it

An example call:

```
convert --from GBP --to USD 0.99
```

Keep the order: `--from`, the source code, `--to`, the target code, then the amount. The amount may have up to twelve whole digits and up to two decimals. Next, `RATES_CMD` must hold the path of a rates program. `convert` runs it once with `GBP` and `USD` as arguments. If the variable is missing or empty, the outcome is a usage error: a message on standard error, nothing on standard output, and status 2.

## Worked example

Imagine the rates program prints `1.27`, a number I invented. For 0.99 pounds:

```
0.99 x 1.27 = 1.2573
```

The first two decimals give 1.25, and the leftover is 0.0073 of a dollar, which is 0.73 of a cent. That is above the half-cent line, so the cent rises and the answer is 1.26. The program prints:

```
{"amount": "1.26", "currency": "USD"}
```

Exit status is 0.

## Rounding

The product is found exactly, with no floating point involved. One rounding step follows, to two decimals. Less than half a cent is dropped, and half a cent or more goes up. So here 1.2573 becomes 1.26, while 1.2549 would have become 1.25 and 1.255 would have become 1.26.

## When there is no rate

In the absence of a rate, standard output receives:

```
{"error": "RATE_UNAVAILABLE"}
```

and the exit status is 1. That happens if the rates program returns a nonzero status, prints anything that is not a proper rate (a leading space, a leading zero before another digit, two newlines), cannot be started, or has not finished in five seconds, in which case it is stopped. No usage message appears and standard error stays quiet.
