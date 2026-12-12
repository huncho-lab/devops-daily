#!/usr/bin/env bash
# smoke.sh <base-url> <ca-file>       e.g. smoke.sh https://edge.local:8443 /etc/edge/ca/ca.crt
# Criterion 2. Does edge-1 work FOR A USER? No root needed.
#
# TODO: set -euo pipefail, but make sure one failing check doesn't stop the others.
# TODO: fewer than 2 arguments -> usage on stderr, exit 2.
# TODO: 4 checks, in this order, ALL always run, each prints exactly one line:
#         "PASS <name>"   or   "FAIL <name>: <short reason>"
#   tls_healthz  GET /healthz -> 200 and "status" == "ok", certificate VERIFIED against <ca-file> (never -k)
#   list_items   GET /items   -> 200 and "count" >= 5
#   create_item  POST /items with a NEW sku (format AB-1234) -> 201, then GET /items count is exactly +1
#   price        GET /items/FT-0942/price -> 200 with a numeric "price_eur"
# TODO: every curl gets a --max-time (5 s is plenty); a hanging check must not hang the script.
# TODO: last line exactly "smoke: <n>/4 passed"; exit 0 only at 4/4, otherwise 1.
