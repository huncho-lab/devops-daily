#!/usr/bin/env bash
# MOVE TO: skills/k8s-rollout/scripts/deploy.sh  (mode 100755, criteria 6, 7)
# Usage: deploy.sh <overlay> <tag>     e.g. deploy.sh prod 1.1.0
# TODO: set -euo pipefail; wrong arg count, overlay not dev|prod, or tag not x.y.z -> usage on stderr, exit 2, nothing applied
# TODO: render the overlay with the image tag set to <tag> WITHOUT editing the committed files
#       (e.g. copy the k8s/ folder to a mktemp dir and run "kustomize edit set image" there, or another way you can explain)
# TODO: kubectl apply the rendered output; record the previous revision number before applying
# TODO: kubectl rollout status deployment/quotes -n quotes-<overlay> --timeout=<a value under your progressDeadlineSeconds>
# TODO: success -> print "deploy: <tag> to <overlay> OK in <s>s", exit 0
# TODO: failure -> kubectl rollout undo, wait for that rollout, print "deploy: <tag> to <overlay> FAILED, rolled back to <previous version>"
#       (read the previous version from /version or from the Deployment's image), print the failing pod's describe
#       events to stderr, exit 1
