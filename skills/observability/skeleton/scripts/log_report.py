#!/usr/bin/env python3
# SKELETON: move to skills/observability/scripts/log_report.py and replace every TODO with your own code.
# Stdlib only (re, argparse, json, math, collections, sys). No pip installs.
# The contract (formats, definitions, exit codes) is in days/2026-11-28/TASK.md -> "Log format and definitions".

# TODO imports


# TODO LINE_RE: one compiled regex for a full nginx "combined" line + request_time (anchored with ^ and $).
#      Capture at least: client IP, HH and MM of the timestamp, method, path, status, request_time.


def parse_line(line):
    """Return a dict for a valid line (ip, minute "HH:MM", path, status int, ms int) or None if malformed."""
    # TODO
    raise NotImplementedError


def percentile(sorted_values, q):
    """Nearest-rank percentile of an ascending list (q in 0..100). Write it yourself; no statistics.quantiles."""
    # TODO
    raise NotImplementedError


def top_n(counter, n):
    """Return [(key, count), ...]: count descending, ties by key ascending."""
    # TODO
    raise NotImplementedError


def build_report(lines, top=3, slo=None):
    """Return one dict with everything the text and JSON outputs need (counts, status classes, error_rate,
    latency_ms, top_5xx_paths, top_ips, suspicious_ips, incident, slo-or-None). Must not crash on an empty list."""
    # TODO
    raise NotImplementedError


def format_text(report):
    """Return the text output: the exact lines shown in TASK.md, in that order."""
    # TODO
    raise NotImplementedError


def main(argv=None):
    # TODO argparse: positional logfile, --json, --top (int, default 3), --slo (float, optional)
    # TODO read the file; on error print a message to stderr and return 2 (nothing on stdout)
    # TODO build the report, print text or one JSON object
    # TODO return 1 if an SLO was given and it is BREACHED, else 0
    raise NotImplementedError


if __name__ == "__main__":
    # TODO exit with main()'s return code
    pass
