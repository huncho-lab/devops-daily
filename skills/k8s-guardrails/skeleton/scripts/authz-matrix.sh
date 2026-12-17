#!/usr/bin/env bash
# MOVE TO: skills/k8s-guardrails/scripts/authz-matrix.sh, chmod 755   (criterion 4)
#
# Usage: authz-matrix.sh <namespace> <serviceaccount>
#   e.g. authz-matrix.sh team-a deployer
# TODO: set -euo pipefail; fewer than 2 args -> usage on stderr, exit 2
# TODO: for each of the 10 rows of the authz table in the brief, run
#         kubectl auth can-i <verb> <resource> [--subresource=..] -n <ns or the row's other namespace> \
#           --as=system:serviceaccount:<namespace>:<serviceaccount>
#       (can-i exits non-zero when the answer is "no": don't let set -e kill the script)
# TODO: print one line per row: '<PASS|FAIL> <verb> <resource> -n <ns>: got <yes|no>, want <yes|no>'
# TODO: last line 'authz: <n>/10 as expected'; exit 0 only at 10/10, else 1
