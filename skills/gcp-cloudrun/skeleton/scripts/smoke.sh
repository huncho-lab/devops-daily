#!/usr/bin/env bash
# Move to: skills/gcp-cloudrun/scripts/smoke.sh (mode 100755). You write every line. Spec: criterion 11.
# Usage: scripts/smoke.sh <base-url>     e.g. scripts/smoke.sh http://127.0.0.1:9090
#
# TODO: set -euo pipefail; exit 2 with a usage line on stderr if no argument
# TODO: wait for GET /healthz (retry up to ~20 s), then:
#   PUT /flags/new-checkout from fixtures/flags.json (jq) -> 201
#   POST /evaluate {"flag":"new-checkout","user":{"id":"u-007"}} -> enabled true, reason "allowed"
#   POST /flags/new-checkout/report with fixtures/users.json -> on == 46
# TODO: print one PASS/FAIL line per check; exit 1 on the first failure
