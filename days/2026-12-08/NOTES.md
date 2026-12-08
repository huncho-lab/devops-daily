# Day log, 2026-12-08 (fill in yourself)

## First push (criterion 0: fill in these 3 lines, commit, push)
<!-- TODO: replace each ______ ; if something failed, paste its exact output under "Errors" -->
- Working from (browser / Codespaces / WSL / laptop): ______
- Time I have today: ______
- What I want from the daily tasks (keep as is / lighter tasks / pause until <date> / weekends only): ______

Errors (if any):

## Before you build: predictions
- With scrape 5s, evaluation 5s, a `[1m]` rate window, `for: 30s` and `group_wait: 5s`, how many seconds from "chaos on" until alertsink receives OrdersHighErrorRate? ______ (show the sum)
- And from "chaos off" until the resolved message arrives? ______
- OrdersTargetDown (`for: 15s`, no rate window): fired after ______ s, resolved after ______ s
- Why is `histogram_quantile` over `sum by (le)` correct, but averaging per-pod p95 values wrong? ______

## Afterwards: how close were you?

| Drill | Predicted fire (s) | Measured fire (s) | Predicted resolve (s) | Measured resolve (s) | Run link |
|---|---|---|---|---|---|
| errors | | | | | |
| latency | | | | | |
| down | | | | | |

## Checkpoints
- [ ] C1: instrumentation.py matches the fixture, 8+ tests, promtool check metrics clean in CI
- [ ] C2: rules + promtool tests, Alertmanager + amtool, Grafana provisioned, compose up --wait, check-stack 8/8
- [ ] C3: load + 3 drills green with measured seconds, Watchdog, summary table, README time-to-alert

## Time log

| Block | Files | Start | End | Pushed? | Notes |
|---|---|---|---|---|---|
| First push | days/2026-12-08/NOTES.md | | | | |
| Setup | skeleton moved, .gitignore | | | | |
| C1 | app/instrumentation.py, tests/, obs-stack.yml (lint) | | | | |
| C2 | prometheus/, alertmanager/, grafana/, compose.yaml, check_stack.sh | | | | |
| C3 | load.sh, drill.sh, summary, README.md | | | | |
