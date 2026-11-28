# Day log, 2026-11-28 (fill in yourself)

## First push (criterion 0: fill in these 3 lines, commit, push)
<!-- TODO: replace each ______ ; if something failed, paste its exact output under "Errors" -->
- Working from (browser / Codespaces / WSL / laptop) and Python version (`python3 --version`): ______
- Time I have today: ______
- What I want from the daily tasks (keep as is / lighter tasks / pause until <date> / weekends only): ______

Errors (if any):

## Setup: access-small.log by hand (before writing code)
- lines / parsed / malformed: ______
- 2xx / 3xx / 4xx / 5xx: ______
- error rate: ______
- sorted latencies (ms) and p50 by nearest rank: ______

## Checkpoints
- [ ] C1: parser + counts match criteria 2-4
- [ ] C2: latency, top lists, incident window, SLO, JSON, 10+ unit tests
- [ ] C3: alerts.yml + promtool tests, workflow green, README

## Time log

| Block | Files | Start | End | Pushed? | Notes |
|---|---|---|---|---|---|
| First push | days/2026-11-28/NOTES.md | | | | |
| C1 | scripts/log_report.py (parse + counts) | | | | |
| C2a | scripts/log_report.py (latency, tops, incident, SLO, JSON) | | | | |
| C2b | tests/test_log_report.py | | | | |
| C3a | rules/alerts.yml, rules/alerts.test.yml | | | | |
| C3b | .github/workflows/observability.yml | | | | |
| C3c | README.md | | | | |
