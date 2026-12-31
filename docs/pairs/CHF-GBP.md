# CHF to GBP

Here is how to convert Swiss francs into pounds sterling.

## Running it

Set `RATES_CMD` to the rates program and write the command with its parts in the set order:

```
RATES_CMD=/path/to/rates convert --from CHF --to GBP 900
```

The rates program is started once, given `CHF` and then `GBP`. A rate it prints should look like `0.8765`: digits, and optionally a point with one to six more digits, then at most one newline.

## Worked example

Let it print `0.8765`, which I made up. For 900 francs:

900 × 0.8765 = 788.85

The output is:

```
{"amount": "788.85", "currency": "GBP"}
```

## Rounding

Since 900 × 0.8765 comes to exactly 788.85, the product already has two decimals and there is no remainder to round. The output equals the exact product. For comparison, with a rate of 0.87655 the product would be 788.895, an exact tie, and the printed amount would be 788.90, since a tie is rounded upward and the carry passes into the whole part when needed.

## When there is no rate

`convert` has no rate when the rates program ends with a nonzero status, prints text that is not a rate, cannot be started, or does not finish in five seconds. In that event it prints

```
{"error": "RATE_UNAVAILABLE"}
```

on standard output and exits with status 1. A rates program that is slow is stopped after the five seconds. Mistakes in how you call `convert`, such as a currency written in lowercase, give exit status 2 and a message on standard error.
