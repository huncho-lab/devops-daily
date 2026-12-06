<!-- MOVE TO: skills/docker-slim/README.md   (criterion 14). Replace every TODO with your own words and numbers. -->
# notesd: from a naive image to a slim, hardened one

TODO: workflow status badge for docker-slim.yml (branch task/2026-12-06)

## Build stages
TODO: Mermaid diagram: build stage (golang) -> final stage (distroless/scratch), what is copied across

## Before / after
TODO: table: naive vs slim: size MB, layers, user, shell, healthcheck, env_secrets, history_secrets, reduction %

## Dockerfile decisions
TODO: 5+ decisions, one line each with the reason (layer order, static binary, -trimpath, distroless vs scratch, digest pin, ...)

## Build-time vs runtime secrets
TODO: what leaked in the naive image and where you found it; how the compose secret reaches the app; when you'd use RUN --mount=type=secret instead

## Compose hardening
TODO: table: setting -> what it prevents

## Build cache and reproducibility
TODO: cold vs warm run timings with run links; why the go build step reruns on every commit and what the cache mount saves; reproducible sha256 result

## How to run
TODO: local commands (build, compose up --wait, smoke, down)

## What I learned
TODO: 3 bullets
