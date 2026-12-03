<!-- SKELETON: move to skills/gha-release/README.md and replace every TODO with your own words. -->
# release-demo: container release pipeline (GitHub Actions → GHCR)

TODO status badge for release.yml on branch task/2026-12-03

## Pipeline
TODO Mermaid diagram (GitHub renders ```mermaid blocks): test → image (reusable: build → container-test → trivy → push) → verify

## When does it push, and which tags?
TODO table: event (branch push / dispatch publish=false / dispatch publish=true / tag v0.1.0) →
     pushes? → platforms → tags actually created (copy them from the run's summary)

## Design decisions (2–4 sentences each)
TODO why a reusable workflow instead of one big file
TODO why the image is tested and scanned BEFORE anything is pushed
TODO why verify pulls by DIGEST and not by tag
TODO why packages: write is granted only on one job
TODO what the OCI labels are for (and what org.opencontainers.image.source does on GHCR)

## Measurements
TODO table from 3 real runs: cold build (first run, empty cache), warm build (cache hit, no Dockerfile
     change), and warm build after editing only the LAST instruction of the Dockerfile (explain which
     layers were rebuilt and why) → seconds for the build step, total run time, image size MB, run links

## Scan gate drill
TODO red run link (old base image, which CVE IDs), green run link (current base), what you changed

## Release
TODO the v0.1.0 run link, the digest, `docker buildx imagetools inspect` output (2 platforms)

## What I learned
TODO 3 bullets in your own words
