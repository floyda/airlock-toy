# USD to JPY

How to turn US dollars into Japanese yen using `convert`.

## Running it

Type the flags in the required order, with the amount at the end:

```
convert --from USD --to JPY 3.50
```

The rate comes from another program. Point `RATES_CMD` at it, for instance by exporting the variable in your shell. Because the two currencies differ, `convert` runs that program once, giving it `USD` and `JPY` as arguments, and takes the rate from its output. If the variable is unset or empty you will see a usage error and the status will be 2; the rates program is not started in that case.

## Worked example

Suppose the rates program prints `151.2`. That is an imaginary number chosen only for this page. For 3.50 dollars:

```
3.50 x 151.2 = 529.2
```

The product comes out with a single decimal, so there is nothing to cut off. Yet the output always has two decimals, so a zero is added at the end. The program prints:

```
{"amount": "529.20", "currency": "JPY"}
```

and the exit status is 0. Note that even though yen are normally written without decimals, `convert` always prints exactly two.

## Rounding

The result is computed exactly, without floating point, and only then rounded to two places. With a rate as large as 151.2 the product often needs no rounding at all, as here. When it does, the rule is the same as for every pair: below the half cent rounds down, and a value exactly on the half rounds up. For instance 529.205 would print as 529.21.

## When there is no rate

If no rate can be had, standard output gets exactly this line:

```
{"error": "RATE_UNAVAILABLE"}
```

and the exit status is 1. The triggers are a nonzero exit from the rates program, output that is not a valid rate, a program that cannot be started, and a run that lasts longer than five seconds. Nothing is printed on standard error in these cases.
