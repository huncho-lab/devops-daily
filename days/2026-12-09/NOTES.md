# Day log, 2026-12-09 (fill in yourself)

## First push (criterion 0: fill in these 3 lines, commit, push)
<!-- TODO: replace each ______ ; if something failed, paste its exact output under "Errors" -->
- Working from (browser / Codespaces / WSL / laptop): ______
- Time I have today: ______
- What I want from the daily tasks (keep as is / lighter tasks / pause until <date> / weekends only): ______

Errors (if any):

## Before you build: predictions (5 min, by hand, from the brief)
- The 10-record batch in `fixtures/events/sqs-batch.json`: which messageIds fail, and why? ______
- If Lambda had NO `ReportBatchItemFailures`, what happens to the 7 good records of that batch? ______
- A poison message with `maxReceiveCount = 3`: how many times does the handler see it before it lands in the DLQ? ______
- Lambda timeout 10 s, queue visibility timeout 5 s: what goes wrong? ______
- The marker Put and the totals Update as two separate calls: describe one crash that double-counts fuel. ______

## Afterwards
| Check | Expected | My CI run | Run link |
|---|---|---|---|
| batch failures | 3 (…03, …07, …09) | | |
| poison drill DLQ | 11 | | |
| outage drill | 70 → redrive 70 → 11 | | |
| terraform test | 8+ passed | | |

## Checkpoints
- [ ] C1: logic.py + test_logic.py match criterion 3 exactly
- [ ] C2: handler + moto tests, both drills, redrive.py, coverage ≥ 85
- [ ] C3: Terraform + terraform test + tflint + trivy, workflow green, README + RUNBOOK

## Time log

| Block | Files | Start | End | Pushed? | Notes |
|---|---|---|---|---|---|
| First push | days/2026-12-09/NOTES.md | | | | |
| Setup | skeleton moved, .gitignore, venv | | | | |
| C1 | src/fleet/logic.py, tests/test_logic.py | | | | |
| C2 | handler.py, conftest.py, test_handler.py, test_drill.py, tools/redrive.py | | | | |
| C3 | infra/*.tf, infra/tests/, aws-events.yml, README.md, RUNBOOK.md | | | | |
