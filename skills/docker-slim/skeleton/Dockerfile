# syntax=docker/dockerfile:1
# MOVE TO: skills/docker-slim/Dockerfile        (criteria 3, 10, 11)
# Build from the repo root:
#   docker build -f skills/docker-slim/Dockerfile \
#     --build-arg APP_VERSION=1.0.0 --build-arg GIT_SHA=$(git rev-parse --short=7 HEAD) \
#     -t notesd:slim skills/docker-slim/app
#
# TODO stage 1 "build":
#   - FROM golang:1.24.<patch>-bookworm AS build   (exact patch, look it up on Docker Hub; no floating tag)
#   - WORKDIR, then copy ONLY go.mod first and run `go mod download`, so that layer is cached
#     when only source files change (there is no go.sum: notesd has no dependencies; copy it anyway if it ever appears)
#   - copy the sources (*.go + static/), never the tests or anything else (see Dockerfile.dockerignore)
#   - ARG APP_VERSION and ARG GIT_SHA (with harmless defaults)
#   - build a STATIC binary: CGO_ENABLED=0, -trimpath, -buildvcs=false,
#     -ldflags "-s -w -X main.version=... -X main.commit=..."
#   - use BuildKit cache mounts for the module cache and the build cache on the RUN lines (criterion 10)
#   - prepare an empty /data directory here: the final image has no shell to mkdir in
#
# TODO stage 2 (final):
#   - gcr.io/distroless/static-debian12:nonroot pinned by @sha256 digest (or scratch; say why in README)
#   - copy only the binary, plus /data owned by 65532:65532
#   - numeric USER 65532:65532
#   - OCI labels: org.opencontainers.image.source / .revision / .version (from the build args)
#   - EXPOSE 8080
#   - HEALTHCHECK in exec form using the binary's -healthcheck flag (there is no curl, wget or sh)
#   - exec-form ENTRYPOINT
#   - NO token, password or secret anywhere: not ARG, not ENV, not a file (criteria 5 and 8)
