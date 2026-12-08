#!/usr/bin/env bash
# MOVE TO: skills/obs-stack/scripts/check_stack.sh  (mode 100755, criterion 8)
# Usage: check_stack.sh            (reads GF_ADMIN_PASSWORD from the environment; curl + jq only)
# TODO: set -uo pipefail (not -e: every check must run); GF_ADMIN_PASSWORD unset -> usage on stderr, exit 2
# TODO: 8 checks, one line each "PASS <name>" or "FAIL <name>: <why>", all always run:
#   prom_ready      Prometheus /-/ready is 200
#   targets_up      /api/v1/targets: 4 active targets, all health "up"
#   rules_ok        /api/v1/rules: 3 recording + 4 alerting rules, all health "ok"
#   am_connected    /api/v1/alertmanagers lists exactly 1 active Alertmanager; Alertmanager /-/ready is 200
#   recording_value an instant query of service:http_requests:rate1m returns a sample with service="orders"
#   grafana_health  Grafana /api/health says database "ok"
#   datasource_ok   /api/datasources/uid/prometheus/health (basic auth admin:$GF_ADMIN_PASSWORD) status OK
#   dashboard_ok    /api/dashboards/uid/orders-red exists with 6+ panels
# TODO: last line exactly "check-stack: <n>/8 passed"; exit 0 only at 8/8, else 1
