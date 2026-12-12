# Day log, 2026-12-12 (fill in yourself)

## First push (criterion 0: fill in these 3 lines, commit, push)
- Working from (browser / Codespaces / WSL / laptop): ______
- Time I have today: ______
- What I want from the daily tasks (keep as is / lighter tasks / pause until <date> / weekends only): ______

Errors (if any):

## Predictions (10 min, BEFORE you open server/break.sh)
Read TICKET.md and server/provision.sh only. For each fault id, guess what users would see
(which of the 4 smoke checks fail) and the one command that would prove it.

| Fault id | Smoke checks that fail (guess) | Command that proves it (guess) |
|---|---|---|
| cert_expired | | |
| port_conflict | | |
| dns | | |
| disk_full | | |
| permissions | | |

- Which faults will leave `/healthz` green? ______
- Two faults break only `POST /items`. How will diagnose.sh tell them apart? ______

## Checkpoints
- [ ] C1: smoke + collect, drill matrix shows smoke failing for 5 faults and passing for none
- [ ] C2: diagnose.sh names 6/6 blind in CI, RUNBOOK.md
- [ ] C3: fix.sh 5/5 with no data loss, summary table, INCIDENT.md, README

## Time log
| Block | Start | End | Notes |
|---|---|---|---|
| C1 | | | |
| C2 | | | |
| C3 | | | |
