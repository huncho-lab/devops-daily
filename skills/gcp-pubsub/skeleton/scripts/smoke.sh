#!/usr/bin/env bash
# TODO (criterion 5): smoke.sh <base-url>
#   - no argument -> usage on stderr, exit 2
#   - wait up to ~30 s for /healthz
#   - 4 checks, each prints PASS/FAIL <name>, all always run:
#       healthz, stored (a new valid envelope -> 200 stored),
#       duplicate (the same envelope again -> 200 duplicate), invalid_400 (bad data -> 400)
#   - build the envelope yourself with a fresh event_id (base64 of the event JSON)
#   - last line: smoke: n/4 passed ; exit 0 only at 4/4
