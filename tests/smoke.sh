#!/bin/sh
# Quick smoke test: run after `sh build.sh`.
printf '#!/bin/sh\necho 0.125\n' > /tmp/_rate.sh; chmod +x /tmp/_rate.sh
RATES_CMD=/tmp/_rate.sh out/bin/convert --from USD --to EUR 1   # expect 0.13
out/bin/convert --from USD --to USD 5                           # expect 5.00
out/bin/convert --from usd --to USD 5; echo "exit $?"           # expect 2
