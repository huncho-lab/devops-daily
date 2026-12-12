# edge-1 runbook

<!-- Criterion 6. Written for the next on-call at 03:00, not for a reviewer. -->

## First 5 minutes
<!-- TODO: the exact commands in order: smoke, collect, diagnose. -->

## Check order and why
<!-- TODO: the order diagnose.sh checks things, and why that order (outside in / cheapest first / most likely first). -->

## Faults
<!-- TODO: one section per id (cert_expired, port_conflict, dns, disk_full, permissions), each with:
       - What users see (which smoke checks fail)
       - Evidence (the command and the line that proves it)
       - Fix (the fix.sh call + what it does by hand)
       - Prevention (one concrete thing: alert, config, process) -->

## When diagnose.sh says "none" but users complain
<!-- TODO: 3 next steps. -->
