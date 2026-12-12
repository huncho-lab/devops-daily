#!/usr/bin/env bash
# diagnose.sh                          sudo scripts/diagnose.sh
# Criteria 4 and 5. Names the fault from what the server shows, WITHOUT being told.
#
# TODO: not root -> exit 2.
# TODO: decide on a check order (outside in? cheapest first?) and write down why in RUNBOOK.md.
# TODO: for the fault you find, print one or more lines "evidence: <what you saw>" (real values, e.g. a date,
#       a port owner, a df percentage, an owner:group, a resolved address).
# TODO: last line exactly "diagnosis: <id>" with id one of:
#         none cert_expired port_conflict dns disk_full permissions
#       exit 0 for none, 1 for a fault.
# TODO: finish in under 30 s.
# RULES (criterion 5): no reading break.sh or its output, no scenario variable, and none of the
#   names that only break.sh knows (unit names, file names, addresses). Detect the CLASS of problem,
#   e.g. "port 8090 is held by a process that is not inventory.service", not "legacy-xyz is running".
