#!/usr/bin/env bash
# SKELETON: move to skills/gha-release/scripts/container-test.sh (mode 100755) and write it yourself.
# Must be shellcheck clean.  Docs: https://docs.docker.com/reference/cli/docker/container/run/
#                                  https://docs.docker.com/reference/cli/docker/inspect/
#
# Usage: scripts/container-test.sh <image-ref> <expected-version> <expected-git-sha>
#   <image-ref> can be a tag (release-demo:ci) or a digest (ghcr.io/...@sha256:...)
#
# TODO set -euo pipefail
# TODO fewer than 3 arguments → usage line on stderr, exit 2
# TODO start the container detached on a free host port (e.g. 18080 → 8080) with a unique --name,
#      and a trap that ALWAYS removes it (docker rm -f) on exit, even after a failure
# TODO wait for /healthz: retry for up to ~30 s, then give up (that counts as a FAIL, not a crash)
# TODO exactly these 5 checks, each printing one line "PASS <name>" or "FAIL <name>: <why>",
#      and ALL 5 always run (one failure must not stop the others):
#        1. healthz      GET /healthz → 200 and {"status": "ok"}
#        2. version      GET /version → .version == <expected-version>
#        3. git_sha      GET /version → .git_sha == <expected-git-sha>
#        4. non_root     GET /version → .uid == 10001
#        5. oci_labels   docker image inspect → label org.opencontainers.image.revision == <expected-git-sha>
#                        AND org.opencontainers.image.source is set
#      (jq is preinstalled on GitHub's Ubuntu runners; curl -s -o / -w '%{http_code}' gives the status)
# TODO last line: "container-test: <n>/5 passed"; exit 0 only when n == 5, otherwise exit 1
# TODO on any failure, print the last 20 lines of `docker logs` for the container before exiting
