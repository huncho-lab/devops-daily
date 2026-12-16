<!-- MOVE TO: skills/docker-pid1/README.md   (criterion 9). Replace every TODO with your own words and numbers. -->
# jobd: PID 1, signals and resource limits

TODO: workflow status badge for docker-pid1.yml (branch task/2026-12-16)

## What happens on `docker stop`
TODO: Mermaid sequence diagram: docker stop -> SIGTERM to PID 1 -> (naive: ignored, 10 s, SIGKILL) vs
(fixed: init forwards -> jobd drains -> exit 0), with the stop timeout

## Stop drills
TODO: table naive vs fixed: idle stop seconds + exit code, 12 s job (exit, finished/lost), 30 s job; run link(s)

## Why the naive image ignores SIGTERM
TODO: 3-5 sentences: shell form, who is PID 1, why the kernel drops SIGTERM for PID 1 without a handler,
and why the trailing echo in start.sh matters (or: what `exec` would change)

## Zombies
TODO: what a zombie is, the /stats numbers with and without --init / init: true, and what tini (docker-init) does

## Exit codes cheat sheet
TODO: 0, 1, 125, 126, 127, 137 (+ OOMKilled), 139, 143 -> meaning, with an example from your CI run

## Resource limits
TODO: table compose setting -> cgroup v2 file -> value read by cgroup-report.sh -> what happened in the drill
(OOM, restart count, throttling numbers, pids failure point)

## Container doctor
TODO: what doctor.py checks, the fixture totals, one false positive you'd expect in real life (hint: proxy/db)

## How to run
TODO: local commands (tests, doctor, build both images, compose up --wait, a drill, down -v)

## What I learned
TODO: 3 bullets
