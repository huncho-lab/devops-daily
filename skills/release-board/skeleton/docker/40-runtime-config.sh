#!/bin/sh
# MOVE TO: skills/release-board/docker/40-runtime-config.sh  (mode 0755; the nginx image runs every
# executable *.sh in /docker-entrypoint.d/ before nginx starts, and stops the container if one fails)
# Criterion 6. POSIX sh (busybox), shellcheck clean.
# TODO: set -eu
# TODO: ENV_NAME must be exactly staging or prod, else print 'config: ENV_NAME must be staging or prod' to stderr, exit 1
# TODO: STREAM_URL defaults to /api/events; must start with / (same origin, CSP connect-src 'self'), else exit 1
# TODO: write window.__CONFIG__ = {...}; to the file nginx serves as /config.js (JSON-escape nothing fancy:
#       both values are validated, so printf is enough), print 'config: ENV_NAME=<x> STREAM_URL=<y>'
