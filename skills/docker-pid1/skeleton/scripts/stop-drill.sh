#!/usr/bin/env bash
# MOVE TO: skills/docker-pid1/scripts/stop-drill.sh   (mode 100755, criterion 4)
# Usage: stop-drill.sh <container> <base-url> <job-seconds|0>
#   e.g. stop-drill.sh jobd-naive http://127.0.0.1:8081 12      (0 = stop an idle container, no job)
# TODO set -uo pipefail; fewer than 3 args, or a container that isn't running -> usage on stderr, exit 2
# TODO if job-seconds > 0: POST /jobs?seconds=<n> and remember the id it returns; sleep 1
# TODO time `docker stop <container>` with NO -t (the container's own stop timeout must decide; why?)
# TODO exit code from docker inspect -f '{{.State.ExitCode}}'
# TODO job result: read /data/jobs.log from the stopped container (docker cp <c>:/data/jobs.log - works on a
#      stopped container) and look for "<id> done": finished | lost | none (no job)
# TODO last line exactly: "stop-drill: <container> stopped in <s>s, exit <code>, job <finished|lost|none>"
#      (<s> with one decimal); exit 0 when the drill ran, whatever the result: CI asserts the numbers
