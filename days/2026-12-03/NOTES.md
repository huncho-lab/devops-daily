# Day log, 2026-12-03 (fill in yourself)

## First push (criterion 0: fill in these 3 lines, commit, push)
<!-- TODO: replace each ______ ; if something failed, paste its exact output under "Errors" -->
- Working from (browser / Codespaces / WSL / laptop) and Docker version if local (`docker version --format '{{.Server.Version}}'`): ______
- Time I have today: ______
- What I want from the daily tasks (keep as is / lighter tasks / pause until <date> / weekends only): ______

Errors (if any):

## Before you build: predictions
- How big will the image be (MB)? ______
- How many seconds will the cold build take, and the warm one? ______
- Which tags will a push of tag v0.1.0 create? ______

## Afterwards: how close were you?
- Image size: ______  Cold / warm build: ______ / ______
- Tags created: ______

## Checkpoints
- [ ] C1: Dockerfile + container-test.sh 5/5 in CI, no push
- [ ] C2: reusable workflow, metadata tags, gha cache, Trivy gate red → green, first GHCR push via dispatch
- [ ] C3: v0.1.0 multi-arch release, verify by digest on a fresh runner, summary, README

## Time log

| Block | Files | Start | End | Pushed? | Notes |
|---|---|---|---|---|---|
| First push | days/2026-12-03/NOTES.md | | | | |
| C1 | Dockerfile, .dockerignore, scripts/container-test.sh, release.yml (test + build) | | | | |
| C2a | build-image.yml (workflow_call), metadata, cache | | | | |
| C2b | Trivy gate drill, login + push on dispatch | | | | |
| C3a | tag v0.1.0, multi-arch, verify job | | | | |
| C3b | README.md | | | | |
