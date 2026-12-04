# Day log, 2026-12-04 (fill in yourself)

## First push (criterion 0: fill in these 3 lines, commit, push)
<!-- TODO: replace each ______ ; if something failed, paste its exact output under "Errors" -->
- Working from (browser / Codespaces / WSL / laptop / a real VM): ______
- Time I have today: ______
- What I want from the daily tasks (keep as is / lighter tasks / pause until <date> / weekends only): ______

Errors (if any):

## Before you build: predictions
- How many seconds will a deploy take (switch + restart + healthy)? ______
- How many of ~50 health probes will fail during a restart-based deploy? ______
- What `systemd-analyze security` exposure will the unit have with NO hardening? And after? ______ / ______

## Afterwards: how close were you?
- Deploy seconds: ______  Failed probes: ______ / ______
- Exposure before / after: ______ / ______

## Checkpoints
- [ ] C1: install.sh idempotent, unit + nginx valid, 1.0.0 live through nginx on loopback-only upstream
- [ ] C2: deploy.sh with health gate + auto rollback, crash + unhealthy drills exit 1 and stay on 1.1.0, smoke 5/5, rollback.sh
- [ ] C3: hardening ≤ 3.0 exposure, kill -9 drill, downtime probe, summary, RUNBOOK + README

## Time log

| Block | Files | Start | End | Pushed? | Notes |
|---|---|---|---|---|---|
| First push | days/2026-12-04/NOTES.md | | | | |
| C1 | install.sh, statusd.service, statusd.conf, statusd.env.example, linux-deploy.yml | | | | |
| C2a | deploy.sh (gate + rollback + log + prune) | | | | |
| C2b | smoke.sh, rollback.sh, drills in CI | | | | |
| C3a | hardening, security score, kill -9 + downtime probe | | | | |
| C3b | RUNBOOK.md, README.md | | | | |
