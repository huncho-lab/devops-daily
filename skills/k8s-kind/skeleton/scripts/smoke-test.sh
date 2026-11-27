#!/usr/bin/env bash
# SKELETON: move to skills/k8s-kind/scripts/smoke-test.sh, chmod +x, and write the body yourself.
#
# Usage: smoke-test.sh <expected-name>   e.g.  smoke-test.sh devops-daily-status
#
# TODO strict mode (set -euo pipefail) and a usage message + exit 2 when the argument is missing
# TODO start `kubectl port-forward svc/whoami 8080:80 -n statuspage` in the background, remember its PID
# TODO make sure the port-forward is killed on exit, success or failure (hint: trap)
# TODO retry curl against http://127.0.0.1:8080/ for up to ~30 s (port-forward needs a moment)
# TODO fail (exit 1, message on stderr) unless: HTTP status is 200 AND the body contains "Name: <expected-name>"
# TODO also check GET /health returns 200
# TODO print one OK line on success, exit 0
# Must pass `shellcheck` with no output.
