#!/usr/bin/env bash
# MOVE TO: skills/k8s-rollout/scripts/smoke.sh  (mode 100755, criterion 5)
# Usage: smoke.sh <namespace> <version> <replicas>     e.g. smoke.sh quotes-prod 1.1.0 3
# TODO: set -uo pipefail (not -e: every check must run); fewer than 3 args -> usage on stderr, exit 2
# TODO: kubectl port-forward svc/quotes to a free local port in the background; kill it with a trap on EXIT;
#       retry curl for up to ~20 s until it answers
# TODO: 6 checks, one line each "PASS <name>" or "FAIL <name>: <why>", all 6 always run:
#   ready_replicas  deployment/quotes .status.readyReplicas == $3 AND .status.updatedReplicas == $3
#   version         /version .version == $2
#   env             /version .env == the part of the namespace after "quotes-" (dev / prod)
#   readyz          /readyz HTTP 200
#   non_root        /version .uid == 10001
#   config_hashed   the ConfigMap the pods use is named quotes-config-<hash> (read it from the Deployment spec)
# TODO: last line exactly "smoke: <n>/6 passed"; exit 0 only at 6/6, else 1
