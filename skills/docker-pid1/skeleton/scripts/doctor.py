#!/usr/bin/env python3
"""MOVE TO: skills/docker-pid1/scripts/doctor.py   (criteria 1, 2, 7)

Container doctor: reads `docker container inspect` JSON and says why each container stopped and what is risky.
Python 3.12 stdlib only. The rules, the severity of each finding and the exact output are in
days/2026-12-16/TASK.md ("Doctor contract"). You write all of it; nothing here is a solution.

Usage:
  doctor.py <file|->                 text report (stdin with -)
  doctor.py --format json <file|->   the same as JSON
Exit: 2 if any crit finding, 1 if any warn (no crit), 0 otherwise; 3 + 'doctor: error: <why>' on stderr for
unreadable input (bad JSON, not an object/array, a container without Name or State, missing file, no argument).
"""

SEVERITY = {
    # TODO: the 11 finding ids -> "crit" | "warn" | "info" (table in the brief)
}


def load(text):
    """TODO: parse docker inspect output: a JSON array of containers, or a single container object.
    Return a list of dicts. Raise ValueError('<why>') for anything else (see the contract)."""
    raise NotImplementedError


def exit_reason(status, exit_code, oom_killed):
    """TODO: 'running' | 'ok' | 'oom-killed' | 'docker-run-failed' | 'not-executable' | 'not-found' |
    'signal:<NAME>' | 'app-error', in the order of the contract. Hint: signal.Signals(n).name."""
    raise NotImplementedError


def findings(container):
    """TODO: list of finding ids for one container, sorted by severity (crit, warn, info) then by id.
    Must not modify the input."""
    raise NotImplementedError


def report(containers):
    """TODO: return (lines, totals): one line per container sorted by name (without the leading '/'),
    then the summary line; totals = {'crit': n, 'warn': n, 'info': n}."""
    raise NotImplementedError


def main(argv=None):
    """TODO: argument handling, --format json, exit codes 0/1/2/3."""
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit(main())
