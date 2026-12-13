#!/usr/bin/env python3
"""CI health numbers from the GitHub REST 'list workflow runs' response (criteria 7, 8).
Move to scripts/ci_metrics.py.

Usage:  python3 scripts/ci_metrics.py <runs.json> [--format md|json]

Stdlib only. The metric definitions and the exact expected values for
fixtures/runs.json are in days/2026-12-13/TASK.md ("The metrics").
"""
# TODO: imports (json, sys, math, statistics, datetime ... stdlib only)


def metrics(data):
    """Accept the API object ({"workflow_runs": [...]}) or a plain list of runs.

    TODO: return a dict with exactly these keys:
      total, completed, in_progress, success, failure, cancelled, other,
      failure_rate_pct, duration_median_s, duration_p90_s, queue_median_s, reruns,
      recovered_streaks, mean_time_to_green_min, red_branches, by_branch
    TODO: same answer for shuffled input; don't mutate the input; [] -> zeros / None / [] / {}.
    """
    raise NotImplementedError


def to_markdown(m):
    """TODO: a Markdown table (metric | value) of the top-level numbers, plus one
    row per branch. Used for $GITHUB_STEP_SUMMARY."""
    raise NotImplementedError


def main(argv):
    """TODO: md (default) prints the table then the last line
    'ci-metrics: <completed> completed, failure rate <x>%' ('n/a' when None);
    json prints json.dumps(metrics, sort_keys=True). Bad usage / unreadable file -> exit 2."""
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))  # noqa: F821  (TODO: import sys)
