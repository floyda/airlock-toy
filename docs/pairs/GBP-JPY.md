# GBP to JPY

This page describes how to turn pounds sterling into Japanese yen.

## Running it

Give `RATES_CMD` the path of the program that knows the rates, and then run `convert`:

```
RATES_CMD=/path/to/rates convert --from GBP --to JPY 2.50
```

Always write `--from` first, `--to` second and the amount last. The rates program is run once with `GBP` and `JPY` as arguments, and must finish within five seconds.

## Worked example

Imagine it prints `190.5`; the number is made up. For 2.50 pounds:

2.50 × 190.5 = 476.25

You get:

```
{"amount": "476.25", "currency": "JPY"}
```

## Rounding

Here the exact product is 476.250, which is already a whole number of cents, so rounding changes nothing. The answer is 476.25, with two decimals, as always. It is worth knowing that a trailing zero in the amount you type, as in `2.50`, makes no difference; `2.5` would have given the same result. Amounts with more than two decimals, like `2.505`, are refused as usage errors rather than rounded.

As a check on paper, 2 × 190.5 is 381 and 0.5 × 190.5 is 95.25, and 381 plus 95.25 is 476.25. The two routes agree, which is a handy habit when you want to be sure the program and your own sums say the same thing.

## When there is no rate

If the rates program gives no valid rate, there is nothing to multiply by. That is the case when it exits nonzero, when it prints something that does not match the rate format, when it cannot be launched, and when it overruns the five-second limit and is stopped. The line printed on standard output is:

```
{"error": "RATE_UNAVAILABLE"}
```

and the exit status is 1. For a mistake in the arguments themselves the status is 2, with the message sent to standard error.
