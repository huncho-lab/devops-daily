# Day log, 2026-12-06 (fill in yourself)

## First push (criterion 0: fill in these 3 lines, commit, push)
<!-- TODO: replace each ______ ; if something failed, paste its exact output under "Errors" -->
- Working from (browser / Codespaces / WSL / laptop): ______
- Time I have today: ______
- What I want from the daily tasks (keep as is / lighter tasks / pause until <date> / weekends only): ______

Errors (if any):

## Before you build: predictions
- Size of the naive image: ______ MB. Size of your slim image: ______ MB
- How many places will you find the naive image's token? ______
- Will two clean builds of your image produce the same binary sha256? Why / why not? ______

## Afterwards: how close were you?
- Naive ______ MB → slim ______ MB (reduction ______ %). Token found in: ______  Reproducible: ______

## Checkpoints
- [ ] C1: test + naive + slim jobs green, slim ≤ 20 MB
- [ ] C2: image-report (naive FAIL, slim ok), smoke 7/7 in Compose, secret not leaked, persistence drill
- [ ] C3: cache timings, reproducible binary, summary table, README

## Time log

| Block | Files | Start | End | Pushed? | Notes |
|---|---|---|---|---|---|
| First push | days/2026-12-06/NOTES.md | | | | |
| Setup | skeleton moved | | | | |
| C1 | docker-slim.yml (test, naive, slim), Dockerfile, Dockerfile.dockerignore | | | | |
| C2a | scripts/image-report.sh, scripts/smoke.sh | | | | |
| C2b | compose.yaml, .gitignore, compose steps | | | | |
| C3 | cache, reproducible check, summary, README.md | | | | |
