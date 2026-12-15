#!/usr/bin/env bash
# MOVE TO: skills/release-board/scripts/check-headers.sh  (100755, shellcheck clean)
# Criterion 7. Usage: check-headers.sh <base-url>   (no arg -> usage on stderr, exit 2)
# TODO: set -uo pipefail (not -e: every check must run). curl with --max-time on every call.
# TODO: 6 checks, each prints "ok <name>" or "FAIL <name>: <what you got>":
#   index_no_cache    GET / -> Cache-Control contains no-cache
#   asset_immutable   the first /assets/*.js named in index.html -> max-age=31536000 and immutable
#   config_no_store   GET /config.js -> no-store, and the body contains the ENV_NAME you expect ($EXPECT_ENV)
#   csp               Content-Security-Policy present with connect-src 'self' and frame-ancestors 'none'
#   nosniff           X-Content-Type-Options: nosniff on / AND on /assets/ (the add_header trap)
#   sse_unbuffered    curl -N --max-time 3 /api/events receives "id: 1" (with proxy buffering on, it doesn't)
# TODO: last line 'check-headers: n/6 passed'; exit 0 only at 6/6, else 1.
