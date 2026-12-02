# Incident drill: a broken Docker Compose stack (nginx → API → Redis), debugged in GitHub Actions, with an evidence collector, smoke test, hardening and a postmortem

- **Date:** 2026-12-02 (Wednesday)
- **Track:** Skills track, day 10 (topic: **incident troubleshooting scenario**, on Docker Compose this time; day 5 was the Kubernetes one)
- **Estimated time:** ~5 hours: **10 min first push**, **20 min setup/reading**, **C1 (60 min)**, **C2 (110 min)**, **C3 (~100 min)**
- **Branch:** `task/2026-12-02`
- **Work folder:** `skills/incident-compose/` (the workflow goes to `.github/workflows/incident-compose.yml` at the repo root)

> **Given, don't edit** (criteria 5 and 14 check them): `skills/incident-compose/TICKET.md`, `app/server.py` (the service, which is correct) and `broken/` (the Compose files exactly as deployed when it broke).
>
> Skeleton files in `skills/incident-compose/skeleton/` contain only TODO comments describing *what* each file must do. You write every line of Bash, YAML and Markdown yourself.

## The scenario

Read `skills/incident-compose/TICKET.md` first. Short version: a small production-style stack (**nginx** reverse proxy → **visits-api**, a tiny Python service → **Redis**) was "cleaned up" and redeployed with `docker compose up -d`. Since then the checkout visit counter is down. The ticket says there are **exactly 5 faults**, each with a different symptom, surfacing one after another; the last one only shows after a redeploy and silently loses data.

You get no shell on "the server". Like day 5, **GitHub Actions is your server**: Docker and Compose are preinstalled on the runner, so every `docker compose ...` you'd type during an incident goes into a workflow step, and its log (plus an evidence artifact your script collects) is what you read.

## Why it matters for DevOps jobs

Most small companies (and plenty of internal tools at big ones like AGCO) run on exactly this: a few containers in Docker Compose on a Linux VM behind nginx. The interview question "the site returns 502, walk me through it" is about this stack. Today trains the moves that answer it: **read the health status, read the logs, check what's published on which port, resolve names from inside the network, check where the data actually lives**, and do it in order instead of guessing. You also build two things real on-call teams have: an **evidence collector** (so the first 5 minutes of every incident are automatic) and a **smoke test that would have caught the bad deploy** in CI, which is the main action item of almost every postmortem.

Independent of every earlier task. The branches `task/2026-11-16` to `task/2026-12-01` stay parked: push any time and say `review now task/<date>` in Agent Hub.

## First push (10 min, no code) → criterion 0

Browser route: on https://github.com/huncho-lab/devops-daily switch to `task/2026-12-02`, open `days/2026-12-02/NOTES.md`, click the pencil, fill the 3 top lines, **Commit changes** to `task/2026-12-02`.

Terminal route:

```bash
git fetch origin && git switch task/2026-12-02
# edit days/2026-12-02/NOTES.md (3 lines at the top)
git add days/2026-12-02/NOTES.md && git commit -m "notes: start 2026-12-02" && git push
```

If anything fails, paste the exact error into Agent Hub (thread *tasks* or *review*). That counts as today's result.

## Setup (20 min)

1. Read `TICKET.md`, the docstring at the top of `app/server.py` (env vars and routes), `broken/compose.yaml` and `broken/nginx/default.conf`. In NOTES.md, **before running anything**, write down which lines look suspicious and why. (You'll compare with what the evidence says later. Being wrong is fine; that's the point.)
2. Pick a route:
   - **Browser only (fine for everything graded):** press `.` on the repo page (github.dev) to edit, push, and read results in the **Actions** tab and the uploaded artifacts.
   - **Codespace (faster feedback):** Docker works in a Codespace; `docker compose -f broken/compose.yaml up -d --wait` from `skills/incident-compose/`. Stop it when done.
   - **WSL / laptop** with Docker Desktop works the same.
3. Move the skeleton files into place (relative to `skills/incident-compose/` unless noted):
   - `skeleton/scripts/triage.sh`, `skeleton/scripts/smoke.sh` → `scripts/` (keep them executable: `git update-index --chmod=+x scripts/*.sh` if you moved them in the browser)
   - `skeleton/INCIDENT.md`, `skeleton/README.md` → `skills/incident-compose/`
   - `skeleton/incident-compose.yml` → `.github/workflows/incident-compose.yml` (repo root)
   - Add `evidence-*/` to a `.gitignore` (evidence goes to CI artifacts, not to Git). Delete `skeleton/` when everything is moved (criterion 14).

## Plan

### C1, pass line (60 min): see the incident with your own tooling
1. Workflow skeleton → job `broken` only: start `broken/`, expect `up --wait` to fail, keep going.
2. `scripts/triage.sh`: start with `ps.txt`, `health.txt` and `logs-*.txt`; the rest can come in C2. Upload `evidence-broken` as an artifact.
3. Download the artifact, read `health.txt`, and write the Detection section of INCIDENT.md. Commit, push.

### C2, fix and prove (110 min)
4. `cp -r broken compose` (one commit, no changes), then fix **one fault per commit** in `compose/`. After each push, read the new symptom in the logs/evidence. Fill the INCIDENT.md fault table as you go.
5. `scripts/smoke.sh`, job `fixed` (config → up --wait → smoke → triage → artifact), and the "smoke must exit 1 on broken" assertion in job `broken`.
6. The fifth fault: you only find it by doing what the ticket says must work (a redeploy). Write the drill step, watch it fail, then fix.

### C3, harden and prove again (100 min)
7. Harden `compose/compose.yaml` (criterion 10), keep everything green.
8. Persistence drill, config validation, shellcheck, job summary (criteria 11–12).
9. Finish INCIDENT.md and README.md (criterion 14).

## Acceptance criteria (graded by the evening review)

Paths relative to `skills/incident-compose/` unless they start with `.github/` or `days/`. "In CI" = visible in the **latest** run of `incident-compose.yml` on `task/2026-12-02` (logs, job summary or artifacts), unless stated otherwise.

**First push**
- [ ] 0. `days/2026-12-02/NOTES.md` has the 3 top lines filled in (or an error pasted in Agent Hub), committed by you and pushed.

**C1, pass line (see the incident)**
- [ ] 1. `.github/workflows/incident-compose.yml`: `push` on `task/**` with a `paths` filter (`skills/incident-compose/**` + the workflow file) and `workflow_dispatch`; top-level `permissions: contents: read`; every job on an exact runner label (no `-latest`) with `timeout-minutes` ≤ 10; every `uses:` pinned to a full 40-character SHA with a version comment.
- [ ] 2. Job `broken` runs `docker compose -f broken/compose.yaml up -d --wait`, records its **non-zero** exit code without failing the job, runs `scripts/triage.sh broken/compose.yaml evidence-broken`, uploads artifact **`evidence-broken`** with `if: always()`, and tears down with `down -v` under `if: always()`.
- [ ] 3. `scripts/triage.sh` (mode 100755, `shellcheck` clean): no arguments, one argument, or a missing compose file → exit 2 with a usage line on stderr; on the broken stack it exits **0** and writes `ps.txt`, `health.txt`, `ports.txt`, `logs-proxy.txt`, `logs-api.txt`, `logs-cache.txt`, `dns.txt`, `mounts.txt`, `http.txt` and `summary.md` as described in the skeleton. `health.txt` contains the api container's last health-check output; `http.txt` records `000` plus the curl exit code when no HTTP response comes back; containers that never started don't crash it.
- [ ] 4. `INCIDENT.md` → Detection quotes the **first** symptom exactly as Docker printed it (the `up --wait` error line **and** the last health-check output from `health.txt`) and links that run.

**C2, fix and prove**
- [ ] 5. `compose/` holds the fixed copy (`compose/compose.yaml`, `compose/nginx/default.conf`); `broken/` and `app/server.py` are byte-for-byte unchanged (sha256 below).
- [ ] 6. All **5** faults fixed, **one commit each**, each message naming the symptom; the INCIDENT.md fault table has 5 rows (symptom as observed, evidence command/file, root cause, fix commit SHA) matching the real faults, in the order they surfaced. The api healthcheck still checks **`/healthz`**, not `/readyz`.
- [ ] 7. `scripts/smoke.sh <base-url>` (mode 100755, `shellcheck` clean): exit 2 + usage on stderr without an argument; retries `/nginx-health` for up to ~30 s; the 5 checks from the skeleton (including **visits goes up by exactly 1**), one `PASS`/`FAIL` line each, all 5 run even when an early one fails, last line `smoke: <n>/5 passed`; exit 0 only when 5/5, else 1.
- [ ] 8. In CI, job `fixed`: `up -d --wait` succeeds, `smoke.sh http://127.0.0.1:8080` prints `smoke: 5/5 passed`, artifact **`evidence-fixed`** uploaded, and its `summary.md` shows every check OK.
- [ ] 9. In CI, job `broken`: a step asserts `smoke.sh` against the broken stack exits **exactly 1** (proving the smoke test would have caught this deploy), and that step is green.

**C3, harden and prove again**
- [ ] 10. `compose/compose.yaml` hardened: images unchanged and pinned; `cache` publishes **no** host port; `proxy` publishes only `127.0.0.1:8080` → container port 80; healthchecks on **all 3** services (proxy via `/nginx-health`, api via `/healthz`, cache via `redis-cli ping`); `depends_on` with `condition: service_healthy` for proxy→api and api→cache; `restart: unless-stopped` on all 3; memory **and** CPU limits on all 3; log rotation (`json-file` with `max-size` and `max-file`) on all 3; api runs with `user: "10001:10001"`, `read_only: true`, `cap_drop: [ALL]` and `security_opt: [no-new-privileges:true]`; Redis started with `--appendonly yes`. `docker compose -f compose/compose.yaml config -q` passes.
- [ ] 11. In CI, the persistence drill: read visits `N` through the proxy, `docker compose ... down` **without** `-v`, `up -d --wait` again, read visits: it is **`N+1`**; both numbers printed in the log. (On `broken/` the same drill gives `1` after the redeploy: you saw that while finding fault 5; mention the run in INCIDENT.md.)
- [ ] 12. In CI: `shellcheck` on both scripts and `config -q` run **before** `up`; a Markdown table in `$GITHUB_STEP_SUMMARY` with: broken `up` exit code, broken smoke exit code, fixed seconds-to-healthy, smoke `x/5`, drill visits `N → N+1`.
- [ ] 13. Latest run: **both jobs green**.
- [ ] 14. `INCIDENT.md`: every section filled (summary, impact, detection, timeline with run links, the 5-row table, 3+ contributing factors, five whys for one fault, went well/badly, **3+ action items** with type and owner, at least one of them done in this branch). `README.md`: every TODO section filled (badge, architecture diagram, how to run, the 5 faults in one line each, hardening table with a reason per row, results with a green run link + seconds-to-healthy from 3 runs + drill numbers, stretch or "not attempted", 3 "what I learned"). `skeleton/` removed; no TODO-only files; `evidence-*/` not committed (`.gitignore`); `sha256sum TICKET.md app/server.py broken/compose.yaml broken/nginx/default.conf` unchanged (see below); 3+ commits of your own besides the 5 fix commits; no secrets.

Given-file checksums (criterion 5/14):

```
7ce53c7e30405bcacbab669e11dd3a8182d8853ac91e0636ef3bd6892f531efb  TICKET.md
17ce8dc27b8989d284162c0b2e4f539a2102bf1d48f9cbe00424dd77175da680  app/server.py
d212cc4b229cece352205cacbae93491eedfee7fc58099143466d562274af200  broken/compose.yaml
80936765468b8229f71ec1d4f2fa440c3ff02f31077f9857d4ad3d9d91c055c4  broken/nginx/default.conf
```

## Unstick table

These point you at *where to look*, not at the answer. The order of the faults is part of the puzzle.

| Symptom | Where to look (official docs) |
|---|---|
| `up --wait` fails with something about a dependency / "unhealthy" | `docker inspect --format '{{json .State.Health}}' <container>` shows each health-check run and its output. Compose file reference → `healthcheck` and `depends_on`. Think: what tools exist in a `-slim` image? (Dockerfile reference → `HEALTHCHECK`, Python `urllib.request` docs) |
| `curl` to `127.0.0.1:8080` returns no HTTP response at all (curl exit 52 or 56) | Compare `docker compose ps` / `docker compose port proxy 80` with the port nginx `listen`s on. Compose file reference → `ports` (HOST:CONTAINER) |
| nginx answers but with `502 Bad Gateway` | `docker compose logs proxy`: nginx's error log names the upstream address and port it tried. nginx `proxy_pass` docs; the app's `PORT` |
| The api is healthy but `/readyz` or `/api/visits` returns 503 | Read the JSON error body. Compose networking: services reach each other by **service name**. Resolve names from inside the api container with `python -c "import socket; print(socket.gethostbyname('...'))"` |
| Everything works, then the counter starts at 1 after a redeploy | `docker inspect <cache container>` → `Mounts`. Where does the Redis image keep its data? (Docker Hub `redis` page, "start with persistent storage"; Redis persistence docs). Compose file reference → top-level `volumes` |
| A step must "fail on purpose" without failing the job | Bash: `cmd || rc=$?`; GitHub docs: `continue-on-error`, step outputs via `$GITHUB_OUTPUT` |
| `set -e` stops your smoke test after the first FAIL | Count failures in a variable and return/exit at the end; test commands inside `if` don't trigger `set -e` (Bash manual, "The Set Builtin") |
| triage.sh crashes on a container without a healthcheck | Go templates in `docker inspect --format`: `{{if .State.Health}}...{{else}}none{{end}}` |
| `read_only: true` or `user: 10001` breaks the api | It shouldn't for this app (it writes nothing); check the logs. Docker run reference → `--read-only`, `--user`, `--cap-drop`, `--security-opt` |
| The drill's visits come back as 1 even after your volume fix | Redis writes to disk on shutdown or per `appendonly`; check the cache logs during `down` (Redis persistence docs) |
| Artifact or pinning questions | `actions/upload-artifact` README; GitHub "Security hardening for GitHub Actions" (pin to full SHA) |

## Stretch goals (optional, not graded)

- A `regression` job that fails the workflow if anyone edits `broken/` or `app/server.py` (compare `sha256sum -c` against a checksum file you commit).
- `docker compose up` a **second** time with `scale api=2` behind nginx and show requests alternating between the two in the api logs (note what this means for `container_name` and published ports).
- Add an nginx JSON access log with `$request_id` and `$upstream_response_time`, and show one request traced from proxy log to api log by its id in the README.
- Measure mean time to recovery for a killed api container (`docker kill`) with `restart: unless-stopped` vs. without, 3 runs each.

## Resources (official docs only)

- Compose file reference, services (`healthcheck`, `depends_on`, `ports`, `volumes`, `restart`, `read_only`, `user`, `cap_drop`, `security_opt`, `logging`, `deploy.resources`): https://docs.docker.com/reference/compose-file/services/
- Compose file reference, top-level volumes: https://docs.docker.com/reference/compose-file/volumes/
- Networking in Compose: https://docs.docker.com/compose/how-tos/networking/
- Control startup order (`depends_on` + `service_healthy`): https://docs.docker.com/compose/how-tos/startup-order/
- `docker compose` CLI (`up --wait`, `ps`, `logs`, `exec`, `port`, `config`, `down`): https://docs.docker.com/reference/cli/docker/compose/
- `docker inspect` and format templates: https://docs.docker.com/reference/cli/docker/inspect/ · https://docs.docker.com/engine/cli/formatting/
- Dockerfile `HEALTHCHECK`: https://docs.docker.com/reference/dockerfile/#healthcheck
- Docker run security options: https://docs.docker.com/reference/cli/docker/container/run/#security-opt
- json-file logging driver: https://docs.docker.com/engine/logging/drivers/json-file/
- Official images: nginx https://hub.docker.com/_/nginx · python https://hub.docker.com/_/python · redis https://hub.docker.com/_/redis
- Redis persistence (RDB, AOF): https://redis.io/docs/latest/operate/oss_and_stack/management/persistence/
- nginx `proxy_pass`: https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_pass · `listen`: https://nginx.org/en/docs/http/ngx_http_core_module.html#listen
- Python `urllib.request`: https://docs.python.org/3/library/urllib.request.html · `socket.gethostbyname`: https://docs.python.org/3/library/socket.html
- curl exit codes: https://curl.se/docs/manpage.html#EXIT
- Bash manual, `set`: https://www.gnu.org/software/bash/manual/html_node/The-Set-Builtin.html
- ShellCheck: https://www.shellcheck.net/
- GitHub Actions workflow syntax: https://docs.github.com/en/actions/writing-workflows/workflow-syntax-for-github-actions
- GitHub Actions security hardening (pin to SHAs): https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions
- Job summaries and `$GITHUB_OUTPUT`: https://docs.github.com/en/actions/writing-workflows/choosing-what-your-workflow-does/workflow-commands-for-github-actions
- `actions/upload-artifact`: https://github.com/actions/upload-artifact
- Postmortem culture (Google SRE book): https://sre.google/sre-book/postmortem-culture/
