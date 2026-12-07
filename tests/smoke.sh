#!/bin/sh
# Smoke test: run after `sh build.sh`.
printf '#!/bin/sh\necho 0.125\n' > /tmp/_rate; chmod +x /tmp/_rate
RATES_CMD=/tmp/_rate out/bin/convert --from USD --to EUR 1 | grep -q '"0.13"' && echo ok
