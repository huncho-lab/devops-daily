# Day log, 2026-12-02 (fill in yourself)

## First push (criterion 0: fill in these 3 lines, commit, push)
<!-- TODO: replace each ______ ; if something failed, paste its exact output under "Errors" -->
- Working from (browser / Codespaces / WSL / laptop) and Docker version if local (`docker compose version`): ______
- Time I have today: ______
- What I want from the daily tasks (keep as is / lighter tasks / pause until <date> / weekends only): ______

Errors (if any):

## Setup: suspicious lines BEFORE running anything
Read TICKET.md, app/server.py's docstring and broken/. Note each line that looks wrong and your guess why.
- ______
- ______
- ______
- Which symptom do you expect to see FIRST, and why that one? ______

## Afterwards: how good were the guesses?
- Guessed right: ______
- Missed (and what evidence found it): ______

## Checkpoints
- [ ] C1: job broken + triage.sh + evidence-broken artifact + Detection written
- [ ] C2: 5 fix commits, smoke.sh 5/5 in job fixed, smoke exits 1 on broken
- [ ] C3: hardening, persistence drill N → N+1, summary table, INCIDENT.md + README

## Time log

| Block | Files | Start | End | Pushed? | Notes |
|---|---|---|---|---|---|
| First push | days/2026-12-02/NOTES.md | | | | |
| C1 | workflow (job broken), scripts/triage.sh, INCIDENT.md Detection | | | | |
| C2a | compose/ (5 fix commits), INCIDENT.md table | | | | |
| C2b | scripts/smoke.sh, job fixed, broken-smoke assertion | | | | |
| C3a | compose/ hardening, drill, summary | | | | |
| C3b | INCIDENT.md, README.md | | | | |
