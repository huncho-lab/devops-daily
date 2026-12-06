# Docker, level 2: from a 900 MB image to a slim, hardened one (multi-stage, distroless, secrets, Compose)

- **Date:** 2026-12-06 (Sunday)
- **Track:** Skills track, day 14 (topic: **Docker**, level 2: day 1 on 17 Nov hardened an nginx image you didn't build; today you build a Go service from source with a multi-stage Dockerfile, take secrets out of the image, and prove every claim in CI)
- **Estimated time:** ~5 hours: **10 min first push**, **20 min setup**, **C1 (70 min)**, **C2 (110 min)**, **C3 (~90 min)**
- **Branch:** `task/2026-12-06`
- **Work folder:** `skills/docker-slim/` (the workflow goes to `.github/workflows/` at the repo root)

> **Given, don't edit** (criterion 14 checks the sha256): everything in `skills/docker-slim/app/` (notesd, a small Go notes API, and its 8 tests) and `skills/docker-slim/naive/Dockerfile` (the "works on my machine" image a teammate shipped). Read the comment block at the top of `app/main.go`: it is the API contract. You don't need to write any Go.
>
> Skeleton files in `skills/docker-slim/skeleton/` contain only TODO comments describing *what* each file must do. You write every line of Dockerfile, YAML, shell and Markdown yourself.

## What's new

- **Build from source, not from someone else's image.** The naive image is `golang:1.24` + the whole source tree + a token baked in: roughly 900 MB, running as root, with a shell and a compiler inside. You cut it to **≤ 20 MB** with a multi-stage build (compile in `golang`, ship only the static binary on `distroless/static:nonroot`).
- **Secrets done properly.** The naive image leaks its token through `ENV` and `docker history`. You prove the leak, remove it, and give the token to the container at runtime with a Compose `secrets:` file that never enters Git or the image.
- **No shell in the final image** means no `curl` for health checks and no `mkdir` for volumes. You'll solve both the way production images do (the binary's own `-healthcheck` flag; preparing `/data` in the build stage).
- **Measured, not claimed:** size before/after, layer count, cold vs warm build with the GitHub Actions cache, and a reproducible-build check (two clean builds, same binary sha256).
- **Browser-only route works.** A GitHub Codespace has Docker and Go preinstalled; GitHub Actions runs everything that is graded. No cloud account, no registry, no token, no card.
- **Independent of every earlier task.** Branches `task/2026-11-16` to `task/2026-12-05` stay parked: push any time and say `review now task/<date>` in Agent Hub.
- **Days not fitting right now?** One line in Agent Hub, thread *tasks*: `lighter tasks`, `pause until <date>`, `weekends only`. The next brief adapts.

## Goal

```
skills/docker-slim/app (Go, given)
        │  docker build -f naive/Dockerfile      → notesd:naive   ~900 MB, root, shell, token in ENV + history   (image-report: FAIL)
        │  docker build -f Dockerfile (yours)    → notesd:slim    ≤ 20 MB, uid 65532, no shell, no secrets      (image-report: ok)
        ▼
compose.yaml: notesd:slim · 127.0.0.1:8080 · read-only root · cap_drop ALL · no-new-privileges · volume /data · secret /run/secrets/api_token
        ▼
smoke.sh 7/7 · persistence drill · reproducible binary · summary table in GitHub Actions
```

## Why it matters for DevOps jobs

AGCO's DevOps intern posting lists Docker next to GitHub Actions and Linux servers. In interviews, "how would you make this image smaller and safer?" is one of the most common Docker questions, and the expected answer is exactly today's list: multi-stage builds, minimal base images, non-root users, layer order for caching, no secrets in layers, health checks, read-only filesystems. Small images pull faster (faster deploys and autoscaling), have fewer packages for scanners to flag, and give an attacker no shell to use. Having a before/after table with your own numbers in a README is a much stronger CV line than "familiar with Docker".

## First push (10 min, no code) → criterion 0

Browser route: on https://github.com/huncho-lab/devops-daily switch to `task/2026-12-06`, open `days/2026-12-06/NOTES.md`, click the pencil, fill the 3 top lines, **Commit changes** to `task/2026-12-06`.

Terminal route:

```bash
git fetch origin && git switch task/2026-12-06
# edit days/2026-12-06/NOTES.md (3 lines at the top)
git add days/2026-12-06/NOTES.md && git commit -m "notes: start 2026-12-06" && git push
```

If anything fails, paste the exact error into Agent Hub (thread *tasks* or *review*). That counts as today's result.

## Setup (20 min)

1. **Codespace (recommended):** repo page → **Code** → **Codespaces** → create on branch `task/2026-12-06`. `docker version` and `go version` should both work. Stop the Codespace when you're done (free monthly quota).
2. Run the given tests: `cd skills/docker-slim/app && go test -v ./...` (8 pass). Run it once without Docker: `DATA_DIR=/tmp/notes API_TOKEN_FILE=/tmp/tok go run .` and in a second terminal `curl -s localhost:8080/version`, `curl -s localhost:8080/api/whoami`, `curl -s -XPOST localhost:8080/api/notes -d '{"text":"hi"}'`.
3. Build and poke the naive image (from the repo root):
   ```bash
   docker build -f skills/docker-slim/naive/Dockerfile -t notesd:naive skills/docker-slim/app
   docker image ls notesd:naive
   docker history --no-trunc notesd:naive | grep -i token
   docker run --rm notesd:naive env | grep -i token
   docker run --rm --entrypoint id notesd:naive
   ```
4. Move the skeleton files (each file's header says where): `skeleton/Dockerfile` → `Dockerfile`, `skeleton/dockerignore` → `Dockerfile.dockerignore`, `skeleton/compose.yaml` → `compose.yaml`, `skeleton/gitignore` → `.gitignore`, `skeleton/scripts/` → `scripts/` (keep mode 755: `git mv` does), `skeleton/README.md` → `README.md`, `skeleton/docker-slim.yml` → `.github/workflows/docker-slim.yml` (repo root). Delete `skeleton/` once everything is moved (criterion 14).
5. Fill the "predictions" block in NOTES.md before you build anything.

## Step-by-step plan

| Block | Time | Do | Criteria |
|---|---|---|---|
| First push | 10 min | NOTES.md top 3 lines | 0 |
| Setup | 20 min | Codespace, given tests, naive image poked, skeleton moved | – |
| **C1** pass line | 70 min | Workflow with `test` + `naive` jobs → your multi-stage `Dockerfile` + `Dockerfile.dockerignore` → `slim` job builds it and enforces ≤ 20 MB | 1–4 |
| **C2a** | 45 min | `image-report.sh` (naive FAIL, slim ok) and `smoke.sh` (7 checks) | 5–6 |
| **C2b** | 65 min | `compose.yaml` hardened + secret file → compose steps in CI: up `--wait`, smoke 7/7, no-leak checks, persistence drill | 7–9 |
| **C3** | 90 min | Cache mounts + GHA cache with timed runs, reproducible-binary check, diagnostics + summary table, README | 10–14 |

Push after every block. A red run with a clear error is progress; paste it in NOTES.md.

## Acceptance criteria (the evening review grades exactly these)

Paths are relative to `skills/docker-slim/`. "In CI" = the latest run of `.github/workflows/docker-slim.yml` on `task/2026-12-06`. SLIM = `notesd:slim` built from your `Dockerfile` with `APP_VERSION=1.0.0` and `GIT_SHA=<first 7 chars of the commit SHA>`.

**First push**
- [ ] 0. `days/2026-12-06/NOTES.md` has the 3 top lines filled in (or an error pasted in Agent Hub), committed by you and pushed.

**C1, pass line: measure the naive image, build the slim one**
- [ ] 1. Workflow: `push` on `task/**` with a paths filter (`skills/docker-slim/**` + the workflow file) and `workflow_dispatch`; `permissions: contents: read`; concurrency per workflow + ref; every job `runs-on: ubuntu-24.04` with `timeout-minutes` ≤ 15; every `uses:` pinned to a 40-char SHA with a version comment. Job `test`: `gofmt -l` prints nothing, `go vet` clean, `go test -v` shows the 8 given tests passing, `shellcheck scripts/*.sh` clean.
- [ ] 2. Job `naive` builds `naive/Dockerfile` (context `app/`), prints its size in MB and its layer count, and prints the `docker history --no-trunc` line that leaks the token.
- [ ] 3. Your `Dockerfile` is multi-stage: builder `golang:1.24.<patch>-bookworm` (exact patch); `go.mod` copied and `go mod download` run **before** the sources are copied; static binary (`CGO_ENABLED=0`, `-trimpath`, `-buildvcs=false`, `-ldflags "-s -w -X main.version=… -X main.commit=…"` from `ARG APP_VERSION` / `ARG GIT_SHA`); final stage `gcr.io/distroless/static-debian12:nonroot@sha256:…` (or `scratch`, justified in README) containing only the binary and an empty `/data` owned by `65532:65532`; numeric `USER 65532:65532`; OCI labels `org.opencontainers.image.source`, `.revision`, `.version`; `EXPOSE 8080`; exec-form `HEALTHCHECK` using `-healthcheck`; exec-form `ENTRYPOINT`; no `ARG`/`ENV`/file containing a token. `Dockerfile.dockerignore` is an allowlist (`*` then `!` lines) that keeps `*_test.go` out.
- [ ] 4. Job `slim` (needs `test`) builds SLIM with `docker/build-push-action` (`load: true`), prints size MB and layers, and **fails the job** if size > 20 MB; the log shows SLIM is ≥ 95 % smaller than the naive image.

**C2, prove it: reports, smoke test, Compose with a runtime secret**
- [ ] 5. `scripts/image-report.sh <image>` (mode 100755, shellcheck clean): no argument → usage on stderr, exit 2; prints the 8 `key=value` lines from the skeleton in order (`size_mb`, `layers`, `user`, `entrypoint`, `healthcheck`, `shell`, `env_secrets`, `history_secrets`) and last line `image-report: <image> ok|FAIL`. In CI: on the naive image `user=root`, `shell=yes`, `env_secrets=1`, `history_secrets` ≥ 1, verdict FAIL and exit code asserted to be **exactly 1**; on SLIM `user=65532:65532`, `healthcheck=yes`, `shell=no`, both secret counts 0, verdict ok, exit 0.
- [ ] 6. `scripts/smoke.sh <base-url> <version> <commit>` (mode 100755, shellcheck clean): fewer than 3 args → exit 2; waits ~30 s for `/healthz`; the 7 checks `healthz`, `version` (version **and** commit), `non_root` (uid 65532), `read_only`, `no_shell`, `secret`, `notes_write` (count +1 exactly), one `PASS`/`FAIL` line each, all 7 always run; last line exactly `smoke: n/7 passed`; exit 0 only at 7/7. In CI it also runs once with a wrong version (`9.9.9`) and that exit code is asserted to be exactly 1.
- [ ] 7. `compose.yaml`: service `notesd`, image `notesd:slim` with a `build:` section (context `./app`, dockerfile `../Dockerfile`, args `APP_VERSION`/`GIT_SHA`); port `127.0.0.1:8080:8080` only; `read_only: true`; `cap_drop: [ALL]`; `security_opt: [no-new-privileges:true]`; `user: "65532:65532"`; named volume `notes-data` at `/data`; secret `api_token` from `./secrets/api_token.txt`; nothing secret in `environment:`; healthcheck via `-healthcheck`; memory + CPU limits; `pids_limit`; json-file logging with `max-size` + `max-file`; `restart: unless-stopped`. `docker compose config -q` passes in CI.
- [ ] 8. In CI: the token file is generated (`openssl rand -hex 16`, masked, never committed: `secrets/` is in `.gitignore`); `docker compose up -d --wait` succeeds; `smoke.sh` prints `smoke: 7/7 passed`; `/api/secret` `sha256_prefix` equals the first 8 hex chars of `sha256sum` of the token file (asserted); the token string is asserted **absent** from `docker compose logs`, `docker inspect` of the container and `docker history --no-trunc notesd:slim`.
- [ ] 9. Persistence drill in CI: POST 2 notes → `count` = N; `docker compose down` (no `-v`) → `up -d --wait` → `count` still N; `down -v` → `up -d --wait` → `count` = 0. All three numbers printed.

**C3, cache, reproducibility, summary, docs**
- [ ] 10. Both `RUN` lines in the builder that touch Go use BuildKit cache mounts (`--mount=type=cache` for the module cache and the build cache); `build-push-action` uses `cache-from`/`cache-to: type=gha` (`mode=max`). README has a table of 2+ runs (cold, warm) with run links and the build seconds measured in the workflow, and explains why the `go build` layer reruns on every commit (hint: `GIT_SHA`) and what the cache mount still saves.
- [ ] 11. Reproducible-binary check in CI: two `--no-cache` builds with identical build args; `/notesd` extracted from each (`docker create` + `docker cp`); the two sha256 values are printed and asserted equal.
- [ ] 12. `if: always()` diagnostics: `docker compose ps`, `docker compose logs`, `docker inspect --format '{{json .State.Health}}'` of the container, then `docker compose down -v`.
- [ ] 13. `$GITHUB_STEP_SUMMARY` table: naive size/layers, SLIM size/layers, reduction %, image-report verdicts (naive FAIL / slim ok), smoke x/7, persistence N → N → 0, reproducible yes/no, slim build seconds. The latest run has **every job green**.
- [ ] 14. Docs and hygiene: README has every section from the skeleton (badge, Mermaid build-stage diagram, before/after table with your CI numbers, 5+ Dockerfile decisions with reasons, build-time vs runtime secrets, Compose hardening table, cache + reproducibility results, how to run, 3 "what I learned"); `skeleton/` removed; no TODO-only files; `app/` and `naive/` unchanged (sha256 below); scripts are mode 100755; no token, `secrets/` folder or binary committed; 3+ own commits.

Given-file checksums (`sha256sum` from `skills/docker-slim/`):

```
f3e1a123bb7d47c29fcbe145c20ffefcc5ca3c053e0d7c29d868210a3fb8e599  app/main.go
929c39bffd0f4cc1395236fbf11fad688b0bab534423173677ee1f244aa58fd3  app/main_test.go
efd3757c741f828b8e2453ce8c9ea3483432755343b1bb601e126f2fdce520e8  app/go.mod
5ab95834e1a5f1b21d338a1cdac1fb802e640f8885c7cced2d56081c4676966d  app/static/index.html
27d7fc752808d7b8f04da62d98364e5131da7709fded499037bf9c3db7bac423  naive/Dockerfile
```

## Hints (not solutions)

- **Layer order is cache order.** Anything that changes often (sources, build args) goes as late as possible. `COPY go.mod ./` + `go mod download` before `COPY . .` is the Go version of `COPY package*.json` + `npm ci`.
- **Static or it won't start.** On distroless/static or scratch, a binary linked against glibc fails with the confusing `exec /notesd: no such file or directory`. `CGO_ENABLED=0` fixes it.
- **The non-root user can't create `/data` at runtime.** Make the empty directory in the build stage and `COPY --from=build --chown=65532:65532` it. A new named volume copies the image directory's ownership on first mount.
- **Exec form everywhere.** `HEALTHCHECK CMD ["/notesd", "-healthcheck"]` and `ENTRYPOINT ["/notesd"]`. The shell form needs `/bin/sh`, which your final image doesn't have.
- **Digest pin:** `docker buildx imagetools inspect gcr.io/distroless/static-debian12:nonroot` prints the digest. Keep the tag in a comment so a human can read it.
- **Build-time vs runtime secrets:** `ARG`/`ENV` values are stored in the image config and history forever. Use `RUN --mount=type=secret` when the *build* needs a secret (private module proxy, say), and a mounted file (Compose/Kubernetes secrets) when the *app* needs it at runtime. Today it's the second.
- **`image-report.sh` shell check:** `docker run --rm --entrypoint /bin/sh <image> -c true` exits non-zero when there is no shell; capture the exit code instead of letting `set -e` kill the script.
- **Size in MB:** `docker image inspect -f '{{.Size}}'` gives bytes; divide by 1,000,000 (say which MB you use in the README).
- **Timing a step:** `start=$(date +%s)` … `echo "seconds=$(( $(date +%s) - start ))" >> "$GITHUB_OUTPUT"`.
- **Reproducible Go builds:** same toolchain + same flags + `-trimpath` + `-buildvcs=false` give the same bytes (see the Go blog post below). If your two hashes differ, compare `go version -m` output of both binaries.

### Unstick table

| Symptom | Official fix |
|---|---|
| `exec /notesd: no such file or directory` | Binary is dynamically linked: build with `CGO_ENABLED=0` |
| `storage: open /data/notes.jsonl: permission denied` | `/data` is owned by root: create it in the build stage and copy it with `--chown=65532:65532`; remove the old volume with `down -v` |
| `storage: ... read-only file system` | `/data` isn't a volume: with `read_only: true` only volumes and tmpfs are writable |
| `the --mount option requires BuildKit` | Put `# syntax=docker/dockerfile:1` on line 1; buildx/build-push-action use BuildKit by default |
| `secret "api_token": file ... not found` | Generate `secrets/api_token.txt` before `compose up` (it's gitignored on purpose) |
| `dependency failed to start: container ... is unhealthy` / `--wait` exits 1 | `docker inspect --format '{{json .State.Health}}' <container>` shows the health-check output |
| `/api/secret` returns 503 inside Compose | The secret must appear at `/run/secrets/api_token` (Compose's default target for a secret named `api_token`) and be readable by uid 65532 |
| `docker: Error response from daemon: ... executable file not found` in image-report | Expected for the shell probe on SLIM; record `shell=no` |
| `refusing to allow ... to create or update workflow` on `git push` | Token lacks the `workflow` scope: use the web editor or a Codespace |

## Stretch goals (not graded)

- Compare three final bases in the README: `scratch`, `distroless/static:nonroot`, `alpine` (size, shell, CA certs, user handling).
- Add an SBOM and provenance attestation (`sbom: true`, `provenance: mode=max` in build-push-action) and print `docker buildx imagetools inspect --format '{{json .SBOM}}'`.
- Scan both images with Trivy (pinned action) and put the CVE counts in the before/after table.
- Multi-arch SLIM (`linux/amd64,linux/arm64`) using Go cross-compilation (`--platform=$BUILDPLATFORM` + `TARGETOS`/`TARGETARCH`) instead of QEMU, and compare build times.
- A `dev` Compose profile using `develop.watch` to rebuild on file changes.

## Resources (official docs)

- Multi-stage builds: https://docs.docker.com/build/building/multi-stage/
- Build cache and cache mounts: https://docs.docker.com/build/cache/optimize/#use-cache-mounts
- GitHub Actions cache backend: https://docs.docker.com/build/cache/backends/gha/
- Build secrets: https://docs.docker.com/build/building/secrets/
- `.dockerignore` (incl. `<Dockerfile>.dockerignore`): https://docs.docker.com/build/concepts/context/#dockerignore-files
- Dockerfile reference (`USER`, `HEALTHCHECK`, `ENTRYPOINT`, `LABEL`): https://docs.docker.com/reference/dockerfile/
- `docker history`: https://docs.docker.com/reference/cli/docker/image/history/
- Compose secrets: https://docs.docker.com/compose/how-tos/use-secrets/
- Compose services reference (`read_only`, `cap_drop`, `security_opt`, `pids_limit`, `logging`, `deploy.resources`): https://docs.docker.com/reference/compose-file/services/
- `docker compose up --wait`: https://docs.docker.com/reference/cli/docker/compose/up/
- Distroless images: https://github.com/GoogleContainerTools/distroless
- Go build flags (`-trimpath`, `-ldflags`, `-buildvcs`): https://pkg.go.dev/cmd/go
- Perfectly reproducible Go toolchains: https://go.dev/blog/rebuild
- OCI image annotations: https://github.com/opencontainers/image-spec/blob/main/annotations.md
- docker/build-push-action: https://github.com/docker/build-push-action
- Pinning actions to a full SHA: https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions#using-third-party-actions
