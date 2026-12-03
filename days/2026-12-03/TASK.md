# GitHub Actions release pipeline: build once, test the container, scan it, publish to GHCR, verify by digest

- **Date:** 2026-12-03 (Thursday)
- **Track:** Skills track, day 11 (topic: **GitHub Actions**, level 2: day 2 on 18 Nov was CI for a bash tool; today is CD of a container)
- **Estimated time:** ~5 hours: **10 min first push**, **20 min setup/reading**, **C1 (70 min)**, **C2 (100 min)**, **C3 (~100 min)**
- **Branch:** `task/2026-12-03`
- **Work folder:** `skills/gha-release/` (the two workflows go to `.github/workflows/` at the repo root)

> **Given, don't edit** (criterion 14 checks the sha256): `skills/gha-release/app/server.py` (the service your pipeline ships) and `app/test_server.py` (its 8 unit tests). Read the docstring at the top of `server.py`: it lists the env vars and routes.
>
> Skeleton files in `skills/gha-release/skeleton/` contain only TODO comments describing *what* each file must do. You write every line of YAML, Dockerfile, Bash and Markdown yourself.

## What's new

- **Day 2 was CI ("is the code OK?"). Today is CD ("ship exactly what we tested").** You build a container image once, run it and check it, scan it for CVEs, and only then push it to GitHub Container Registry (GHCR). On a version tag it becomes a multi-arch release (amd64 + arm64), and a separate job on a fresh runner pulls it **by digest** and tests it again.
- **Interview topics covered:** reusable workflows (`workflow_call`) with inputs/outputs, `GITHUB_TOKEN` scoped to `packages: write` on one job only, Buildx + layer caching, image tagging strategy (sha / branch / semver), a security gate that really blocks, tags vs digests, multi-arch with QEMU.
- **Browser is enough.** Docker, Buildx, QEMU, jq and shellcheck all run on GitHub's runners. GHCR needs no account, card or token beyond the built-in `GITHUB_TOKEN`. A Codespace helps for `git tag` and for running `container-test.sh` locally, but isn't required.
- **Independent of every earlier task.** Branches `task/2026-11-16` to `task/2026-12-02` stay parked: push any time and say `review now task/<date>` in Agent Hub. It also directly rehearses thesis step 3 (build + push to GHCR) and step 6 (Trivy + caching + matrix), if you ever bring the thesis back.

## Goal

Two workflows. `release.yml` (the caller) decides **when** to build and **whether** to publish. `build-image.yml` (reusable) decides **how**: build → `container-test.sh` (5 checks) → Trivy gate → push (only if asked) → report. A tag `v0.1.0` produces `ghcr.io/huncho-lab/release-demo:0.1.0` for two CPU architectures, and a `verify` job proves the published digest works.

## Why it matters for DevOps jobs

The AGCO posting asks for GitHub Actions, Docker and monitoring of what you deploy. "How do you make sure what reaches production is what you tested?" and "how do you stop a vulnerable image from shipping?" are standard junior DevOps interview questions; today's answer is concrete: one build, tested and scanned before push, released by tag, verified by immutable digest, least-privilege token. Reusable workflows are how teams with 20 services avoid 20 copies of the same pipeline, and the same ideas map 1:1 to Azure DevOps templates (day 8).

## First push (10 min, no code) → criterion 0

Browser route: on https://github.com/huncho-lab/devops-daily switch to `task/2026-12-03`, open `days/2026-12-03/NOTES.md`, click the pencil, fill the 3 top lines, **Commit changes** to `task/2026-12-03`.

Terminal route:

```bash
git fetch origin && git switch task/2026-12-03
# edit days/2026-12-03/NOTES.md (3 lines at the top)
git add days/2026-12-03/NOTES.md && git commit -m "notes: start 2026-12-03" && git push
```

If anything fails, paste the exact error into Agent Hub (thread *tasks* or *review*). That counts as today's result.

## Setup (20 min)

1. Read `app/server.py`'s docstring and run the tests once if you have a terminal: `cd skills/gha-release/app && python3 -m unittest -v test_server.py` (8 tests, all pass; they're the workload, not your job).
2. Fill the "predictions" block in NOTES.md (image size, build times, tags). Guessing is the point.
3. Move the skeleton files into place (relative to `skills/gha-release/` unless noted):
   - `skeleton/Dockerfile` → `Dockerfile`; `skeleton/dockerignore` → `.dockerignore` (note the dot)
   - `skeleton/scripts/container-test.sh` → `scripts/container-test.sh` (keep it executable: `git update-index --chmod=+x scripts/container-test.sh` if you moved it in the browser)
   - `skeleton/README.md` → `README.md`
   - `skeleton/release.yml` and `skeleton/build-image.yml` → `.github/workflows/` (repo root)
   - Delete `skeleton/` once everything is moved (criterion 14).

### Unstick table

| Symptom | Official fix |
|---|---|
| `refusing to allow ... to create or update workflow` on `git push` | Your token lacks the `workflow` scope. Use the web editor or a Codespace, or a fine-grained PAT with *Workflows: write* |
| "Invalid workflow file" / "error parsing called workflow" | Click the banner: it names the file and line. Run actionlint. A called workflow must live in `.github/workflows/` and have `on: workflow_call` |
| `The nested job 'build' is requesting 'packages: write', but is only allowed 'packages: none'` | The **caller job** must grant it: a reusable workflow can only keep or reduce what the calling job has (Reusing workflows → Access and permissions) |
| `denied: installation not allowed to Create organization package` / `permission_denied: write_package` | Org **Settings → Packages**: allow members to create private packages. If the package already exists: package page → **Package settings → Manage Actions access** → add `devops-daily` with *Write* |
| `docker exporter does not currently support exporting manifest lists` | `load: true` works for **one** platform only. Load amd64 for testing; build multi-arch only in the push step |
| `exec format error` on the arm64 test | QEMU isn't set up on that runner (`docker/setup-qemu-action`), or you forgot `--platform linux/arm64` on `docker run` |
| Tag push didn't start a run | The `on.push.tags` pattern didn't match (`v*`), or the workflow file doesn't exist **at the tagged commit** |
| Trivy fails on the *current* base image | Check it really is the newest `3.12.<patch>-slim`. If a fixed HIGH remains, a `.trivyignore` entry with a comment (CVE, why acceptable, review date) is allowed (criterion 7) |

## Plan (timed)

| Time | Block | What you do | Criteria | Push? |
|---|---|---|---|---|
| 0:00–0:10 | First push | NOTES.md, 3 lines | 0 | yes |
| 0:10–0:30 | Setup | Read, predict, move skeleton files | – | yes |
| 0:30–1:00 | C1a | Dockerfile + .dockerignore; `release.yml` with job `test` only → first green run | 1, 2 | yes |
| 1:00–1:40 | C1b | `container-test.sh`; add a build-and-test job (inline in release.yml is fine for now) with `load: true` → 5/5 | 3, 4 | **yes: pass line** |
| 1:40–2:20 | C2a | Move the build into `build-image.yml` (`workflow_call`), call it from `release.yml`; metadata-action tags; gha cache; record cold vs warm | 5, 6 | yes (≥ 2 runs) |
| 2:20–2:50 | C2b | Trivy gate. Drill: `FROM python:3.12.0-slim` → red at the scan step → back to current patch → green | 7 | yes (twice) |
| 2:50–3:20 | C2c | Login + push only when asked; **Run workflow** with `publish = true`; summary table | 8 | yes + manual run |
| 3:20–4:00 | C3a | Multi-arch for tags; `git tag v0.1.0` on your latest green commit and push it | 9, 11 | tag |
| 4:00–4:30 | C3b | `verify` job by digest on amd64 + arm64; if it needed fixes, tag `v0.1.1` (that's fine, say so in README) | 10, 12 | tag |
| 4:30–5:00 | C3c | README every section, third measurement run, clean-up | 6, 13, 14 | yes |

**Stop rule:** at 20:45, commit and push whatever you have. The review at 21:12 grades what is on the branch, its tags, its Actions runs and the GHCR package.

## Acceptance criteria (the evening review grades exactly these)

Paths are relative to `skills/gha-release/` unless they start with `.github/` or `days/`. "In CI" = the runs of `.github/workflows/release.yml` on `task/2026-12-03` (or on its `v*` tags where stated). IMAGE = `ghcr.io/huncho-lab/release-demo`.

**First push**
- [ ] **0.** `days/2026-12-03/NOTES.md` has the 3 top lines filled in (or an error pasted in Agent Hub), committed by you and pushed.

**C1, pass line (build and test the container in CI, nothing pushed)**
- [ ] **1.** `.github/workflows/release.yml` triggers on `push` to `task/**` with a `paths` filter (`skills/gha-release/**` + both workflow files), on `push` of tags `v*`, and on `workflow_dispatch` with a boolean input `publish` (default `false`). Top-level `permissions: contents: read`. Job `test` (exact runner label such as `ubuntu-24.04`, never `-latest`; `timeout-minutes` ≤ 10) runs the 8 given unit tests, shellcheck on `scripts/*.sh` and actionlint on both workflow files. Every `uses:` of an external action in both workflows is pinned to a 40-char commit SHA with a `# vX.Y.Z` comment.
- [ ] **2.** `Dockerfile`: `FROM python:3.12.<patch>-slim` (exact patch), `ARG`→`ENV` for `APP_VERSION` and `GIT_SHA`, OCI labels `org.opencontainers.image.source` (this repo's URL), `.revision`, `.version`; runs as `USER 10001`; copies only `app/server.py`; `EXPOSE 8080`; a `HEALTHCHECK` on `/healthz` without curl; exec-form `CMD`. `.dockerignore` excludes at least `.git`, `skeleton/`, `scripts/`, `app/test_server.py` and `__pycache__`.
- [ ] **3.** `scripts/container-test.sh <image-ref> <version> <git-sha>` (mode 100755, shellcheck clean): fewer than 3 arguments → usage on stderr, exit 2; waits up to ~30 s for `/healthz`; runs exactly 5 checks `healthz`, `version`, `git_sha`, `non_root` (uid 10001), `oci_labels` (revision == git-sha and source set), one `PASS <name>` / `FAIL <name>: <why>` line each, **all 5 always run**; last line `container-test: <n>/5 passed`; exit 0 only at 5/5, else 1 (with the last 20 lines of `docker logs`); the container is always removed (trap).
- [ ] **4.** In CI, on a branch push: the image is built with `docker/build-push-action` (`load: true`), `container-test.sh` prints `container-test: 5/5 passed` with the run's commit SHA as `<git-sha>`, **nothing is pushed** on branch pushes, and the latest branch run is green.

**C2, reusable workflow, cache, gate, first publish**
- [ ] **5.** `.github/workflows/build-image.yml` has `on: workflow_call` with inputs `image-name` (string, required), `push` (boolean, default false), `platforms` (string, default `linux/amd64`), `app-version` (string) and outputs `digest` and `tags` mapped from job outputs. `release.yml` job `image` (`needs: test`) calls it with `uses: ./.github/workflows/build-image.yml` and has job-level `permissions: contents: read, packages: write`; **no other job** has `packages: write`; no `secrets: inherit`, no PAT, no secret other than `GITHUB_TOKEN`.
- [ ] **6.** `docker/metadata-action` produces tags `sha-<7 chars>`, the branch tag (`task-2026-12-03`) and, on `v*` tags, `{{version}}` and `{{major}}.{{minor}}`; `APP_VERSION` and `GIT_SHA` are passed as build args; Buildx uses `cache-from`/`cache-to` `type=gha` with `mode=max`. The README's measurements table has 3 runs (cold, warm, last-Dockerfile-line change) with run links, and the warm build step is faster than the cold one.
- [ ] **7.** Trivy (action or binary, pinned) scans the loaded image with severity `CRITICAL,HIGH`, unfixed vulnerabilities ignored, and fails the job on findings. Drill: the run history has a run that **failed at the Trivy step** with `FROM python:3.12.0-slim`, followed by a green run on the current patch; README names 2+ CVE IDs from the red run. Any `.trivyignore` line has a comment with the reason.
- [ ] **8.** A `workflow_dispatch` run with `publish = true` pushed IMAGE with tags `sha-<7>` and `task-2026-12-03` (single platform); login uses `docker/login-action` with `github.actor` + `GITHUB_TOKEN`; in `build-image.yml` the push step comes **after** container-test and Trivy, so a failed check means no push. Its job summary has a table: image, tags, digest, size MB, build seconds, Trivy result.

**C3, release by tag, verify by digest**
- [ ] **9.** Tag `v0.1.0` (or a later `v0.1.x`) points at a commit on `task/2026-12-03`; its run is green and pushed IMAGE tags `0.1.x`, `0.1` and `sha-<7>` as a multi-arch image (`linux/amd64` + `linux/arm64`); `/version` of that image reports version `0.1.x` (no leading `v`).
- [ ] **10.** Job `verify` (`needs: image`, runs only when an image was pushed, separate fresh runner, timeout ≤ 10) pulls **by digest** (`IMAGE@sha256:…` from `needs.image.outputs.digest`, never by tag) and runs `container-test.sh` 5/5 against it on amd64, and on tag runs also on arm64 (QEMU, `--platform linux/arm64`); `docker buildx imagetools inspect` of the digest is in `$GITHUB_STEP_SUMMARY` and, for the `v0.1.x` run, lists both platforms.
- [ ] **11.** `concurrency` group per workflow + ref, `cancel-in-progress` true for branch runs and false for tag runs (one expression); every job has an exact runner label and a timeout; the amd64 image is ≤ 200 MB (from the summary table).
- [ ] **12.** The GHCR package `release-demo` is linked to `huncho-lab/devops-daily` (shows the repo on the package page, via the `source` label) and has the `0.1.x` and `task-2026-12-03` tags.

**Docs and hygiene**
- [ ] **13.** `README.md` has every section from its skeleton: badge, Mermaid pipeline diagram, event→push→tags table with the tags really created, 5 design decisions, measurements (criterion 6), scan drill (criterion 7), release (digest + imagetools output), 3 "what I learned" bullets in your own words.
- [ ] **14.** `skeleton/` removed; no TODO-only files left; `app/server.py` and `app/test_server.py` unchanged (sha256 below); no `__pycache__/` or `.venv/` committed; at least 3 commits of your own on the branch; no secrets or tokens anywhere.

```text
1b90c8ec7236d88fd9ec7ba35e6c40554a248e5357ad5cd819aa4cfa222fe602  skills/gha-release/app/server.py
d3a88a5832199a468adb59c90d23bb1f04f9bae6f3e072efdca6713ef90f1c07  skills/gha-release/app/test_server.py
```

## Hints (no solutions)

- Get C1 green with **one** workflow file first (build inline). Moving the build into `build-image.yml` is easier once you know the steps work.
- Reusable workflow outputs go three levels: step output (`echo "digest=..." >> "$GITHUB_OUTPUT"` or a step's `outputs`) → `jobs.<job>.outputs` → `on.workflow_call.outputs.<name>.value`. `docker/build-push-action` already exposes `digest` as a step output.
- `inputs.push` in a called workflow is a real boolean. In `release.yml`, `startsWith()` and `github.ref_type` (contexts reference) tell a tag run from a branch run; the same idea gives you the `cancel-in-progress` expression and the `app-version` (strip the `v`: `github.ref_name` + a shell step, or metadata-action's `version` output).
- metadata-action's tag rules only fire on matching events, so one list works for branches and tags. Its `labels` output can go straight into build-push-action's `labels:`. Read what `type=sha` produces by default.
- `load: true` + `tags: release-demo:ci` gives you a local image for `docker run` and Trivy. Multi-arch can't be loaded: build it in the push step only; with the gha cache the amd64 layers are reused.
- `docker image inspect --format '{{index .Config.Labels "org.opencontainers.image.revision"}}' <ref>` reads one label; `--format '{{.Size}}'` gives bytes.
- On the `verify` runner the image isn't local: `docker pull` by digest first. `docker run --platform linux/arm64` needs QEMU registered on **that** runner.
- Creating the tag: Codespace/terminal `git tag v0.1.0 && git push origin v0.1.0`. Browser route: **Releases → Draft a new release → choose a tag → create `v0.1.0` on target `task/2026-12-03`** (if no run appears, use the terminal route).
- For the cold measurement, the very first run with the cache step has an empty cache. Later you can see cache entries under **Actions → Caches**.
- "Why digest not tag": try `docker buildx imagetools inspect IMAGE:task-2026-12-03` before and after another publish run.

## Stretch goals (not graded, but noted in the review)

- Generate an SBOM (`sbom: true` / `provenance: mode=max` in build-push-action, or `anchore/sbom-action`) and upload it as an artifact.
- Sign the pushed digest keylessly with cosign (`id-token: write`) and verify the signature in `verify`.
- A scheduled weekly re-scan of `IMAGE:0.1` that opens an issue on new findings.
- Clean up old untagged versions with `actions/delete-package-versions` (keep the last 5).
- `.github/dependabot.yml` for `github-actions` and `docker` ecosystems so SHA pins and the base image get update PRs.

## Resources (official docs only)

- Reusing workflows (`workflow_call`, inputs, outputs, permissions): https://docs.github.com/en/actions/sharing-automations/reusing-workflows
- Workflow syntax (on, paths, tags, concurrency, permissions): https://docs.github.com/en/actions/writing-workflows/workflow-syntax-for-github-actions
- Expressions and functions (`startsWith`, `format`): https://docs.github.com/en/actions/writing-workflows/choosing-what-your-workflow-does/evaluate-expressions-in-workflows-and-actions
- Contexts (`github.ref_type`, `github.ref_name`, `needs`): https://docs.github.com/en/actions/writing-workflows/choosing-what-your-workflow-does/accessing-contextual-information-about-workflow-runs
- Passing information between jobs (job outputs): https://docs.github.com/en/actions/writing-workflows/choosing-what-your-workflow-does/passing-information-between-jobs
- `GITHUB_TOKEN` permissions: https://docs.github.com/en/actions/writing-workflows/choosing-what-your-workflow-does/controlling-permissions-for-github_token
- Working with the Container registry (GHCR, `source` label, Actions access): https://docs.github.com/en/packages/working-with-a-github-packages-registry/working-with-the-container-registry
- Publishing Docker images with GitHub Actions: https://docs.github.com/en/actions/use-cases-and-examples/publishing-packages/publishing-docker-images
- Docker Build GitHub Actions (build-push-action, metadata, cache, multi-platform): https://docs.docker.com/build/ci/github-actions/
- Cache management (`type=gha`): https://docs.docker.com/build/ci/github-actions/cache/
- Multi-platform builds: https://docs.docker.com/build/building/multi-platform/
- docker/metadata-action tag types: https://github.com/docker/metadata-action#tags-input
- Dockerfile reference (ARG, ENV, LABEL, USER, HEALTHCHECK, CMD): https://docs.docker.com/reference/dockerfile/
- OCI image annotations (label keys): https://github.com/opencontainers/image-spec/blob/main/annotations.md
- Trivy: https://trivy.dev/latest/docs/ · trivy-action: https://github.com/aquasecurity/trivy-action
- python image tags (pick the newest 3.12 patch): https://hub.docker.com/_/python
- actionlint: https://github.com/rhysd/actionlint · ShellCheck: https://github.com/koalaman/shellcheck
