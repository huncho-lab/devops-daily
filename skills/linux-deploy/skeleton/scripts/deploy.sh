#!/usr/bin/env bash
# SKELETON: move to skills/linux-deploy/scripts/deploy.sh (mode 100755) and write it yourself.
# Must be shellcheck clean. Docs: https://manpages.ubuntu.com/manpages/noble/man1/ln.1.html
#                                 https://manpages.ubuntu.com/manpages/noble/man1/mv.1.html (-T)
#                                 https://www.freedesktop.org/software/systemd/man/latest/systemctl.html
#
# Usage: sudo scripts/deploy.sh <version> <src-dir>
#   <version>  semver like 1.1.0 (^[0-9]+\.[0-9]+\.[0-9]+$)
#   <src-dir>  a directory containing app.py (app/, drills/crash/ or drills/unhealthy/)
#
# Layout it works on:
#   /opt/statusd/releases/<version>-<UTC timestamp YYYYmmddTHHMMSSZ>/{app.py,VERSION}
#   /opt/statusd/current -> releases/<one of them>        (a symlink, switched atomically)
#   /opt/statusd/shared/deploy.log                         (one line per deploy attempt)
#
# TODO set -euo pipefail; must run as root (else exit 2)
# TODO validate arguments: wrong count, bad version format, or no app.py in <src-dir>
#      → usage/reason on stderr, exit 2
# TODO remember the PREVIOUS release (readlink of current; may not exist on the very first deploy)
# TODO create the new release dir, copy app.py, write VERSION; root-owned, dirs 0755, files 0644
# TODO switch current → new release ATOMICALLY: create a temp symlink next to it, then
#      `mv -T` it over current (a plain `ln -sfn` is NOT atomic: there is a moment with no link)
# TODO systemctl restart statusd
# TODO health gate (max ~20 s, poll every 0.5–1 s) THROUGH nginx (http://127.0.0.1:8080):
#        GET /healthz → 200   AND   GET /version → .version == <version>
#      (jq or python3 -c 'import json,sys;…' can read the JSON)
# TODO gate passed → print "deploy: <version> OK in <seconds>s", exit 0
# TODO gate failed → switch current back to PREVIOUS (atomically again), restart, check that
#      PREVIOUS is healthy, print "deploy: <version> FAILED, rolled back to <previous version>", exit 1
#      (no previous release → print "deploy: <version> FAILED, no previous release", exit 1)
#      On failure also print the last 30 lines of `journalctl -u statusd --no-pager` to stderr.
# TODO every attempt appends ONE line to /opt/statusd/shared/deploy.log:
#        <ISO-8601 UTC time> <version> <OK|FAILED|ROLLBACK> previous=<previous version or none>
# TODO prune: keep the 5 newest release dirs, never delete the current or the previous one
