# Using convert

```
convert --from <CUR> --to <CUR> <AMOUNT>
```

The arguments must come in this order. A currency is three capital letters (`USD`). An amount is a plain number with up to 12 whole digits and up to 2 decimals (`10`, `0.5`, `12.34`).

When the currencies differ, set `RATES_CMD` to the path of a program that `convert` runs as `$RATES_CMD <FROM> <TO>`. It must print the rate (for example `1.17`) and exit 0. It has 5 seconds.

## Success

```
$ RATES_CMD=./rates convert --from USD --to EUR 10
{"amount": "11.70", "currency": "EUR"}
```
Exit status 0.

## Same currency

The amount is printed with two decimals and the rates command is not run.

```
$ convert --from USD --to USD 10
{"amount": "10.00", "currency": "USD"}
```
Exit status 0.

## No rate

The rates command failed, printed something that is not a rate, could not be started, or took longer than 5 seconds.

```
$ RATES_CMD=/nonexistent convert --from USD --to EUR 10
{"error": "RATE_UNAVAILABLE"}
```
Exit status 1.

## Usage error

Wrong arguments, a bad currency or amount, or `RATES_CMD` unset or empty for different currencies. A message goes to standard error, nothing to standard output.

```
$ convert --from usd --to EUR 10
The --from currency must be exactly three capital letters. Expected form: convert --from XXX --to YYY AMOUNT
```
Exit status 2.
