#!/usr/bin/env bash
# MOVE TO: skills/obs-stack/scripts/load.sh  (mode 100755, criterion 9)
# Usage: load.sh <base-url> <seconds> <rps>      e.g. load.sh http://127.0.0.1:8080 240 10
# TODO: set -uo pipefail; not exactly 3 args, or seconds/rps not positive integers -> usage on stderr, exit 2
# TODO: for <seconds>, about <rps> requests per second, mixing GET /api/orders, POST /api/orders (valid body)
#       and GET /api/orders/1 (curl, short --max-time, never aborts on a failed request)
# TODO: last line exactly "load: <total> requests, <non2xx> non-2xx in <s>s"; exit 0 (it's a generator, not a test)
