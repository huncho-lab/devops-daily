# Day log, 2026-12-01 (fill in yourself)

## First push (criterion 0: fill in these 3 lines, commit, push)
<!-- TODO: replace each ______ ; if something failed, paste its exact output under "Errors" -->
- Working from (browser / Codespaces / WSL / laptop) and Python version (`python3 --version`): ______
- Time I have today: ______
- What I want from the daily tasks (keep as is / lighter tasks / pause until <date> / weekends only): ______

Errors (if any):

## Setup: predict by hand (before looking at criterion 3)
Use the evaluation order in the brief and `fixtures/flags.json`. Write (enabled, reason), or "depends on bucket" where the bucket decides.
- new-checkout, u-013: ______
- beta-search, u-003 (country DE): ______
- payments-v2, u-001 (it is in `allow`): ______
- canary-api, u-100: ______
- Why does the bucket hash include the flag key, not just the user id? ______

## Checkpoints
- [ ] C1: logic.py matches criteria 2-4
- [ ] C2: repo + API (14+ tests, coverage >= 85), emulator job green
- [ ] C3: container + smoke, Terraform validate + tflint, workflow green, AWS-vs-GCP.md, README

## Time log

| Block | Files | Start | End | Pushed? | Notes |
|---|---|---|---|---|---|
| First push | days/2026-12-01/NOTES.md | | | | |
| C1 | requirements*.txt, pytest.ini, src/flagsvc/logic.py, tests/test_logic.py | | | | |
| C2a | src/flagsvc/repo.py, src/flagsvc/app.py, tests/conftest.py, tests/test_app.py | | | | |
| C2b | tests/test_firestore_emulator.py, workflow jobs test + emulator | | | | |
| C3a | Dockerfile, .dockerignore, scripts/smoke.sh, job container | | | | |
| C3b | terraform/*, job terraform, job summary | | | | |
| C3c | AWS-vs-GCP.md, README.md | | | | |
