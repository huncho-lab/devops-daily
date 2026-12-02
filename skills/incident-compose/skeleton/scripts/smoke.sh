#!/usr/bin/env bash
# SKELETON: move to skills/incident-compose/scripts/smoke.sh (keep mode 100755) and write the body yourself.
#
# Usage: smoke.sh <base-url>     e.g. smoke.sh http://127.0.0.1:8080
#
# TODO `set -euo pipefail`; usage line on stderr + exit 2 when the argument is missing
# TODO wait for the stack: retry GET <base-url>/nginx-health for up to ~30 s
# TODO checks (one line each, starting with PASS or FAIL, then the check name and what you saw):
#        1. /nginx-health  → 200 and body "ok"
#        2. /healthz       → 200 and status "ok"
#        3. /readyz        → 200 and redis "PONG"
#        4. /api/visits    → 200 and service "visits-api"; remember visits as N
#        5. /api/visits    → visits == N + 1
#      (jq is preinstalled on GitHub runners; a short curl --max-time keeps a hung stack from hanging CI)
# TODO a failing check must NOT stop the remaining checks (careful with set -e!)
# TODO last line: "smoke: <passed>/5 passed"; exit 0 if all passed, otherwise exit 1
# Must pass `shellcheck` with no output.
