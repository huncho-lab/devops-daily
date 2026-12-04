#!/usr/bin/env bash
# SKELETON: move to skills/linux-deploy/scripts/smoke.sh (mode 100755) and write it yourself.
# Must be shellcheck clean. Needs no root. Docs: https://curl.se/docs/manpage.html
#
# Usage: scripts/smoke.sh <base-url> <expected-version>     e.g. scripts/smoke.sh http://127.0.0.1:8080 1.1.0
#
# TODO set -uo pipefail (think about why -e makes "all checks always run" harder)
# TODO fewer than 2 arguments → usage on stderr, exit 2
# TODO exactly these 5 checks, one line each "PASS <name>" or "FAIL <name>: <why>", ALL always run:
#        1. healthz      GET /healthz → 200 and "status": "ok"
#        2. version      GET /version → .version == <expected-version>
#        3. non_root     GET /version → .uid is a number and not 0
#        4. hit          GET /hits = n, POST /hit, GET /hits = n+1 exactly
#        5. server_hdr   the response header "Server" is exactly "nginx" (no version number:
#                        proves the request went through nginx AND server_tokens is off)
# TODO last line: "smoke: <n>/5 passed"; exit 0 only when n == 5, else 1
