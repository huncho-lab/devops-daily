# Linux admin level 3: backups you can restore (consistent SQLite snapshot, GFS retention, systemd timer + failure alert, logrotate, disaster drill with measured RPO/RTO)

- **Date:** 2026-12-14 (Monday)
- **Track:** Skills track, day 22 (topic: **Linux server admin**, level 3. Day 3 on 19 Nov was a read-only audit script, day 12 on 4 Dec a hardened systemd service with deploy + rollback. Today: the job every admin is judged on when something goes wrong, which is getting the data back)
- **Estimated time:** ~5 hours: first push 10 min, setup 20 min, C1 70 min, C2 110 min, C3 90 min
- **Branch:** `task/2026-12-14`
- **Work folder:** `skills/linux-backup/` (plus `.github/workflows/linux-backup.yml` at the repo root)

Same short format as the last days: 10 criteria. **If you only have 2 hours, do the first push and C1** (one stdlib Python script, its tests and a lint job). That is a complete, reviewable result. No account, card or token: the browser is enough. The GitHub runner is the server (systemd, sudo and logrotate all work there; a Codespace has no systemd, so check units in CI).

## Goal

`inv-1` is a small server: `inventory-writer` (given) writes about 20 rows per second into SQLite and never stops. Nobody has ever restored one of its backups. You build what a real admin would:

1. `scripts/retention.py`: decides which backups to keep (last N + daily + weekly + monthly, the "grandfather-father-son" policy).
2. `scripts/backup.sh`: a **consistent** snapshot of the live database (not `cp`), the config, a manifest, compression, a checksum, a lock, pruning.
3. `scripts/restore.sh`: verifies first, restores into an empty directory, proves the data is complete.
4. A **systemd timer** that runs it nightly, an **OnFailure alert**, and **logrotate** for the writer's log.
5. A **disaster drill** in CI: the database is deleted, you restore it by following your own runbook, and you measure **RTO** (how long you were down) and **RPO** (how much data you lost).

## Why it matters for DevOps jobs

The AGCO posting lists Linux and Windows servers and monitoring. "How do you back up a database that is being written to?", "How do you know your backups work?", "What's your RPO/RTO?" and "Cron or systemd timers?" are standard interview questions, and "we had backups but could not restore them" is a classic postmortem. After today you can answer all four with numbers from your own runs.

No earlier day's code is needed (day 12's systemd knowledge helps).

## What you are given (don't edit; `SHA256SUMS` checks them)

```
skills/linux-backup/
  app/writer.py                    the busy writer (read its docstring: WAL mode, checkpoints off, SIGHUP reopens the log)
  server/provision.sh              builds a healthy inv-1 on the runner, ends with "provision: ok rows=<n>"
  server/inventory-writer.service  its unit (installed by provision.sh)
  server/inventory.conf            its config, installed to /etc/inventory/ (contains a pretend secret)
  fixtures/backups.txt             67 lines: backup names as `ls` would print them, plus junk, duplicates, blanks
  fixtures/expected-keep.txt       the 15 names the default policy keeps, newest first
  SHA256SUMS                       run from skills/linux-backup/: sha256sum -c SHA256SUMS
  skeleton/                        TODO-only files: scripts/{retention.py,backup.sh,restore.sh}, tests/test_retention.py,
                                   requirements-dev.txt, pytest.ini, systemd/ (3 units), logrotate/inventory,
                                   linux-backup.yml, gitignore, README.md, RUNBOOK.md
```

SHA256SUMS itself has sha256 `d84f4e69bd6fd1f80667263d78aabf99d8c5b3ad4cf89e230c5b6ad0e4366295`.

Layout after `sudo server/provision.sh` (your "what good looks like" picture):

```
user/group inventory                            system user, nologin
/opt/inventory/writer.py                        root:root 0644
/etc/inventory/inventory.conf                   root:inventory 0640
/var/lib/inventory/inventory.db (-wal, -shm)    inventory:inventory, dir 0750
/var/log/inventory/writer.log                   inventory:inventory, dir 0750
inventory-writer.service                        enabled, running
```

What you add: `/var/backups/inventory/` (root 0700), `/usr/local/sbin/inventory-backup` (your backup.sh), `/usr/local/lib/inventory-backup/retention.py`, three units in `/etc/systemd/system/`, `/etc/logrotate.d/inventory`, `/var/log/inventory-backup-alerts.log`.

## The retention rules (retention.py)

Input: one name per line on stdin.

1. Strip spaces; skip empty lines. A **valid** name is exactly `inventory-YYYYmmddTHHMMSSZ.tar.zst` (lowercase `inventory`, UTC) **and** a real date and time (`20261131` or hour `25` is invalid). Everything else is **ignored** (reported, never deleted). A name that appears twice counts once.
2. Sort valid names newest first.
3. `--last N`: keep the N newest.
4. `--daily N` / `--weekly N` / `--monthly N`: bucket each backup by UTC date / ISO year + week (`date.isocalendar()`) / year + month. Keep the **newest backup in each of the N most recent buckets that have a backup**. Buckets without backups don't count (a 6-day gap doesn't use up 6 of your 7 dailies).
5. Keep = everything any rule keeps. Delete = the rest. Both newest first.
6. Defaults: `--last 3 --daily 7 --weekly 4 --monthly 6`. All four 0, or any negative value → `ValueError`, CLI exit 2 (a policy that deletes everything is a bug, not a policy).

CLI output: `keep <name>` lines, then `delete <name>` lines, then `ignored <line>` lines (input order), then the last line `retention: keep K, delete D, ignored I`.

**Expected for `fixtures/backups.txt`:**

| Policy | keep | delete | ignored |
|---|---|---|---|
| defaults | 15 (exactly `expected-keep.txt`, in that order) | 42 | 7 |
| `--last 0 --daily 7 --weekly 0 --monthly 0` | 7 | 50 | 7 |
| `--last 1 --daily 0 --weekly 0 --monthly 0` | 1 | 56 | 7 |
| `--last 0 --daily 0 --weekly 0 --monthly 12` | 9 (only 9 months have backups) | 48 | 7 |

Worth noticing before you code: why is `inventory-20261130T230000Z` kept but `inventory-20261201T020000Z` deleted, and why does `inventory-20261206T020000Z` survive when 7, 5 and 4 Dec don't?

## backup.sh contract

- Root only (else exit 2). Settings from the environment: `BACKUP_DIR` (default `/var/backups/inventory`), `DB` (`/var/lib/inventory/inventory.db`), `CONF_DIR` (`/etc/inventory`), `KEEP_LAST/KEEP_DAILY/KEEP_WEEKLY/KEEP_MONTHLY` (3/7/4/6), `RETENTION` (path to retention.py: next to the script, else `/usr/local/lib/inventory-backup/retention.py`).
- `umask 077`; `BACKUP_DIR` is `root:root 0700`.
- Lock: `flock -n` on `$BACKUP_DIR/.lock`. Busy → `backup: another backup is running` on stderr, exit **3**, nothing written.
- Snapshot with SQLite's **online backup** (`sqlite3 "$DB" ".backup '<file>'"` or `VACUUM INTO`) into a `mktemp -d` staging dir. `PRAGMA integrity_check` on the snapshot must print `ok`.
- `MANIFEST.json` with exactly: `name`, `created_utc`, `host`, `rows`, `max_id`, `last_ts` (newest `events.ts` in the snapshot), `db_sha256`.
- Archive `inventory-<UTC YYYYmmddTHHMMSSZ>.tar.zst` containing `inventory.db`, `MANIFEST.json` and `etc/inventory/inventory.conf`. Written as `<name>.partial`, then `mv` into place. Sidecar `<name>.sha256` in `sha256sum` format. Both `0600`. If the name already exists, wait for the next second.
- Prune: feed the archive names to retention.py with the KEEP_* values; delete each `delete` archive **and** its sidecar; never touch anything else.
- Success: last line `backup: <name> <bytes> bytes, <rows> rows in <s>s`, exit 0. Any failure: `backup: FAILED: <reason>` on stderr, exit 1, no `.partial` and no staging dir left behind (`trap`).

## restore.sh contract

- `restore.sh <archive> <target-dir>`, root only. Wrong arg count, non-root, a target that exists and isn't empty, or a target inside `/var/lib/inventory` → exit 2.
- Verify **before** extracting: sidecar missing or `sha256sum -c` fails → `restore: checksum mismatch`, exit 1, target not created (or still empty).
- Extract, then check: `integrity_check` = `ok`, `COUNT(*)` = manifest `rows`, sha256 of `inventory.db` = manifest `db_sha256`. All good → `restore: <name> ok, <rows> rows in <s>s`, exit 0. Anything else → `restore: FAILED: <why>`, exit 1.

## First push (10 min, no code): criterion 0

On GitHub, switch to `task/2026-12-14`, open `days/2026-12-14/NOTES.md`, click the pencil, fill in the 3 top lines and commit to that branch. If something fails, paste the error in Agent Hub; that counts.

## Setup (20 min)

1. Read `app/writer.py`'s docstring and `server/provision.sh`. Fill the **Predictions** table in NOTES.md (before you try anything).
2. Move the skeleton: `scripts/`, `tests/`, `requirements-dev.txt`, `pytest.ini`, `systemd/`, `logrotate/`, `README.md`, `RUNBOOK.md` into `skills/linux-backup/`, `gitignore` → `skills/linux-backup/.gitignore`, `linux-backup.yml` → `.github/workflows/linux-backup.yml`. Delete `skeleton/`. `chmod 755` the `.sh` files (in the browser: `git update-index --chmod=+x` needs a terminal; a Codespace is easiest, or set the mode in CI and say so in the README).

## Plan

### C1, pass line (70 min): the policy
1. (40 min) `retention.py`: `parse_name`, `plan`, `main`. Try it: `python3 scripts/retention.py < fixtures/backups.txt | tail -1`.
2. (20 min) `tests/test_retention.py` against the table above.
3. (10 min) Workflow with job `lint` only. Push, get it green.

### C2 (110 min): backup and restore, proven on the runner
4. (40 min) `backup.sh`. Test in CI step by step (provision first); print what you create with `ls -la`.
5. (30 min) `restore.sh`.
6. (40 min) Job `server` with the drills of criterion 5. Do the naive-cp drill **first** (the writer checkpoints after 15 minutes; after that `cp` looks fine and the lesson is hidden).

### C3 (90 min): run it like a server, then lose the database
7. (30 min) The three units, the timer, the alert drill, `systemd-analyze security`.
8. (15 min) logrotate.
9. (20 min) Disaster drill following your RUNBOOK, numbers in the step summary.
10. (25 min) README + RUNBOOK.

## Acceptance criteria (paths relative to `skills/linux-backup/`; "in CI" = the latest run of `linux-backup.yml` on `task/2026-12-14`)

**First push**
- [ ] 0. `days/2026-12-14/NOTES.md` has the 3 top lines filled in (or an error pasted in Agent Hub), committed by you and pushed.

**C1, pass line**
- [ ] 1. `scripts/retention.py`, stdlib only, with `parse_name`, `plan`, `main`, following the rules above: the 4 table rows exact for `fixtures/backups.txt` (default keep list identical to `expected-keep.txt`, same order); ignored lines reported in input order; duplicates and padded lines counted once; input list not mutated; all-zero or negative policy → `ValueError`, CLI `retention: error: …` on stderr, exit 2; CLI last line `retention: keep K, delete D, ignored I`, exit 0.
- [ ] 2. `tests/test_retention.py` has 10+ tests (the 4 table rows, invalid names: `20261131`, hour 25, wrong case, `.sha256`/`.partial` sidecars, dashed date; shuffled input → same plan; no mutation; ValueError cases; `main` output + exit codes). `requirements-dev.txt` pins pytest with `==`, `pytest.ini` sets testpaths + pythonpath. `.github/workflows/linux-backup.yml`: push to `task/**` with a paths filter + `workflow_dispatch`, `permissions: contents: read`, concurrency per ref, `ubuntu-24.04`, every `uses:` pinned to a full SHA with a version comment. Job `lint` (timeout ≤ 10): `sha256sum -c SHA256SUMS`, pytest green, `shellcheck scripts/*.sh server/*.sh` clean.

**C2, backup and restore**
- [ ] 3. `scripts/backup.sh` (100755, `set -euo pipefail`) follows the backup.sh contract: root check (2), lock (3), online backup + integrity_check, 7-key MANIFEST.json, `.partial` → `mv`, sidecar, both files 0600 in a 0700 root dir, prune of archive + sidecar via retention.py, success line, `FAILED` line + exit 1 with nothing left behind.
- [ ] 4. `scripts/restore.sh` (100755, `set -euo pipefail`) follows the restore.sh contract: exit 2 cases, checksum verified before extracting, three data checks, success line / `FAILED` + exit 1.
- [ ] 5. Job `server` (`needs: lint`, `ubuntu-24.04`, timeout ≤ 15) runs `sudo server/provision.sh` and then, in CI with exit codes asserted: **(a) naive cp** of only `inventory.db` while the writer runs, prints `naive-cp: <rows or error> vs live <rows>` and asserts the copy is unreadable or has fewer rows; **(b)** a backup + restore into an empty dir → exit 0, restored `inventory.conf` identical to `/etc/inventory/inventory.conf` (`cmp`); **(c) tamper**: one byte changed in a copy of the archive → restore exit exactly 1 and the target empty; sidecar removed → exit 1; **(d) lock**: while `flock` holds `$BACKUP_DIR/.lock` in the background, backup.sh exits exactly 3 and creates nothing; **(e) keep-last**: after 5 backups in a row exactly 3 archives + 3 sidecars remain, and a file `keep-me.txt` you put in `BACKUP_DIR` is still there; `ls -la` of the dir printed.

**C3, run it like a server, then lose the database**
- [ ] 6. `systemd/`: `inventory-backup.service` (Type=oneshot, ExecStart=/usr/local/sbin/inventory-backup, Nice + IOSchedulingClass, `OnFailure=inventory-backup-alert@%n.service`, hardening including `ProtectSystem=strict` with only the paths it needs writable, `PrivateNetwork=yes`, `PrivateTmp`, `ProtectHome`, `NoNewPrivileges`), `inventory-backup.timer` (OnCalendar daily 02:15 UTC, `Persistent=true`, `RandomizedDelaySec`, enabled), `inventory-backup-alert@.service` (appends `ALERT <unit> failed at <UTC>` to `/var/log/inventory-backup-alerts.log`). In CI: `systemd-analyze verify` clean on all 3; `systemd-analyze calendar` + `systemctl list-timers` printed; `systemd-analyze security inventory-backup.service` exposure ≤ 5.0 (before/after in the README); `systemctl start inventory-backup.service` succeeds; **alert drill**: a drop-in setting `BACKUP_DIR=/proc/inventory-backups` makes the start fail and an ALERT line naming `inventory-backup.service` appears within 10 s; drop-in removed, `reset-failed`, start succeeds again.
- [ ] 7. `logrotate/inventory` (daily, rotate 14, compress, delaycompress, missingok, notifempty, `su inventory inventory`, `create 0640 inventory inventory`, sharedscripts, postrotate sends SIGHUP to inventory-writer.service). In CI: `logrotate -d` shows no error; `logrotate -f` → `writer.log.1` exists and the new `writer.log` is `inventory:inventory 0640` and gets `log reopened (SIGHUP)` + new event lines within 3 s; a second `-f` → `writer.log.2.gz` exists.
- [ ] 8. **Disaster drill** in CI, steps taken from your RUNBOOK: take a backup through the service ("last night's backup"), let the writer run ~20 s more, note the live `max(id)`, then stop the writer and delete `inventory.db*`; restore the newest archive to a scratch dir, move the DB into place with the right owner and mode, start the writer; assert rows are growing again within 5 s. Print `disaster: RTO <s>s, RPO <s>s (<n> rows lost)` (RTO = writer stopped → writer writing again; RPO = deletion time − manifest `last_ts`; rows lost = live max_id − manifest max_id). `if: always()` diagnostics (status of the 3 units, last 30 journal lines of each, `ls -la` of the backup dir, the alert log). Step summary table: tests, the 5 drills of criterion 5, security exposure, alert drill, logrotate, RTO/RPO/rows lost. Latest run: both jobs green.
- [ ] 9. README has every skeleton section in your own words (badge, Mermaid, why `cp` is not a backup with your numbers, retention table, drill table with run links, RPO/RTO, timer vs cron with 4+ differences, how to run, 3 "what I learned"); RUNBOOK has every section, and the restore steps are the ones your CI drill runs; `skeleton/` is gone; `sha256sum -c SHA256SUMS` passes; scripts are 100755; no `*.db`, archives, `__pycache__` or `.pytest_cache` committed; 3+ commits of your own.

## Hints and unstick table

| Stuck on | Look at |
|---|---|
| `naive-cp` gives "no such table: events" | That's the lesson, not a bug. In WAL mode the rows are in `inventory.db-wal` until a checkpoint, and the writer checkpoints every 15 min. Copying the three files one after another isn't safe either: they can change between the copies. |
| `.backup` vs `VACUUM INTO` | Both give a consistent snapshot of a live DB. `.backup` copies pages, `VACUUM INTO` writes a fresh compacted file. Either is fine; say which you chose and why. |
| `sqlite3: unable to open database file` under systemd | A WAL reader needs to write the `-shm` file, so `/var/lib/inventory` must be in `ReadWritePaths=` even though you only read. With a reduced `CapabilityBoundingSet`, root also needs `CAP_DAC_OVERRIDE` to write a file owned by `inventory`. |
| tar with zstd | GNU tar on 24.04: `tar --zstd -cf out.tar.zst -C <dir> .` (or pipe through `zstd -q -o`). `-C` keeps absolute paths out of the archive. |
| Getting `etc/inventory/inventory.conf` into the archive | Copy it into the staging dir under `etc/inventory/` (keep its mode), then tar the staging dir. |
| Writing MANIFEST.json from bash | `python3 -c 'import json,sys; ...'` or `jq -n --arg ... --argjson ...` (jq is on the runner). |
| Two backups in the same second | The name has seconds only. Under the lock: `while [[ -e "$BACKUP_DIR/$name" ]]; do sleep 1; name=...; done`. |
| Lock drill races | Don't start two backups and hope they overlap. `sudo flock "$BACKUP_DIR/.lock" sleep 10 &`, `sleep 1`, then run backup.sh and expect 3. |
| `set -e` and expected non-zero exits in CI | `rc=0; sudo scripts/restore.sh ... || rc=$?; test "$rc" -eq 1`. |
| Changing one byte | `printf 'X' \| dd of=copy.tar.zst bs=1 seek=200 count=1 conv=notrunc`. |
| Alert unit gets the wrong name | In `OnFailure=inventory-backup-alert@%n.service`, `%n` is the full name of the failing unit; inside the template, `%i` is that name back. |
| Drop-in for the alert drill | `/etc/systemd/system/inventory-backup.service.d/drill.conf` with `[Service]` + `Environment=BACKUP_DIR=/proc/inventory-backups`, then `daemon-reload`. Remove it, `daemon-reload`, `reset-failed`. |
| `systemctl start` of a oneshot | It waits until the service finishes and returns non-zero if it failed. That's what you assert. |
| logrotate "insecure permissions" / "parent directory" | The log dir belongs to `inventory`; `su inventory inventory` in the stanza tells logrotate to rotate as that user. |
| logrotate does nothing | `notifempty` + a fresh state file; `-f` forces it. `-d` is a dry run that prints what it would do. |
| Restored DB and the writer won't start | Owner and mode: `inventory:inventory`, `0640`. Delete stale `-wal`/`-shm` before moving the restored file in. |
| After the disaster the ids repeat | The writer continues from the restored `max(id)`, so ids that were lost get reused for new rows. Worth a sentence in the README: what would that do to a system that had already read the lost rows? |
| Timing in bash | `start=$(date +%s.%N)` … `echo "$(date +%s.%N) - $start" \| bc`, or `$SECONDS` for whole seconds. |
| Finding a SHA for an action | The action's Releases page → tag → full commit SHA; write `# vX.Y.Z` after it. |

The given writer and the retention numbers were checked locally (the naive-cp result, `.backup` consistency and SIGHUP reopen were run against `writer.py`; the table above against a private reference implementation). `provision.sh` has no reference run on a GitHub runner yet; if it fails there, paste the step log in Agent Hub, which counts.

## Stretch goals (not graded)

- Encrypt archives with `age` (public key on the server, private key not) and show restore needs the private key.
- Off-site copy: a second "remote" dir that only receives archives whose checksum verified, with its own retention.
- A weekly **restore test** timer that restores the newest archive into a scratch dir and alerts if it fails, since an untested backup is a hope, not a backup.
- A `--keep-within 48h` rule, and a test showing what it changes for the fixture.

## Resources (official docs)

- SQLite online backup and WAL: https://www.sqlite.org/backup.html, https://www.sqlite.org/wal.html, https://www.sqlite.org/cli.html (`.backup`), https://www.sqlite.org/lang_vacuum.html#vacuuminto, https://www.sqlite.org/pragma.html#pragma_integrity_check
- systemd timers and calendar syntax: https://www.freedesktop.org/software/systemd/man/latest/systemd.timer.html, https://www.freedesktop.org/software/systemd/man/latest/systemd.time.html
- `OnFailure=`, specifiers (`%n`, `%i`), drop-ins: https://www.freedesktop.org/software/systemd/man/latest/systemd.unit.html
- Oneshot services: https://www.freedesktop.org/software/systemd/man/latest/systemd.service.html
- Sandboxing (`ProtectSystem`, `PrivateNetwork`, `ReadWritePaths`, `Nice`, `IOSchedulingClass`): https://www.freedesktop.org/software/systemd/man/latest/systemd.exec.html
- `systemd-analyze` (verify, calendar, security): https://www.freedesktop.org/software/systemd/man/latest/systemd-analyze.html
- logrotate: https://man7.org/linux/man-pages/man8/logrotate.8.html
- flock: https://man7.org/linux/man-pages/man1/flock.1.html
- GNU tar: https://www.gnu.org/software/tar/manual/tar.html; zstd: https://github.com/facebook/zstd
- sha256sum: https://www.gnu.org/software/coreutils/manual/html_node/sha2-utilities.html
- Python `datetime.isocalendar`, `re`, `argparse`: https://docs.python.org/3/library/datetime.html, https://docs.python.org/3/library/re.html, https://docs.python.org/3/library/argparse.html
- pytest: https://docs.pytest.org/en/stable/
- ShellCheck: https://www.shellcheck.net/wiki/
- Workflow syntax and pinning actions: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax, https://docs.github.com/en/actions/reference/security/secure-use
- Step summary: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands
- actions/checkout, actions/setup-python: https://github.com/actions/checkout, https://github.com/actions/setup-python
