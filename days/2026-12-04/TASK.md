# Linux server admin, level 2: provision a server, deploy with a health gate, roll back automatically

- **Date:** 2026-12-04 (Friday)
- **Track:** Skills track, day 12 (topic: **Linux server admin**, level 2: day 3 on 19 Nov was a read-only audit script + a oneshot timer; today you run a long-lived service and change it safely)
- **Estimated time:** ~5 hours: **10 min first push**, **20 min setup/reading**, **C1 (70 min)**, **C2 (110 min)**, **C3 (~90 min)**
- **Branch:** `task/2026-12-04`
- **Work folder:** `skills/linux-deploy/` (the workflow goes to `.github/workflows/` at the repo root)

> **Given, don't edit** (criterion 14 checks the sha256): `skills/linux-deploy/app/app.py` (statusd, the service you deploy), `app/test_app.py` (its 6 unit tests), and the two bad releases for the drills: `drills/crash/app.py` and `drills/unhealthy/app.py`. Read the docstring at the top of `app.py`: it lists the env vars and routes.
>
> Skeleton files in `skills/linux-deploy/skeleton/` contain only TODO comments describing *what* each file must do. You write every line of Bash, unit file, nginx config, YAML and Markdown yourself.

## What's new

- **The GitHub runner is your server.** A GitHub-hosted `ubuntu-24.04` runner is a full Ubuntu VM that boots with systemd, gives you passwordless `sudo`, and has nginx available. So you provision it, install a systemd service and an nginx reverse proxy, and deploy to it, exactly like a VM at work, and the browser is enough. (A Codespace is handy for editing and shellcheck, but it does **not** run systemd: verify units in CI.)
- **No containers today, on purpose.** Days 10–11 were Docker. Plenty of AGCO-style IT shops still run services directly on Linux (and Windows) servers; "how do you deploy and roll back on a plain VM?" is a classic interview question, and the answer you build today (versioned release dirs + atomic `current` symlink + health gate + automatic rollback) is how Capistrano, Ansible roles and many in-house scripts do it.
- **Interview topics covered:** system users and least privilege, file ownership/modes, idempotent provisioning, systemd units (restart policy, start limits, sandboxing, `systemd-analyze security`), journald, nginx as a reverse proxy, atomic symlink switch, "running ≠ healthy", rollback, measuring downtime.
- **Independent of every earlier task.** Branches `task/2026-11-16` to `task/2026-12-03` stay parked: push any time and say `review now task/<date>` in Agent Hub.

## Goal

```
client ──► nginx :8080 ──► statusd 127.0.0.1:8081 (User=statusd, sandboxed) ──► /opt/statusd/shared (hits.txt, deploy.log)
                               ▲
              /opt/statusd/current ──► releases/1.1.0-20261204T101500Z/{app.py,VERSION}
                               ▲
          deploy.sh <version> <src-dir>: copy → switch current atomically → restart → health gate → OK, or roll back
```

Target layout on the server (criterion 2 checks owners and modes):

```text
/opt/statusd/                    root:root        0755
├── current -> releases/1.1.0-20261204T101500Z   (symlink)
├── releases/                    root:root        0755   code: the service can read, never write
│   ├── 1.0.0-20261204T101200Z/  root:root        0755   app.py + VERSION, 0644
│   └── 1.1.0-20261204T101500Z/
└── shared/                      statusd:statusd  0750   the ONLY writable place: hits.txt, deploy.log
/etc/statusd/statusd.env         root:statusd     0640
/etc/systemd/system/statusd.service               0644
/etc/nginx/sites-available/statusd.conf  (+ symlink in sites-enabled, default site removed)
```

## Why it matters for DevOps jobs

The AGCO IT DevOps intern posting lists "Linux/Windows servers" and monitoring next to CI/CD. On a real team you will be asked to ship a change to a server without breaking it, and to undo it fast when it breaks anyway. Today's drills are the two ways deploys really fail: the new build **crashes at startup**, or it **starts but doesn't work** (systemd says *active (running)*, users get 503s). A deploy script that only checks "the process is up" ships the second one to production. You'll also leave with a number for how hardened your service is (`systemd-analyze security`) and a measured downtime figure, both great interview material.

## First push (10 min, no code) → criterion 0

Browser route: on https://github.com/huncho-lab/devops-daily switch to `task/2026-12-04`, open `days/2026-12-04/NOTES.md`, click the pencil, fill the 3 top lines, **Commit changes** to `task/2026-12-04`.

Terminal route:

```bash
git fetch origin && git switch task/2026-12-04
# edit days/2026-12-04/NOTES.md (3 lines at the top)
git add days/2026-12-04/NOTES.md && git commit -m "notes: start 2026-12-04" && git push
```

If anything fails, paste the exact error into Agent Hub (thread *tasks* or *review*). That counts as today's result.

## Setup (20 min)

1. Read `app/app.py`'s docstring. If you have a terminal: `cd skills/linux-deploy/app && python3 -m unittest -v test_app.py` (6 tests pass), then run it once: `STATUSD_DATA_DIR=/tmp/sd STATUSD_PORT=18081 python3 app.py` after `mkdir /tmp/sd`, and `curl -s localhost:18081/version` in another tab.
2. Fill the "predictions" block in NOTES.md. Guessing is the point.
3. Move the skeleton files into place (relative to `skills/linux-deploy/` unless noted):
   - `skeleton/scripts/*.sh` → `scripts/` (keep them executable: `git update-index --chmod=+x scripts/*.sh` if you moved them in the browser)
   - `skeleton/systemd/statusd.service` → `systemd/`; `skeleton/nginx/statusd.conf` → `nginx/`; `skeleton/config/statusd.env.example` → `config/`
   - `skeleton/README.md` → `README.md`; `skeleton/RUNBOOK.md` → `RUNBOOK.md`
   - `skeleton/linux-deploy.yml` → `.github/workflows/linux-deploy.yml` (repo root)
   - Delete `skeleton/` once everything is moved (criterion 14).

### Unstick table

| Symptom | Official fix |
|---|---|
| `refusing to allow ... to create or update workflow` on `git push` | Your token lacks the `workflow` scope. Use the web editor or a Codespace, or a fine-grained PAT with *Workflows: write* |
| `System has not been booted with systemd as init system` | You're in a Codespace/container. Verify units in the Actions job instead |
| `statusd.service: Failed to determine user credentials: No such process` / `status=217/USER` | The `statusd` user doesn't exist yet: install.sh must create it before the first start |
| `status=200/CHDIR` | `WorkingDirectory=` doesn't exist: no release deployed yet, or `current` points at a deleted dir |
| `status=203/EXEC` | `ExecStart=` path wrong or not absolute (`/usr/bin/python3 /opt/statusd/current/app.py`) |
| healthz 503 `data dir ... is not writable` | Owner/mode of `/opt/statusd/shared`, or `ProtectSystem=strict` without `ReadWritePaths=/opt/statusd/shared` |
| `Start request repeated too quickly` | StartLimitBurst hit after crash loops: `systemctl reset-failed statusd` (and put it in your RUNBOOK) |
| nginx `502 Bad Gateway` | Upstream down or wrong port. `$upstream_status` in your log format tells you; check `ss -ltnp` |
| `nginx: [emerg] ... duplicate default server` / port 80 already used | Remove `/etc/nginx/sites-enabled/default`; you listen on 8080 anyway |
| `nginx: command not found` | `sudo apt-get update && sudo apt-get install -y nginx` (in install.sh, only when missing) |
| the job goes red on an expected failure | `set +e` around it or `if sudo scripts/deploy.sh 1.2.0 drills/crash; then …; else rc=$?; fi`, then assert `rc == 1` |

## Plan (timed)

| Time | Block | What you do | Criteria | Push? |
|---|---|---|---|---|
| 0:00–0:10 | First push | NOTES.md, 3 lines | 0 | yes |
| 0:10–0:30 | Setup | Read, predict, move skeleton files | – | yes |
| 0:30–1:10 | C1a | `statusd.env.example`, `statusd.service` (no hardening yet), `statusd.conf`, `install.sh` | 2, 3, 4 | yes |
| 1:10–1:40 | C1b | Workflow: tests, shellcheck, install ×2, verify, a first manual deploy of 1.0.0, `ss` check → green | 1, 4 | **yes: pass line** |
| 1:40–2:40 | C2a | `deploy.sh`: validate, release dir, atomic switch, restart, health gate, log line, auto rollback, prune | 5, 6 | yes |
| 2:40–3:30 | C2b | `smoke.sh`, `rollback.sh`, the full drill sequence in CI with exact exit codes | 7, 8, 9 | yes (≥ 2 runs) |
| 3:30–4:10 | C3a | Hardening: record exposure **before**, add directives one group at a time, re-run until ≤ 3.0 and still green | 10 | yes |
| 4:10–4:35 | C3b | kill -9 drill, downtime probe, `if: always()` diagnostics, summary table | 11, 12, 13 | yes |
| 4:35–5:00 | C3c | RUNBOOK.md, README every section (3 runs in the results table), clean-up | 14 | yes |

**Stop rule:** at 20:45, commit and push whatever you have. The review at 21:12 grades what is on the branch and its Actions runs.

## Acceptance criteria (the evening review grades exactly these)

Paths are relative to `skills/linux-deploy/` unless they start with `.github/` or `days/`. "In CI" = the latest run of `.github/workflows/linux-deploy.yml` on `task/2026-12-04` (its log and summary are the evidence). "Via nginx" = `http://127.0.0.1:8080`.

**First push**
- [ ] **0.** `days/2026-12-04/NOTES.md` has the 3 top lines filled in (or an error pasted in Agent Hub), committed by you and pushed.

**C1, pass line (a provisioned server serving 1.0.0 through nginx)**
- [ ] **1.** `.github/workflows/linux-deploy.yml` triggers on `push` to `task/**` with a `paths` filter (`skills/linux-deploy/**` + the workflow file) and on `workflow_dispatch`; top-level `permissions: contents: read`; `concurrency` per ref; one job on an exact runner label (e.g. `ubuntu-24.04`, never `-latest`) with `timeout-minutes` ≤ 15; every `uses:` pinned to a 40-char SHA with a `# vX.Y.Z` comment; it runs the 6 given unit tests and `shellcheck scripts/*.sh` (clean).
- [ ] **2.** `scripts/install.sh` (mode 100755, `set -euo pipefail`): not root → message on stderr, exit 2. Creates system user `statusd` with shell `/usr/sbin/nologin`; directories, owners and modes exactly as in the layout tree above; `/etc/statusd/statusd.env` (0640 root:statusd) copied from `config/statusd.env.example` **only if missing**; installs the unit and the nginx site (default site removed), runs `nginx -t`, `daemon-reload` when the unit changed, enables (doesn't start) statusd. Idempotent: in CI the first run prints `install: <n> changes` with n > 0 and the second run prints exactly `install: 0 changes`, both exit 0. CI prints `stat -c '%U:%G %a %n'` for the 4 directories and the env file.
- [ ] **3.** `systemd/statusd.service`: `User=`/`Group=statusd`, `WorkingDirectory=/opt/statusd/current`, `EnvironmentFile=/etc/statusd/statusd.env`, `ExecStart=/usr/bin/python3 /opt/statusd/current/app.py`, `Restart=on-failure`, `RestartSec=2`, `StartLimitIntervalSec=` + `StartLimitBurst=` in `[Unit]`, `TimeoutStopSec=`, `WantedBy=multi-user.target`. `systemd-analyze verify` on the installed unit prints no warnings in CI. `config/statusd.env.example` sets `STATUSD_BIND=127.0.0.1`, `STATUSD_PORT=8081`, `STATUSD_DATA_DIR=/opt/statusd/shared` and nothing secret.
- [ ] **4.** `nginx/statusd.conf`: `listen 8080`, `server_tokens off`, upstream/`proxy_pass` to `127.0.0.1:8081`, `Host`/`X-Real-IP`/`X-Forwarded-For`/`X-Forwarded-Proto` headers, `proxy_connect_timeout 2s`, `proxy_read_timeout 5s`, a custom `log_format` with `$request_time`, `$upstream_status` and `$upstream_response_time` used by `access_log`; `nginx -t` passes in CI. In CI, after deploying 1.0.0: `/version` via nginx reports `"version": "1.0.0"` and the `uid` of `statusd` (`id -u statusd`, not 0), and `sudo ss -ltnp` shows statusd on `127.0.0.1:8081` only (no `0.0.0.0:8081` / `*:8081`).

**C2, deploy with a health gate, roll back automatically**
- [ ] **5.** `scripts/deploy.sh <version> <src-dir>` (100755, shellcheck clean): root only; wrong argument count, a version not matching `^[0-9]+\.[0-9]+\.[0-9]+$`, or a `<src-dir>` without `app.py` → reason on stderr, exit 2, nothing changed. Creates `/opt/statusd/releases/<version>-<YYYYmmddTHHMMSSZ>/` (root-owned, dirs 0755, files 0644) with `app.py` + `VERSION`; switches `current` **atomically** (temp symlink + `mv -T`, not `ln -sfn` on the live link); restarts; health gate via nginx for at most ~20 s: `/healthz` 200 **and** `/version` == `<version>`; success prints `deploy: <version> OK in <s>s`, exit 0. Every attempt appends one line `<ISO-8601 UTC> <version> <OK|FAILED> previous=<version|none>` to `/opt/statusd/shared/deploy.log`.
- [ ] **6.** Gate failure → `current` switched back to the previous release (atomically), restarted and checked healthy; prints `deploy: <version> FAILED, rolled back to <previous>` and the last 30 lines of `journalctl -u statusd` on stderr; exit **1**. No previous release → `deploy: <version> FAILED, no previous release`, exit 1. Prune keeps the 5 newest release dirs and never removes the current or previous one.
- [ ] **7.** In CI, this exact sequence with every exit code asserted (expected failures must not fail the job): deploy `1.0.0` from `app/` → 0 · deploy `1.1.0` from `app/` → 0 · deploy `1.2.0` from `drills/crash` → **1** and `/version` still `1.1.0` · deploy `1.3.0` from `drills/unhealthy` → **1** and still `1.1.0` · `deploy.sh 1.4` and `deploy.sh 1.4.0 /tmp` → **2**. `deploy.log` is printed and has one line per real attempt (4 lines from these deploys, `FAILED` for 1.2.0 and 1.3.0; the exit-2 calls write nothing).
- [ ] **8.** `scripts/smoke.sh <base-url> <expected-version>` (100755, shellcheck clean, no root needed): fewer than 2 args → usage on stderr, exit 2; exactly 5 checks `healthz`, `version`, `non_root`, `hit` (POST /hit raises /hits by exactly 1), `server_hdr` (`Server` header is exactly `nginx`), one `PASS <name>` / `FAIL <name>: <why>` line each, **all 5 always run**; last line `smoke: <n>/5 passed`; exit 0 only at 5/5. In CI it prints `smoke: 5/5 passed` after every successful deploy and rollback, and exits **1** against the 1.1.0 server when asked for version `9.9.9`.
- [ ] **9.** State survives deploys: CI prints `/hits` before and after the 1.0.0 → 1.1.0 deploy and they are equal (then +1 after a smoke). `scripts/rollback.sh` (100755, shellcheck clean): switches to the previous good release with the same atomic switch + health gate, prints `rollback: <from> -> <to>`, logs a `ROLLBACK` line, exit 0; in CI `1.1.0 -> 1.0.0` and smoke 5/5 on 1.0.0, then a fresh deploy of 1.1.0 → 0. After all deploys, `/opt/statusd/releases` has ≤ 5 dirs and `current` resolves to an existing one.

**C3, harden, break it on purpose, measure**
- [ ] **10.** The unit adds `NoNewPrivileges=yes`, `ProtectSystem=strict` + `ReadWritePaths=/opt/statusd/shared`, `ProtectHome=yes`, `PrivateTmp=yes`, `PrivateDevices=yes`, `ProtectKernelTunables=yes`, `ProtectKernelModules=yes`, `ProtectKernelLogs=yes`, `ProtectControlGroups=yes`, `RestrictAddressFamilies=AF_INET AF_INET6 AF_UNIX`, an empty `CapabilityBoundingSet=`, a `SystemCallFilter=` (e.g. `@system-service`), `MemoryMax=` and `TasksMax=`. In CI `systemd-analyze security statusd.service` prints an overall exposure **≤ 3.0**, and the whole drill sequence (7–9) is still green with it. README states the exposure before hardening (from an earlier run) and after.
- [ ] **11.** kill -9 drill in CI: `systemctl show -p MainPID` → `sudo kill -9 <pid>` → statusd is `active` again with a **different** MainPID within 10 s (print the seconds), `systemctl show -p NRestarts` ≥ 1, smoke 5/5, and `/hits` did not go back.
- [ ] **12.** Downtime probe in CI: while deploying 1.0.0 → 1.1.0 (use rollback/deploy to get there), a background loop requests `/healthz` via nginx every ~0.1 s; CI prints `probe: <failed>/<total> non-200 during deploy` (total ≥ 20). Not graded on reaching 0; graded on being measured and explained in the README.
- [ ] **13.** `if: always()` diagnostics step prints `systemctl status statusd --no-pager`, `journalctl -u statusd -n 50 --no-pager`, `deploy.log` and the last 20 nginx access-log lines (in your format). `$GITHUB_STEP_SUMMARY` has a table: install changes (run 1 / run 2), each deploy (version, exit code, seconds), rollback result, smoke results, exposure score, restart seconds after kill -9, probe failed/total, release dir count. The latest run is green.

**Docs and hygiene**
- [ ] **14.** `RUNBOOK.md` has every section from its skeleton, including the 5-command "won't start" triage and `systemctl reset-failed`. `README.md` has every section: badge, Mermaid diagram, real `/opt/statusd` layout from CI, how to run, hardening table (one row per directive with what it blocks), nginx choices, drill results from 3 runs with links, downtime explanation, 3 "what I learned" bullets in your own words. `skeleton/` removed; no TODO-only files left; `app/` and `drills/` unchanged (sha256 below); scripts committed as 100755 (`git ls-files -s`); no `__pycache__/` committed; at least 3 commits of your own; no secrets.

```text
79ac758a939e86355b380eb6b52430bc597261caafdcd276779c353e712fac38  skills/linux-deploy/app/app.py
c3ce2489a64123349661f02b78bcd6ca59f5061f248cbf9837b2b0b29172f7af  skills/linux-deploy/app/test_app.py
a43abbbddb7c08aafc39becd28528cbc5ed0abe24a397efcd00dc9ac8cb61f30  skills/linux-deploy/drills/crash/app.py
bb0e4a62bbf7c651d307824f6a08d4334c53f1bf18deb272ada83c7096c4219d  skills/linux-deploy/drills/unhealthy/app.py
```

## Hints (no solutions)

- **Idempotency pattern:** every step is "check → act only if different → count". `getent passwd statusd`, `[ -d … ]`, `stat -c '%U:%G %a'`, `cmp -s new old`, `[ -L link ]`. A second run that changes nothing is the proof.
- `install -o <user> -g <group> -m <mode> -d <dir>` creates a directory with owner and mode in one go; `install -m 0644 src dst` does the same for files.
- `useradd --system` with `--shell /usr/sbin/nologin` and `--no-create-home` (read `useradd(8)` for the home-dir options).
- **Atomic switch:** `rename(2)` of one name over another is atomic on the same filesystem. `ln -s target tmp-link` then `mv -T tmp-link current`. Read why `-T` matters when `current` is a symlink to a directory.
- Comparing `readlink -f /opt/statusd/current` with the release dir you just made tells you which release is live; `basename` gives you `<version>-<timestamp>`, and the `VERSION` file inside gives you the version.
- `date -u +%Y%m%dT%H%M%SZ` for dir names; `date -u +%Y-%m-%dT%H:%M:%SZ` for log lines; `SECONDS` (a Bash variable) is an easy stopwatch.
- `curl -s -o /dev/null -w '%{http_code}'` gives the status; `curl -sI` shows headers; `curl -s … | python3 -c 'import json,sys; print(json.load(sys.stdin)["version"])'` reads JSON without jq.
- Health gate loop: `for i in $(seq 1 40); do …; sleep 0.5; done`. Don't `exit` inside the loop before writing the deploy.log line.
- `systemd-analyze security` without hardening is around 9 ("UNSAFE"). Add directives a few at a time, `daemon-reload`, restart, run the drills: if healthz turns 503, `ReadWritePaths=` is missing; if the app dies with `status=31/SYS`, your `SystemCallFilter=` is too strict.
- `systemctl show -p MainPID --value statusd` and `-p NRestarts --value` give bare values.
- Downtime probe: start a `while` loop in the background (`&`, remember `$!`), deploy, `kill` the loop, then count. Write each status code to a file, one per line.
- The crash drill makes systemd restart a dying process over and over. If that hits your `StartLimitBurst=`, the unit is marked failed and even the rollback's restart is refused. Think about where `systemctl reset-failed statusd` belongs in deploy.sh.
- A step that needs a non-zero exit: `rc=0; sudo scripts/deploy.sh 1.2.0 drills/crash || rc=$?; test "$rc" -eq 1`.

## Stretch goals (not graded, but noted in the review)

- **Zero downtime:** two instances (a template unit `statusd@.service` on 8081/8082) behind one nginx upstream with `proxy_next_upstream`, restarted one at a time; show `probe: 0/N`.
- `logrotate` config for `/opt/statusd/shared/deploy.log` (weekly, keep 8, compress) checked with `logrotate -d`.
- `ufw` rules: allow 22 and 8080, deny the rest; prove 8081 is unreachable from a non-loopback address.
- Run the same scripts on a real VM (any free-tier cloud instance or a local Multipass/VirtualBox Ubuntu) and paste `systemctl status` + a deploy in the README.
- A bats test file for deploy.sh's argument validation (exit 2 cases) that runs without root.

## Resources (official docs only)

- systemd.service (Restart=, RestartSec=, Type=): https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html
- systemd.unit (StartLimitIntervalSec=, StartLimitBurst=): https://www.freedesktop.org/software/systemd/man/latest/systemd.unit.html
- systemd.exec (User=, EnvironmentFile=, sandboxing): https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html
- systemd.resource-control (MemoryMax=, TasksMax=): https://www.freedesktop.org/software/systemd/man/latest/systemd.resource-control.html
- systemd-analyze (`verify`, `security`): https://www.freedesktop.org/software/systemd/man/latest/systemd-analyze.html
- systemctl and journalctl: https://www.freedesktop.org/software/systemd/man/latest/systemctl.html · https://www.freedesktop.org/software/systemd/man/latest/journalctl.html
- useradd, install, ln, mv, stat, ss (Ubuntu manpages): https://manpages.ubuntu.com/manpages/noble/man8/useradd.8.html · https://manpages.ubuntu.com/manpages/noble/man1/install.1.html · https://manpages.ubuntu.com/manpages/noble/man1/ln.1.html · https://manpages.ubuntu.com/manpages/noble/man1/mv.1.html · https://manpages.ubuntu.com/manpages/noble/man1/stat.1.html · https://manpages.ubuntu.com/manpages/noble/man8/ss.8.html
- nginx: beginner's guide https://nginx.org/en/docs/beginners_guide.html · proxy module https://nginx.org/en/docs/http/ngx_http_proxy_module.html · upstream https://nginx.org/en/docs/http/ngx_http_upstream_module.html · log module https://nginx.org/en/docs/http/ngx_http_log_module.html · `server_tokens` https://nginx.org/en/docs/http/ngx_http_core_module.html#server_tokens
- GitHub-hosted runners (what's on ubuntu-24.04, sudo): https://docs.github.com/en/actions/using-github-hosted-runners/using-github-hosted-runners/about-github-hosted-runners · image contents: https://github.com/actions/runner-images/blob/main/images/ubuntu/Ubuntu2404-Readme.md
- Workflow syntax (paths, concurrency, permissions, `if: always()`): https://docs.github.com/en/actions/writing-workflows/workflow-syntax-for-github-actions
- Job summaries: https://docs.github.com/en/actions/writing-workflows/choosing-what-your-workflow-does/workflow-commands-for-github-actions#adding-a-job-summary
- Pinning actions to a SHA: https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions#using-third-party-actions
- ShellCheck: https://github.com/koalaman/shellcheck · Bash manual (`set`, `trap`, `SECONDS`): https://www.gnu.org/software/bash/manual/bash.html
