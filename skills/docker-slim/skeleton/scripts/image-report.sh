#!/usr/bin/env bash
# MOVE TO: skills/docker-slim/scripts/image-report.sh  (mode 100755, criterion 5)
# Usage: image-report.sh <image>
# TODO: set -euo pipefail; with no argument print a usage line to stderr and exit 2
# TODO: print exactly these lines, in this order (values from `docker image inspect` / `docker history`):
#   size_mb=<image size in MB, 1 decimal>
#   layers=<number of layers in RootFS.Layers>
#   user=<Config.User, or "root" when empty>
#   entrypoint=<Config.Entrypoint + Cmd as JSON>
#   healthcheck=<yes|no>
#   shell=<yes|no>        (try running /bin/sh -c true as the entrypoint; it must not crash the script)
#   env_secrets=<count of Config.Env entries whose NAME matches TOKEN|SECRET|PASSWORD|API_KEY>
#   history_secrets=<count of `docker history --no-trunc` lines matching the same pattern>
#   image-report: <image> ok|FAIL
# TODO: FAIL when user is root/0, or env_secrets > 0, or history_secrets > 0. Exit 0 on ok, 1 on FAIL.
