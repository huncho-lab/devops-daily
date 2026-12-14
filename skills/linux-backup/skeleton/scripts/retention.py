#!/usr/bin/env python3
"""retention.py: which backups to keep and which to delete (GFS policy).

Skeleton: TODOs only. You write the code. Standard library only.
Rules, output format and the expected answers for fixtures/backups.txt are in
days/2026-12-14/TASK.md ("The retention rules").

Usage:
  python3 scripts/retention.py [--last N] [--daily N] [--weekly N] [--monthly N] < names.txt
"""

# TODO: imports (re, sys, argparse, datetime ... nothing outside the standard library)

# TODO: NAME_RE for exactly  inventory-YYYYmmddTHHMMSSZ.tar.zst


def parse_name(name):
    """TODO: return a datetime (UTC, naive is fine) for a valid backup name, else None.
    A name that matches the pattern but is not a real time (20261131, hour 25) is invalid too."""
    raise NotImplementedError


def plan(lines, last=3, daily=7, weekly=4, monthly=6):
    """TODO: return {"keep": [...], "delete": [...], "ignored": [...]}.
    keep/delete: valid names, newest first, no duplicates. ignored: stripped lines in input order.
    Must not modify `lines`. Raise ValueError if every rule is 0 or a value is negative."""
    raise NotImplementedError


def main(argv=None):
    """TODO: parse flags, read stdin, print 'keep <name>' / 'delete <name>' / 'ignored <line>'
    lines, then the summary line 'retention: keep K, delete D, ignored I'. Return 0.
    Bad flags or ValueError -> 'retention: error: <why>' on stderr, return 2."""
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit(main())
