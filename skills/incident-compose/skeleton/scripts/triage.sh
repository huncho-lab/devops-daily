#!/usr/bin/env bash
# SKELETON: move to skills/incident-compose/scripts/triage.sh (keep mode 100755) and write the body yourself.
#
# Purpose: an evidence collector you can run during ANY incident on this stack. It gathers the facts
# into files so you (and the postmortem) can read them later, e.g. from a CI artifact.
#
# Usage: triage.sh <compose-file> <out-dir>
#   e.g. triage.sh broken/compose.yaml evidence-broken
#
# TODO strict-ish mode: `set -uo pipefail` (NOT -e: a failing check must be recorded, not abort the script)
# TODO usage line on stderr + exit 2 when either argument is missing, or the compose file doesn't exist
# TODO mkdir -p <out-dir>; every docker compose call uses `-f <compose-file>`
# TODO ps.txt        : all containers of the project, including stopped / never-started ones
# TODO health.txt    : one line per container: name, state, health status, and the OUTPUT of its last
#                      health check (hint: docker inspect --format with .State.Health; containers
#                      without a healthcheck must not crash the script)
# TODO ports.txt     : what is published on the host for each service (hint: docker compose ps / port)
# TODO logs-proxy.txt, logs-api.txt, logs-cache.txt : last 100 lines each, with timestamps
# TODO dns.txt       : from INSIDE the api container, try to resolve "cache", "api" and the value of the
#                      api's REDIS_HOST; print "<name> -> <ip>" or "<name> -> FAILED <error>"
#                      (the image has python but no dig/nslookup; if the container isn't running,
#                       write that instead of failing)
# TODO mounts.txt    : for the cache container, every mount as "<type> <source> -> <destination>"
# TODO http.txt      : through the proxy at http://127.0.0.1:8080, one line per path
#                      (/nginx-health, /healthz, /readyz, /api/visits): "<http_code> <time_total>s <path>"
#                      with a short timeout; when curl gets no HTTP response the code is 000 and the
#                      curl exit code is recorded on the same line
# TODO summary.md    : a Markdown table | check | result | file | with one row per file above and a
#                      one-word result (OK / FAIL / n/a) that you derive from the data
# TODO print the summary to stdout too, and exit 0 (the collector itself only fails on bad usage)
# Must pass `shellcheck` with no output.
