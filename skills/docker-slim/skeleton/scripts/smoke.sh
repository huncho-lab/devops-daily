#!/usr/bin/env bash
# MOVE TO: skills/docker-slim/scripts/smoke.sh  (mode 100755, criterion 6)
# Usage: smoke.sh <base-url> <version> <commit>     e.g. smoke.sh http://127.0.0.1:8080 1.0.0 abc1234
# TODO: set -uo pipefail (not -e: every check must run); exit 2 + usage with fewer than 3 args
# TODO: wait up to ~30 s for /healthz before the checks
# TODO: 7 checks, one line each "PASS <name>" or "FAIL <name>: <why>", all 7 always run:
#   healthz     /healthz 200 and status ok
#   version     /version version == $2 AND commit == $3
#   non_root    /api/whoami uid == 65532
#   read_only   /api/whoami root_fs_read_only == true
#   no_shell    /api/whoami shell_present == false
#   secret      /api/secret 200 and configured == true
#   notes_write POST /api/notes -> 201, then /api/notes count went up by exactly 1
# TODO: last line exactly "smoke: <n>/7 passed"; exit 0 only at 7/7, else 1.
# Hint: python3 -c 'import json,sys; ...' is preinstalled on the runner if you don't want jq.
