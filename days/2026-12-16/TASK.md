# Docker level 3: PID 1, signals and resource limits (why `docker stop` takes 10 seconds, zombies, OOM kills, CPU throttling, and a container doctor that explains all of it from `docker inspect`)

- **Date:** 2026-12-16 (Wednesday)
- **Track:** Skills track, day 24 (topic: **Docker**, level 3. Day 1 on 17 Nov hardened someone else's nginx image, day 14 on 6 Dec built a slim distroless image from source. Today the image is not the problem: **what happens while the container runs and stops** is)
- **Estimated time:** ~5 hours: first push 10 min, setup 20 min, C1 70 min, C2 100 min, C3 100 min
- **Branch:** `task/2026-12-16`
- **Work folder:** `skills/docker-pid1/` (plus `.github/workflows/docker-pid1.yml` at the repo root)

Same short format as the last days: 10 criteria. **If you only have 2 hours, do the first push and C1** (one Python script and its tests, no Docker at all). That is a complete, reviewable result. No account, card or token: a Codespace is enough (it has Docker and Python), and GitHub Actions runs everything graded.

## Goal

`jobd` (given) is a tiny job runner: you POST a job, it sleeps for a while, then writes `<id> done` to `/data/jobs.log`. It handles `SIGTERM` properly: it stops taking work, finishes what is in flight (up to `GRACE_SECONDS`), logs a `shutdown` line and exits 0. The given **naive** image still loses jobs: `docker stop` hangs for 10 seconds and then kills it. You find out why, fix it, and then put the container under pressure: memory, CPU and process limits, each with a drill that shows what the kernel does when the limit is hit.

You build:

1. `doctor.py`: reads `docker inspect` JSON and says why each container stopped (exit 137 = SIGKILL, or OOM?) and what is risky (shell-form PID 1, no limits, root, no healthcheck). Exact output on a given fixture.
2. A fixed `Dockerfile` + stop drills: naive vs fixed, idle and with a job in flight, timed and asserted in CI. A zombie drill with and without an init process.
3. `compose.yaml` with memory/CPU/pids limits, a script that reads the container's cgroup v2 files, and OOM / restart / throttling / pids drills. Then `doctor.py` runs on the real OOM-killed container.

## Why it matters for DevOps jobs

"Our container takes 10 seconds to stop", "the pod restarts with exit code 137", "it's OOMKilled but the app only uses 60 MB", "CPU is at 50% but requests are slow" are everyday tickets, and the same mechanics sit under Kubernetes (`terminationGracePeriodSeconds`, `OOMKilled`, CPU limits = CFS throttling, `pids` limits). Interviewers love "what is PID 1 in a container and why does it matter?" and "what does exit code 137 mean?". Reading `docker inspect` quickly is how you answer those during an incident, so today you automate it.

## What you are given (don't edit; `SHA256SUMS` checks them)

```
skills/docker-pid1/
  app/jobd.py               the service (read the docstring: endpoints, settings, signal behaviour)
  app/test_jobd.py          its 8 tests: python3 -m unittest discover -s app -v   (from skills/docker-pid1)
  naive/Dockerfile          the naive image (shell-form CMD + wrapper script); build: docker build -f naive/Dockerfile -t jobd:naive .
  naive/start.sh            the wrapper script it runs
  naive/Dockerfile.dockerignore   context filter for the naive build only
  fixtures/containers.json  docker inspect output of 10 containers (see fixtures/README.md)
  SHA256SUMS                run from skills/docker-pid1: sha256sum -c SHA256SUMS
  skeleton/                 TODO-only files: scripts/doctor.py, tests/test_doctor.py, Dockerfile, dockerignore,
                            compose.yaml, scripts/stop-drill.sh, scripts/cgroup-report.sh, docker-pid1.yml,
                            gitignore, README.md
```

`SHA256SUMS` itself has sha256 `cd8195dea4e107e1f8302d301102080fec8a854c28493b3c3591689279edc924`.

## Doctor contract (`scripts/doctor.py`)

**Input:** the text `docker inspect` prints: a JSON array of container objects, or a single object. Anything else (bad JSON, a number, a list item without `Name` or `State`) → `ValueError`; the CLI prints `doctor: error: <why>` on stderr and exits 3.

**Exit reason** (`exit_reason(status, exit_code, oom_killed)`), first rule that applies:

| Rule | Reason |
|---|---|
| status is `running` | `running` |
| code 0 | `ok` |
| code 137 and OOMKilled | `oom-killed` |
| 125 / 126 / 127 | `docker-run-failed` / `not-executable` / `not-found` |
| 129..192 and `signal.Signals(code - 128)` exists | `signal:<NAME>` (137 → `signal:SIGKILL`, 143 → `signal:SIGTERM`, 139 → `signal:SIGSEGV`, 130 → `signal:SIGINT`) |
| anything else (1, 2, 255, …) | `app-error` |

**Findings** (`findings(container)`); `argv` = `(Config.Entrypoint or []) + (Config.Cmd or [])`:

| id | severity | when |
|---|---|---|
| `oom-killed` | crit | `State.OOMKilled` is true |
| `crash-loop` | crit | `RestartCount >= 3` |
| `unhealthy` | crit | `State.Health.Status == "unhealthy"` |
| `pid1-shell-form` | warn | `HostConfig.Init` not true and `argv[:2] == ["/bin/sh", "-c"]` |
| `pid1-wrapper-script` | warn | `HostConfig.Init` not true, not shell form, and the basename of `argv[0]` ends with `.sh` |
| `runs-as-root` | warn | `Config.User` is `""`, `"root"`, `"0"`, or starts with `0:` or `root:` |
| `no-memory-limit` | warn | `HostConfig.Memory` is 0 or missing |
| `no-healthcheck` | warn | no healthcheck (missing, empty `Test`, or `Test[0] == "NONE"`) **and** (status is `running` or `restarting`, **or** restart policy is `always`, `unless-stopped` or `on-failure`) |
| `no-cpu-limit` | info | `NanoCpus` is 0/missing **and** `CpuQuota` is not > 0 |
| `no-pids-limit` | info | `PidsLimit` is null/missing or <= 0 |
| `no-restart-policy` | info | status is `running` and restart policy name is `""` or `"no"` |

Findings are listed by severity (crit, warn, info), then alphabetically.

**Text output:** one line per container, sorted by name without the leading `/`:
`<name> <status> exit=<ExitCode> <reason> findings=<id,id,...|none>`, then
`doctor: <n> containers, <c> crit, <w> warn, <i> info`. Exit 2 if any crit, 1 if any warn, else 0.
`--format json`: `{"containers": [{"name", "status", "exit_code", "reason", "findings": [{"id", "severity"}]}], "totals": {"crit", "warn", "info"}}`.

**Expected for `fixtures/containers.json`** (checked against a private reference implementation; exit code 2):

```
api-fixed running exit=0 running findings=none
api-naive exited exit=137 signal:SIGKILL findings=no-memory-limit,pid1-shell-form,runs-as-root,no-cpu-limit,no-pids-limit
cron-runner exited exit=0 ok findings=none
db running exit=0 running findings=pid1-wrapper-script
migrate exited exit=1 app-error findings=no-healthcheck,no-memory-limit,runs-as-root,no-cpu-limit,no-pids-limit
proxy running exit=0 running findings=no-memory-limit,pid1-wrapper-script,runs-as-root,no-cpu-limit,no-pids-limit
sidecar-crash restarting exit=139 signal:SIGSEGV findings=crash-loop,no-healthcheck
stopper exited exit=143 signal:SIGTERM findings=runs-as-root
web-legacy running exit=0 running findings=no-healthcheck,runs-as-root
worker-oom exited exit=137 oom-killed findings=crash-loop,oom-killed,unhealthy,pid1-wrapper-script,no-cpu-limit,no-pids-limit
doctor: 10 containers, 4 crit, 15 warn, 8 info
```

Worth noticing before you code: why does `api-naive` (exited, restart `no`) get no `no-healthcheck`, but `migrate` does? Why does `cron-runner` get nothing? And `proxy` and `db` are official images whose entrypoint scripts end with `exec "$@"`: is `pid1-wrapper-script` right about them? (Answer in the README.)

## Drill numbers (what CI must assert)

| Drill | Naive image | Fixed (init, `GRACE_SECONDS=15`, stop timeout 20 s) |
|---|---|---|
| idle `docker stop` | >= 9 s, exit 137 | < 3 s, exit 0 |
| 13 s job, stop 1 s after posting it | exit 137, job `lost` | exit 0, job `finished`, `shutdown` log line with `finished` 1 |
| 30 s job | (not needed) | exit 1, `abandoned` 1, stopped in < 18 s |
| `/spawn?n=5&hold=0.2`, wait 2 s, `/stats` zombies | (not needed) | 5 **without** `--init`, 0 **with** it |

| Limits drill (compose service) | Expected |
|---|---|
| `cgroup-report.sh` | `memory_max=134217728`, `memory_swap_max=0`, `cpu_max=50000 100000`, `pids_max=64` |
| `/alloc?mb=50` | 200 `{"held_mb": 50}` (the limit isn't too tight) |
| `/alloc?mb=200` in a separate `docker run --memory 128m --memory-swap 128m` (no restart) | exited, exit 137, `OOMKilled` true; `doctor.py` says `oom-killed` and exits 2 |
| `/alloc?mb=200` on the compose service | `RestartCount` >= 1 and healthy again within 30 s |
| `/burn?seconds=3` at `cpus: 0.5` | `nr_throttled` grows; `wall_s` >= 1.6 × 3 |
| `/spawn?n=100&hold=5` at `pids_limit: 64` | 503 `spawn: failed after k` with k < 64; `/healthz` 200 again after ~6 s |

## First push (10 min, no code): criterion 0

On GitHub, switch to `task/2026-12-16`, open `days/2026-12-16/NOTES.md`, click the pencil, fill in the 3 top lines and commit to that branch. If something fails, paste the error in Agent Hub; that counts.

## Setup (20 min)

1. **Codespace (recommended):** repo page → **Code** → **Codespaces** → create on `task/2026-12-16`. Stop it when you're done.
2. Check the given files: `cd skills/docker-pid1 && sha256sum -c SHA256SUMS && python3 -m unittest discover -s app -v` (8 OK, about 10 s).
3. See the problem with your own eyes before reading any hint:
   ```bash
   docker build -f naive/Dockerfile -t jobd:naive .
   docker run -d --name naive -p 8081:8080 jobd:naive
   docker exec naive ps -o pid,ppid,cmd 2>/dev/null || docker exec naive cat /proc/1/cmdline   # who is PID 1?
   time docker stop naive && docker inspect -f '{{.State.ExitCode}} {{.State.OOMKilled}}' naive
   docker rm naive
   ```
   Fill in the **Predictions** table in NOTES.md first.
4. Move the skeleton: `scripts/`, `tests/`, `Dockerfile`, `compose.yaml`, `README.md` → `skills/docker-pid1/`; `dockerignore` → `skills/docker-pid1/Dockerfile.dockerignore`; `gitignore` → `skills/docker-pid1/.gitignore`; `docker-pid1.yml` → `.github/workflows/`. Delete `skeleton/`. `chmod 755 scripts/*.sh scripts/doctor.py`.

## Plan

### C1, pass line (70 min): the doctor
1. (40 min) `load`, `exit_reason`, `findings`, `report`, `main` following the contract.
2. (20 min) Tests: the fixture report exactly, then the edge cases listed in the skeleton.
3. (10 min) Workflow job `lint`; push; get it green.

### C2 (100 min): PID 1 and signals
4. (25 min) Your `Dockerfile` + `Dockerfile.dockerignore`. `docker build -t jobd:fixed .`, run it, `docker exec` + `/proc/1/cmdline`.
5. (35 min) `stop-drill.sh`; run all drills locally first, write the numbers in NOTES.md.
6. (20 min) Zombie drill with and without `--init`.
7. (20 min) Job `signals` in the workflow with every assertion of the drill table.

### C3 (100 min): limits
8. (25 min) `compose.yaml` + `cgroup-report.sh`.
9. (45 min) OOM, restart, CPU and pids drills; `doctor.py` on the OOM-killed container; job `limits`.
10. (30 min) Step summary table, README.

## Acceptance criteria (paths relative to `skills/docker-pid1/`; "in CI" = the latest run of `docker-pid1.yml` on `task/2026-12-16`)

**First push**
- [ ] 0. `days/2026-12-16/NOTES.md` has the 3 top lines filled in (or an error pasted in Agent Hub), committed by you and pushed.

**C1, pass line**
- [ ] 1. `scripts/doctor.py` (stdlib only, 100755) exports `load`, `exit_reason`, `findings`, `report`, `main` and follows the doctor contract: on `fixtures/containers.json` it prints exactly the 11 lines above and exits 2; `--format json` gives the same data with totals 4/15/8; a single object (not an array) works; `[]` → `doctor: 0 containers, 0 crit, 0 warn, 0 info`, exit 0; bad JSON, a number, a container without `State`, a missing file and no argument → `doctor: error: ...` on stderr, exit 3; `findings` never mutates its input.
- [ ] 2. `tests/test_doctor.py` has 12+ tests covering every group in the skeleton's list, all green. `.github/workflows/docker-pid1.yml`: push to `task/**` with a paths filter + `workflow_dispatch`, `permissions: contents: read`, concurrency per workflow + ref, every job on `ubuntu-24.04` with timeout ≤ 15, every `uses:` pinned to a full SHA with a version comment. Job `lint`: `sha256sum -c SHA256SUMS`, the 8 given tests, your tests, the fixture report printed with its exit code asserted exactly 2, `shellcheck scripts/*.sh` clean.

**C2, PID 1 and signals**
- [ ] 3. `Dockerfile`: `python:3.12.<patch>-slim` exact tag, `PYTHONDONTWRITEBYTECODE` + `PYTHONUNBUFFERED`, uid/gid 10001 user, `/data` owned by 10001, only `app/jobd.py` copied, `USER 10001:10001`, `EXPOSE 8080`, explicit `STOPSIGNAL SIGTERM`, exec-form `HEALTHCHECK` with python3 + urllib, exec-form `ENTRYPOINT` with no shell or wrapper, 3 OCI labels (revision + version from ARGs). `Dockerfile.dockerignore` is an allowlist. A pinned `hadolint` reports nothing in job `lint`.
- [ ] 4. `scripts/stop-drill.sh <container> <base-url> <job-seconds|0>` (100755, shellcheck clean): bad args or a container that isn't running → exit 2; no `-t` on `docker stop`; last line `stop-drill: <container> stopped in <s>s, exit <code>, job <finished|lost|none>`. Job `signals` (needs `lint`) builds both images and asserts every row of the first drill table (naive idle, naive 13 s, fixed idle, fixed 13 s + the `shutdown` line with `"finished": 1`, fixed 30 s + `"abandoned": 1`).
- [ ] 5. In CI: `/proc/1/cmdline` of the fixed image printed without and with `--init` (python3 vs `docker-init`); zombies `5` without `--init` and `0` with it (both asserted); `docker inspect` of the stopped naive container piped to `doctor.py -` prints `signal:SIGKILL` and `pid1-shell-form` for it (asserted).

**C3, limits**
- [ ] 6. `compose.yaml`: service `jobd` with build + `image: jobd:fixed`, `127.0.0.1:8080:8080` only, `init: true`, `GRACE_SECONDS=15`, `stop_grace_period: 20s`, `user: 10001:10001`, `read_only` + tmpfs `/tmp`, `cap_drop: [ALL]`, `no-new-privileges`, named volume `jobd-data:/data`, `mem_limit: 128m`, `memswap_limit: 128m`, `cpus: 0.5`, `pids_limit: 64`, `restart: on-failure:3`, healthcheck, json-file log rotation; `docker compose config -q` passes in CI. `scripts/cgroup-report.sh <container>` (100755, shellcheck clean): no arg → exit 2; the 9 key=value lines of the skeleton in order, last line `cgroup-report: <container> ok`. Job `limits` (needs `lint`): `compose up -d --wait`, then the 4 values of the limits table asserted.
- [ ] 7. Memory in CI: `/alloc?mb=50` → 200 with `held_mb` 50; a separate `docker run --memory 128m --memory-swap 128m` container with `/alloc?mb=200` ends `exited`, exit 137, `OOMKilled` true (asserted), and `doctor.py` on its `docker inspect` prints `oom-killed` and exits 2 (asserted); `/alloc?mb=200` on the compose service → `RestartCount` >= 1 and healthy again within 30 s (asserted, both counts printed).
- [ ] 8. CPU + pids in CI: `nr_throttled` before and after `/burn?seconds=3` printed, the delta asserted > 0, `wall_s` asserted >= 4.8; `/spawn?n=100&hold=5` → 503 with `failed after k`, k printed and asserted < 64, `/healthz` 200 again afterwards. `if: always()` diagnostics (compose ps, compose logs, `docker inspect -f '{{json .State}}'`) and `compose down -v` / `docker rm -f` of every drill container. Step summary table with every drill's measured vs expected value. Latest run: all 3 jobs green.
- [ ] 9. README has every skeleton section in your own words (badge, Mermaid sequence diagram, stop drill table with a run link, why the naive image ignores SIGTERM, zombies, exit codes cheat sheet, limits table with your CI numbers, doctor + the proxy/db question, how to run, 3 "what I learned"); `skeleton/` is gone; `sha256sum -c SHA256SUMS` passes; scripts are 100755; no `__pycache__`, `.pytest_cache`, `.env` or inspect dumps committed; 3+ commits of your own.

## Hints and unstick table

| Stuck on | Look at |
|---|---|
| Who is PID 1? | `docker exec <c> cat /proc/1/cmdline \| tr '\0' ' '`. Shell-form `CMD /start.sh` is stored as `["/bin/sh", "-c", "/start.sh"]` (check `docker inspect -f '{{json .Config.Cmd}}'`). |
| Why `SIGTERM` does nothing to the naive container | The kernel only delivers a signal to a namespace's PID 1 if PID 1 has a **handler** for it. `sh` has none for `SIGTERM`, and it doesn't forward it to `python3`. After the stop timeout Docker sends `SIGKILL` → 128 + 9 = 137. |
| "Just add `exec` to start.sh" | It would work for the naive case (that's why official entrypoint scripts end in `exec "$@"`), but you can't edit given files. Your image has no wrapper at all. |
| `docker stop` waits 20 s / 10 s | Without `-t`, `docker stop` uses the container's own stop timeout (`--stop-timeout`, Compose `stop_grace_period`, stored as `Config.StopTimeout`), else 10 s. That's why stop-drill.sh must not pass `-t`. |
| Zombies stay at 0 even without `--init` | Is jobd really PID 1? Check `/stats` `"pid": 1`. If something else (a shell, an init) is PID 1, it may reap them. |
| `docker run --init` vs `init: true` | Both inject Docker's bundled tini as `/sbin/docker-init`: it forwards signals to its child and reaps orphans. |
| Permission denied writing `/data/jobs.log` | The first time a **named** volume is mounted, Docker copies the image's `/data` (including owner) into it. Create `/data` owned by 10001 in the Dockerfile. A bind mount does not do this. |
| `docker cp` from a stopped container | It works: `docker cp <c>:/data/jobs.log - \| tar -xO`. (`-` gives a tar stream.) |
| Reading cgroup files | Ubuntu 24.04 runners use cgroup v2; inside the container `/sys/fs/cgroup/` is the container's own cgroup: `memory.max`, `memory.swap.max`, `memory.current`, `memory.events`, `cpu.max`, `cpu.stat`, `pids.max`, `pids.current`. |
| `/alloc?mb=200` returns an error instead of killing | The request never answers when the kernel kills the process: use `curl --max-time 20 ... \|\| true`, then `docker wait` / `docker inspect`. Without `--memory-swap` equal to `--memory`, the runner's swap absorbs the allocation. |
| `OOMKilled` is false on the compose service after it restarted | Its state belongs to the **new** run. That's why the OOM assertion uses a separate container with no restart policy, and the compose drill checks `RestartCount`. |
| No throttling | `cpus: 0.5` becomes `cpu.max` `50000 100000` (50 ms per 100 ms period). A busy loop for 3 s of CPU needs about 6 s of wall time; `nr_throttled` counts the periods where it hit the quota. |
| Spawn fails much earlier than 64 | `pids.max` counts **threads** too: jobd's HTTP server threads, the helpers and their grandchildren. |
| hadolint pin | Run the official `hadolint/hadolint:<version>` image with the Dockerfile on stdin, or the pinned binary from its releases page. Fix findings; ignore one only with a written reason. |
| Finding a SHA for an action | The action's Releases page → tag → full commit SHA; write `# vX.Y.Z` after it. |

The given app and its tests were run locally (Python 3.13), and the PID 1 behaviour was checked in a separate PID namespace (`unshare --pid`): `sh` as PID 1 ignored `SIGTERM`; `jobd` as PID 1 drained and exited 0, left 5 zombies after `/spawn?n=5`, and 0 under a reaping init. The doctor numbers were checked against a private reference implementation. The Docker, cgroup and Compose drills have **no reference run on a GitHub runner yet**; if a number differs there, paste the step log in Agent Hub, which counts.

## Stretch goals (not graded)

- `doctor.py --live`: call the Docker Engine API over `/var/run/docker.sock` with `http.client` (no SDK) instead of reading a file.
- Add a `docker events --filter event=oom` listener step that prints the OOM event with its timestamp.
- Repeat the CPU drill with `cpus: 1.5` and `--cpuset-cpus 0`: what changes, and why?
- Port the limits to a Kubernetes Deployment on Kind and compare `kubectl describe pod` (`OOMKilled`, `Last State`) with your doctor's output.

## Resources (official docs)

- `docker stop`, `docker run --init`, `--stop-timeout`, resource flags: https://docs.docker.com/reference/cli/docker/container/stop/, https://docs.docker.com/reference/cli/docker/container/run/
- Resource constraints (memory, swap, CPU, OOM): https://docs.docker.com/engine/containers/resource_constraints/
- Dockerfile reference (`ENTRYPOINT`/`CMD` shell vs exec form, `STOPSIGNAL`, `HEALTHCHECK`): https://docs.docker.com/reference/dockerfile/
- Compose services (`init`, `stop_grace_period`, `mem_limit`, `memswap_limit`, `cpus`, `pids_limit`, `restart`): https://docs.docker.com/reference/compose-file/services/
- `docker inspect`: https://docs.docker.com/reference/cli/docker/inspect/
- tini (what docker-init is): https://github.com/krallin/tini
- Linux: PID namespaces and signals to init (`pid_namespaces(7)`): https://man7.org/linux/man-pages/man7/pid_namespaces.7.html; zombies and `wait` (`wait(2)`): https://man7.org/linux/man-pages/man2/wait.2.html
- cgroup v2 interface files (`memory.max`, `memory.events`, `cpu.max`, `cpu.stat`, `pids.max`): https://docs.kernel.org/admin-guide/cgroup-v2.html
- Python `signal`, `json`, `argparse`, `unittest`: https://docs.python.org/3/library/signal.html, https://docs.python.org/3/library/json.html, https://docs.python.org/3/library/argparse.html, https://docs.python.org/3/library/unittest.html
- Kubernetes pod termination (same idea in k8s): https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/#pod-termination
- hadolint: https://github.com/hadolint/hadolint; ShellCheck: https://www.shellcheck.net/wiki/
- Workflow syntax, pinning actions, step summary: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax, https://docs.github.com/en/actions/reference/security/secure-use, https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands
