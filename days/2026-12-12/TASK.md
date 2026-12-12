# Incident troubleshooting level 2: an on-call toolkit for a Linux server (smoke, evidence, blind diagnosis, safe fixes)

- **Date:** 2026-12-12 (Saturday)
- **Track:** Skills track, day 20 (topic: **incident troubleshooting scenario**, level 2. Day 5 debugged Kubernetes manifests, day 10 a Docker Compose stack. Today it's a plain Linux VM with systemd, nginx, TLS, DNS and disks, and you build the tools instead of fixing one outage by hand)
- **Estimated time:** ~5 hours: first push 10 min, setup 20 min, C1 75 min, C2 100 min, C3 95 min
- **Branch:** `task/2026-12-12`
- **Work folder:** `skills/edge-incident/` (the workflow goes to `.github/workflows/edge-incident.yml`)

Same short format as the last days: 10 criteria. **If you only have 2 hours, do the first push and C1** (two Bash scripts and a workflow). That is a complete, reviewable result.

## Goal

Read `skills/edge-incident/TICKET.md` first. **edge-1** is one Linux server: nginx with TLS → the **inventory** API (systemd, SQLite on its own small data volume) → the **pricing** API. It has broken five different ways this month, and every page took 40–90 minutes. You become next week's on-call and build the toolkit the team asked for:

1. `smoke.sh`: does it work **for a user**? (TLS verified, read, write, price)
2. `collect.sh`: the first two minutes of evidence, automatic, kept as a CI artifact.
3. `diagnose.sh`: names the fault **blind**, from what the server shows.
4. `fix.sh`: restores service per fault, with no data loss and no rebuild.
5. `RUNBOOK.md` + one postmortem.

The GitHub Actions runner is the server. `server/provision.sh` (given) builds a healthy edge-1 on it, and `server/break.sh` (given) injects one fault. A 6-way matrix (5 faults + `none`) proves your toolkit in CI. No cloud account, card or token; the browser is enough.

## Why it matters for DevOps jobs

The AGCO posting lists **Linux/Windows servers** and **monitoring**. "A user says the app is broken. Walk me through it." is the most common practical interview question, and the strong answer is a method: check from the user's side first, collect evidence before changing anything, narrow it down cheaply, fix the smallest thing, verify, write it up. Today you practise the five classics every Linux on-call meets: **expired certificate, port already in use, name resolution, disk full, file permissions**. You also see why a green `/healthz` can lie, and why `chmod 777` and "just re-provision it" are not fixes.

No earlier day's code is needed.

## What you are given (don't edit; `server/SHA256SUMS` checks them)

```
skills/edge-incident/
  TICKET.md                      the handover: what healthy means, the 5 fault ids, the rules
  app/inventory.py, pricing.py   the two services (stdlib Python; read the inventory.py docstring: routes + log format)
  server/provision.sh            builds healthy edge-1 (read it: it's the "what good looks like" spec)
  server/break.sh                injects one fault. SPOILER: predict in NOTES.md before you open it
  server/systemd/*.service       the two units
  server/nginx/edge.conf         the TLS site on 127.0.0.1:8443
  server/SHA256SUMS              run from skills/edge-incident/: sha256sum -c server/SHA256SUMS
  skeleton/                      TODO-only files: scripts/{smoke,collect,diagnose,fix}.sh, edge-incident.yml,
                                 RUNBOOK.md, INCIDENT.md, README.md
```

SHA256SUMS itself has sha256 `432d7a44863a0c0139cd7e86fe455494d11e9f9d34ecab0bd0c9579d55c9777e`.

## The contracts (details are in the TODO comments of each skeleton file)

| Script | Arguments | Output | Exit |
|---|---|---|---|
| `smoke.sh` | `<base-url> <ca-file>` | 4 lines `PASS <check>` / `FAIL <check>: <reason>` (tls_healthz, list_items, create_item, price), then `smoke: n/4 passed` | 0 only at 4/4, 1 otherwise, 2 bad usage |
| `collect.sh` | `<out-dir>` (root) | 8+ evidence files, then `collect: <n> files in <out-dir>` | 0, 2 bad usage / not root |
| `diagnose.sh` | none (root) | 1+ `evidence: <what you saw>` lines for a fault, then `diagnosis: <id>` | 0 for none, 1 for a fault, 2 not root |
| `fix.sh` | `<id>` (root) | `fix: <id> done in <s>s` (or `fix: none nothing to do`) | 0, 2 bad usage / not root |

Fault ids: `none cert_expired port_conflict dns disk_full permissions`.

## First push (10 min, no code): criterion 0

On GitHub, switch to `task/2026-12-12`, open `days/2026-12-12/NOTES.md`, click the pencil, fill in the 3 top lines and commit to that branch. If something fails, paste the error in Agent Hub; that counts.

## Setup (20 min)

1. Read `TICKET.md`, the docstring of `app/inventory.py`, and `server/provision.sh` top to bottom. Draw the request path on paper.
2. Fill the **Predictions** table in NOTES.md *before* opening `break.sh`. Being wrong is fine; that's the point.
3. Move `skeleton/scripts/*` to `scripts/`, `skeleton/edge-incident.yml` to `.github/workflows/edge-incident.yml`, and `RUNBOOK.md`, `INCIDENT.md`, `README.md` to `skills/edge-incident/`. Delete `skeleton/`. Keep the scripts executable (`git update-index --chmod=+x` if you moved them in the browser). Add `.gitignore` with `evidence-*/`.

A Codespace has no systemd, so `provision.sh` won't run there: the runner is your server. Iterate by pushing and reading the Actions log (or use `workflow_dispatch`).

## Plan

### C1, pass line (75 min): see it like a user, keep the evidence
1. (25 min) `smoke.sh`. Run it locally against `python3 app/inventory.py` + `python3 app/pricing.py` with plain http first if you like, then in CI against nginx.
2. (20 min) Workflow: `lint` + `healthy` (provision → smoke 4/4). Push until green.
3. (30 min) `collect.sh` + the `drill` matrix up to the evidence artifact. Download 2 artifacts and compare them with your predictions.

### C2 (100 min): diagnose blind
4. (60 min) `diagnose.sh`. Read the 6 evidence artifacts side by side: for each fault, which file shows it, and what is the cheapest check that proves it? Then add the blind assertion to the matrix.
5. (40 min) `RUNBOOK.md`. Now you may open `break.sh` and check your predictions.

### C3 (95 min): fix safely, prove it, write it up
6. (50 min) `fix.sh`, one fault at a time, plus the item-count and idempotency assertions.
7. (15 min) Step summary.
8. (30 min) `INCIDENT.md` for one drill run, `README.md`.

## Acceptance criteria (graded by the evening review)

Paths are relative to `skills/edge-incident/`. "In CI" means the latest run of `edge-incident.yml` on `task/2026-12-12`.

**First push**
- [ ] 0. `days/2026-12-12/NOTES.md` has the 3 top lines filled in (or an error pasted in Agent Hub), committed by you and pushed.

**C1, pass line**
- [ ] 1. `.github/workflows/edge-incident.yml`: push to `task/**` with a paths filter + `workflow_dispatch`, `permissions: contents: read`, concurrency per ref, every job on `ubuntu-24.04` with `timeout-minutes` ≤ 10, every `uses:` pinned to a full SHA with a version comment. Job `lint`: shellcheck clean on `scripts/*.sh`, and `sha256sum -c server/SHA256SUMS` passes. Job `healthy`: `provision.sh` prints `provision: ok`, then smoke prints `smoke: 4/4 passed`.
- [ ] 2. `scripts/smoke.sh` (100755) follows the contract: exit 2 with fewer than 2 arguments; the 4 checks in order, all always run, one PASS/FAIL line each; TLS verified with the CA file (no `-k` / `--insecure` anywhere in the repo); `create_item` uses a new SKU each run and checks the count went up by exactly 1; every curl has a `--max-time`; last line `smoke: n/4 passed`.
- [ ] 3. Job `drill`: matrix over the 6 ids, `fail-fast: false`. Per scenario: provision → smoke 4/4 → `break.sh <id>` → smoke with its exit code **asserted** (exactly 0 for `none`, exactly 1 for each fault) → `collect.sh` → artifact `evidence-<id>` uploaded with `if: always()`. `collect.sh` (100755) writes 8+ files, never stops on a failing command, changes nothing on the server, ends with `collect: <n> files in <dir>`, exits 2 when not root or without an argument.

**C2, blind diagnosis**
- [ ] 4. `scripts/diagnose.sh` (100755) follows the contract: exit 2 when not root; for a fault at least one `evidence:` line with a real value from the server (a date, a port owner, a percentage, an owner:group, an address); last line `diagnosis: <id>`; exit 0 for `none` and 1 for a fault; finishes in under 30 s (time printed in CI).
- [ ] 5. Blind in CI: the diagnose step has no scenario in its environment, `diagnose.sh` doesn't read `break.sh` or its output and contains none of the names only `break.sh` knows (its unit name, file names, IP address, certificate serial); the step **asserts** the last line equals `diagnosis: <matrix id>`, and all 6 matrix jobs pass that assertion.
- [ ] 6. `RUNBOOK.md` has every skeleton section, in your own words: the first-5-minutes commands, the check order with a reason, and for each of the 5 faults what users see (which smoke checks fail, from your CI run), the evidence command and the line that proves it, the fix, and one concrete prevention (an alert with a threshold, a config change or a process).

**C3, fix, prove, write up**
- [ ] 7. `scripts/fix.sh` (100755) follows the contract and the TICKET rules (no `provision.sh`, `break.sh`, `mkfs`, reboot, `chmod 777`, nothing deleted under `/var/lib/inventory/db`). `cert_expired` issues a new cert from the drill CA with the same SANs, valid ≥ 30 days, and **reloads** nginx; `permissions` restores the owner and modes `provision.sh` uses; `port_conflict` and `disk_full` find the culprit from the system, not from a hard-coded name. In CI for all 5 faults: after `fix.sh`, smoke `4/4`, the item count is ≥ the count recorded before the break (asserted), and a second `fix.sh <id>` exits 0.
- [ ] 8. Each drill job writes one step-summary row: scenario, smoke during the fault (n/4), diagnosis, correct yes/no, diagnose seconds, fix seconds, smoke after. An `if: always()` diagnostics step prints `systemctl status` of the 3 units, the last 50 journal lines, `df -h` and `ss -ltnp`. The latest run has every job green (1 lint + 1 healthy + 6 drill).
- [ ] 9. `INCIDENT.md`: a blameless postmortem of one drill run (linked), with impact (which endpoints failed and which kept working), a UTC timeline from the CI timestamps, 5 whys, and 3+ action items typed detect / mitigate / prevent, at least one an alert with a threshold. `README.md` has every skeleton section in your own words (badge, Mermaid, drill table from the latest run, predictions vs reality, why `/healthz` lied, 3 "what I learned"). `skeleton/` is gone, `sha256sum -c server/SHA256SUMS` passes, the scripts are 100755, no `evidence-*` folders or keys committed, and the branch has 3 or more commits of your own.

## Hints (no solutions)

| Problem | Where to look |
|---|---|
| Your smoke test stops after the first FAIL | `set -e` + a failing `curl`. Run each check in a function and capture its status (`if check_x; then ...`). |
| `curl` says the certificate is fine for `localhost` but not for the IP | The cert is for `edge.local` and `127.0.0.1`. Use the name from the ticket; provision put it in `/etc/hosts`. |
| Reading a JSON field in Bash | `jq -r .count`. jq is on the runner. |
| A check hangs for minutes | `--max-time`, and think about which fault makes a request *slow* instead of *failing*. |
| Which process holds a port? | `ss -ltnp` (needs root for the process column). Then `systemctl status <pid>` tells you which unit started it. |
| Is a unit just slow or given up? | `systemctl show -p ActiveState,SubState,NRestarts,Result inventory`. Look up `StartLimitBurst` and `reset-failed`. |
| The cert nginx *serves* vs the cert on disk | `openssl s_client -connect 127.0.0.1:8443 -servername edge.local </dev/null` piped into `openssl x509 -noout -dates -subject -ext subjectAltName`; `-checkend 0` gives you an exit code. |
| Disk full, but `du` doesn't find the big file | `du -a` includes dot-files; `-x` stays on one filesystem. Check `df -i` too: inodes run out as well. |
| Write fails but read works | Compare `df` with `namei -l /var/lib/inventory/db/inventory.db` and `sudo -u inventory test -w <dir>`. SQLite needs to write in the **directory**, not only the file. The journal's `error` field says which one it is. |
| How does the app resolve `pricing.internal`? | `getent hosts pricing.internal` uses the same resolver path as the app (`/etc/nsswitch.conf`). `dig` would skip `/etc/hosts`. |
| Issuing a cert from a CA with the openssl CLI | Read `provision.sh` step 5; the openssl `x509 -req` docs cover `-CA`, `-CAkey`, `-days`, `-extfile`. |
| Reload vs restart nginx | `nginx -t` first, then `systemctl reload nginx`. Explain the difference in the RUNBOOK. |
| Assertion on an expected failure in Actions | Steps run with `bash -e`. Capture with `set +e; ./smoke.sh ...; rc=$?; set -e` and compare. |
| A matrix job needs the result of a previous step | `echo "name=value" >> "$GITHUB_OUTPUT"` with a step `id`, or `$GITHUB_ENV`. |

`app/` was run and checked locally (routes, the read-only and disk-full SQLite errors, the port-in-use exit), and so were the openssl commands that issue the expired certificate. `provision.sh` and `break.sh` have **no reference run on a GitHub runner**. If one of them fails there, paste the step log in Agent Hub: that counts as a finding, and the reviewer grades around it.

## Stretch goals (not graded)

- A 7th matrix job runs `break.sh --random`; your diagnose must still be right (the step summary shows the answer only after the assertion).
- Two faults at once (e.g. `dns` + `permissions`): make diagnose report both.
- A `readyz` design in the README: what a deep readiness check for inventory should test, and how to keep it from taking nginx down with it.
- Prometheus-style alert rules (as YAML, not deployed) for cert expiry < 14 days, data volume > 85 %, and unit restarts.

## Resources (official docs)

- systemctl: https://www.freedesktop.org/software/systemd/man/latest/systemctl.html
- systemd.unit (`StartLimitIntervalSec`, `StartLimitBurst`): https://www.freedesktop.org/software/systemd/man/latest/systemd.unit.html
- systemd.service (`Restart=`, `RestartSec=`): https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html
- journalctl: https://www.freedesktop.org/software/systemd/man/latest/journalctl.html
- systemd-run: https://www.freedesktop.org/software/systemd/man/latest/systemd-run.html
- ss: https://man7.org/linux/man-pages/man8/ss.8.html
- df / du: https://www.gnu.org/software/coreutils/manual/html_node/Disk-usage.html
- namei: https://man7.org/linux/man-pages/man1/namei.1.html
- getent and nsswitch: https://man7.org/linux/man-pages/man1/getent.1.html, https://man7.org/linux/man-pages/man5/nsswitch.conf.5.html
- openssl x509: https://docs.openssl.org/3.0/man1/openssl-x509/
- openssl s_client: https://docs.openssl.org/3.0/man1/openssl-s_client/
- nginx SSL module and control signals: https://nginx.org/en/docs/http/ngx_http_ssl_module.html, https://nginx.org/en/docs/control.html
- SQLite "attempt to write a readonly database" and temp files: https://www.sqlite.org/tempfiles.html
- curl man page (`--cacert`, `--max-time`, `--write-out`): https://curl.se/docs/manpage.html
- GitHub Actions matrix: https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/run-job-variations
- Workflow syntax, step outputs and job summaries: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax, https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands
- actions/upload-artifact: https://github.com/actions/upload-artifact
- ShellCheck: https://www.shellcheck.net/wiki/
- Google SRE book, postmortem culture: https://sre.google/sre-book/postmortem-culture/
