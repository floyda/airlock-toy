# GBP to USD

Follow this page to convert British pounds into US dollars.

## Running it

Name the rates program in `RATES_CMD` and invoke `convert` with the options in order:

```
RATES_CMD=/path/to/rates convert --from GBP --to USD 7.25
```

Only one rates run happens per conversion, and it receives `GBP` followed by `USD`. The rate it prints can have up to twelve digits before the point and up to six after it.

## Worked example

Let the program print `1.27`; this is a made-up rate. For 7.25 pounds:

7.25 × 1.27 = 9.2075

Output:

```
{"amount": "9.21", "currency": "USD"}
```

## Rounding

The exact product is 9.2075. The first two decimals are 20, and the remainder is 0.0075, which is above half a cent (0.005). So the value moves up to 9.21. Had the remainder been only 0.0025, the answer would have been 9.20. And a remainder of exactly 0.005 would also have gone up, since ties round upward.

You can verify the figure on paper: 7 × 1.27 is 8.89, and 0.25 × 1.27 is 0.3175, so together they make 9.2075 again. Only after that exact total is known does the cut to cents happen, and the printed amount never shows more than two decimals, whatever the rate looked like.

## When there is no rate

`convert` gives up on the conversion when the rates program has no rate for it. The program counts as having none if it exits with a nonzero status, prints anything on standard output other than a rate, cannot be started, or is not done after five seconds. In every such case, standard output receives

```
{"error": "RATE_UNAVAILABLE"}
```

and the exit status is 1. Standard error stays empty. If instead the command line is wrong, the exit status is 2 and the explanation appears on standard error.
