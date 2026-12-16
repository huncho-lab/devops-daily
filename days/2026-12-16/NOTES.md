# Day log, 2026-12-16 (fill in yourself)

## First push (criterion 0: fill in these 3 lines, commit, push)
- Working from (browser / Codespaces / WSL / laptop): ______
- Time I have today: ______
- What I want from the daily tasks (keep as is / lighter tasks / pause until <date> / weekends only): ______

Errors (if any):

## Predictions (5 min, before you try anything)

| Question | My guess |
|---|---|
| Who is PID 1 in the naive container: `sh`, `start.sh` or `python3`? | |
| How long does `docker stop` take on the idle naive container, and with which exit code? | |
| jobd as PID 1 runs `/spawn?n=5`. How many zombies after 2 s? | |
| `--memory 128m` and jobd allocates 200 MiB. Exit code? What does `docker inspect` show? | |
| `cpus: 0.5`: how many wall-clock seconds does 3 s of busy CPU take? | |

## Measured (local, before CI)

| Drill | Naive | Fixed |
|---|---|---|
| idle stop (s, exit) | | |
| 13 s job (exit, job) | | |
| 30 s job (exit, abandoned) | – | |
| zombies without / with init | – | |

## Checkpoints
- [ ] C1: doctor.py exact on the fixture, 12+ tests, lint job green
- [ ] C2: fixed Dockerfile, stop + zombie drills asserted in CI
- [ ] C3: compose limits read back from cgroup v2, OOM / restart / CPU / pids drills green

## Time log
| Block | Start | End | Notes |
|---|---|---|---|
| C1 | | | |
| C2 | | | |
| C3 | | | |
