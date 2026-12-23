# Using convert

```
convert --from <CUR> --to <CUR> <AMOUNT>
```

The arguments come in exactly this order. A currency is three capital letters
(`USD`). An amount is a plain number with up to 12 whole digits and at most two
decimal places (`10`, `0.5`, `12.34`).

Set `RATES_CMD` to the path of a program that `convert` runs as
`$RATES_CMD <FROM> <TO>`. It must print the rate (for example `1.17`) on standard
output and exit with status 0. `convert` waits up to 5 seconds for it.

Build with `sh build.sh`; the program is `out/bin/convert`.

## Examples

In these examples `RATES_CMD` is a program that prints `1.17`.

### Success

```
$ RATES_CMD=/path/to/rates out/bin/convert --from USD --to EUR 10
{"amount": "11.70", "currency": "EUR"}
```

Exit status 0. The result is rounded to two decimals, halves up.

### Same currency

```
$ out/bin/convert --from USD --to USD 10
{"amount": "10.00", "currency": "USD"}
```

Exit status 0. The amount is unchanged and the rates command is not run, so
`RATES_CMD` is not needed.

### No rate

```
$ RATES_CMD=/nonexistent out/bin/convert --from USD --to EUR 10
{"error": "RATE_UNAVAILABLE"}
```

Exit status 1. This happens when the rates command fails, prints something that
is not a rate, cannot be started, or takes longer than 5 seconds.

### Usage error

```
$ out/bin/convert --from USD --to EUR -1
Error: the amount is not a valid plain number; expected form: convert --from XXX --to YYY AMOUNT
```

Exit status 2. The message goes to standard error, nothing goes to standard
output, and the rates command is not run. Wrong arguments, a bad currency or
amount, or an unset or empty `RATES_CMD` (when the currencies differ) all give
this result.
