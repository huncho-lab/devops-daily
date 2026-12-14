# Day log, 2026-12-14 (fill in yourself)

## First push (criterion 0: fill in these 3 lines, commit, push)
- Working from (browser / Codespaces / WSL / laptop): ______
- Time I have today: ______
- What I want from the daily tasks (keep as is / lighter tasks / pause until <date> / weekends only): ______

Errors (if any):

## Predictions (5 min, before you try anything)

| Question | My guess |
|---|---|
| `cp inventory.db` while the writer runs, then `SELECT COUNT(*)` on the copy: what happens? | |
| How many of the 57 valid names in fixtures/backups.txt does the default policy keep? | |
| 5 backups in a row today with the default policy: how many archives remain? Without `--last`? | |
| A timer with `Persistent=true`: the server was off at 02:15. What happens when it boots at 08:00? | |
| Disaster drill: RTO in seconds? RPO in seconds? | |

## Checkpoints
- [ ] C1: retention.py exact on the fixture, tests + lint job green
- [ ] C2: backup.sh + restore.sh, 5 drills green in job `server`
- [ ] C3: timer + alert drill, logrotate, disaster drill numbers, README + RUNBOOK

## Time log
| Block | Start | End | Notes |
|---|---|---|---|
| C1 | | | |
| C2 | | | |
| C3 | | | |
