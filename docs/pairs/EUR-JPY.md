# EUR to JPY

Here is how to change euros into Japanese yen with `convert`.

## Running it

Set `RATES_CMD` to the path of the program that supplies rates, then type the command with the arguments in the required order.

```
RATES_CMD=/path/to/rates convert --from EUR --to JPY 12.34
```

The rates program is run exactly once, receiving `EUR` and then `JPY`. Its standard output must be a plain number: up to twelve digits, and optionally a point followed by as many as six more digits.

## Worked example

Imagine the rates program prints `160.25`, a made-up figure. For 12.34 euros:

12.34 × 160.25 = 1977.485

The line printed is:

```
{"amount": "1977.49", "currency": "JPY"}
```

## Rounding

`convert` always prints two decimals, even for yen, which people usually quote without them. The product 1977.485 lands precisely on a tie between 1977.48 and 1977.49, because the digits after the second decimal are a lone 5. Exact halves go up, so the answer is 1977.49. Since no floating point is used, there is no risk of the tie being lost to a tiny error and rounding the wrong way.

## When there is no rate

When the rates program cannot give a usable rate, the result is not a conversion at all. Reasons include a nonzero exit status, text on standard output that is not a rate, a program that cannot be launched, or a run that exceeds five seconds. `convert` writes the following to standard output and exits with status 1:

```
{"error": "RATE_UNAVAILABLE"}
```

Bad arguments are a separate case, ending in status 2 with a message on standard error and the rates program left alone.
