#!/usr/bin/env bash
# MOVE TO: skills/obs-stack/scripts/drill.sh  (mode 100755, criteria 10-11)
# Usage: drill.sh <errors|latency|down>     (expects the stack up and load.sh running in the background)
# TODO: set -uo pipefail; unknown or missing scenario -> usage on stderr, exit 2
# TODO: one scenario, then restore normal service:
#   errors   POST /admin/chaos {"error_rate":0.2,"latency_ms":0}   -> wait for OrdersHighErrorRate firing on receiver page
#   latency  POST /admin/chaos {"error_rate":0,"latency_ms":800}   -> wait for OrdersHighLatencyP95 firing on receiver ticket
#   down     docker compose stop orders                             -> wait for OrdersTargetDown firing on receiver page
#   then undo it (chaos back to 0 / start orders) and wait for the same alert with status resolved
# TODO: "waiting" = poll alertsink GET /alerts?alertname=..&status=..&receiver=.. every 2 s; measure seconds with date +%s
# TODO: last line exactly "drill <scenario>: fired in <f>s, resolved in <r>s"
#       exit 0 only if it fired within 120 s and resolved within 180 s, else 1 (print what you saw)
