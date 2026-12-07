#!/usr/bin/env bash
# MOVE TO: skills/k8s-rollout/scripts/probe.sh  (mode 100755, criterion 11)
# Usage: probe.sh <namespace> <seconds>     e.g. probe.sh quotes-prod 60
# TODO: set -uo pipefail; fewer than 2 args -> usage on stderr, exit 2
# TODO: run a short-lived pod INSIDE the cluster (e.g. a pinned curlimages/curl image, --restart=Never) that for <seconds>
#       requests http://quotes.<namespace>.svc.cluster.local/version about every 0.1 s with a NEW connection each time
#       and prints one HTTP code per line (000 when the connection fails)
# TODO: wait for the pod to finish, read its logs, delete the pod
# TODO: last line exactly "probe: <non-200>/<total> non-200 during <seconds>s"; exit 0 if non-200 == 0, else 1
# Why in-cluster? port-forward pins ONE pod, so it can't show what clients of the Service see during a rollout.
