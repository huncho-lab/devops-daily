#!/usr/bin/env bash
# MOVE TO: skills/k8s-guardrails/scripts/netmatrix.sh, chmod 755   (criteria 6, 7)
#
# Usage: netmatrix.sh [--expect]
#   without --expect: print the 8 results only, exit 0 (handy locally, and for the 'before' stretch goal)
#   with --expect:    compare against the expected column of the brief's network matrix
# TODO: set -euo pipefail; unknown argument -> usage on stderr, exit 2
# TODO: for each row run the given probe inside the source pod, e.g.
#         kubectl -n team-a exec deploy/web -- python3 /app/probe.py check api 8080 2
#       (it prints exactly one word: open | refused | blocked | dns-fail | error)
# TODO: one line per row: '<PASS|FAIL|INFO> <src-ns>/<src> -> <target>:<port>: got <word>, want <word>'
# TODO: last line 'netmatrix: <n>/8 as expected' (or 'netmatrix: printed 8 results' without --expect);
#       with --expect exit 0 only at 8/8, else 1
