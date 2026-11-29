# SKELETON: move to skills/aws-serverless/src/deployments/logic.py and replace every TODO with your own code.
# Pure Python only: NO boto3 / moto imports in this file (criterion 1). Stdlib you may want: re, math, datetime.
# The contract (fields, error format, stats definitions) is in days/2026-11-29/TASK.md.

# TODO imports

# TODO constants: allowed envs, allowed statuses, the service regex, the deployed_at format, allowed body keys


def validate_deployment(payload):
    """Return a clean record dict with keys service, version, env, status, deployed_at.

    - payload must be a dict with only the allowed keys, else raise ValueError("body: ...")
    - each invalid field raises ValueError("<field>: <reason>")
    - deployed_at is optional: default to the current UTC time as YYYY-MM-DDTHH:MM:SSZ
    - does NOT add id / sk (the handler does that)
    """
    # TODO
    raise NotImplementedError


def nearest_rank(values, q):
    """Nearest-rank percentile (q in 0..100) of a list of numbers; None for an empty list.
    Must not sort or modify the caller's list in place."""
    # TODO
    raise NotImplementedError


def compute_stats(items, env, date_from, date_to):
    """Stats for one service's records (items may be unsorted and may include other envs / dates).

    date_from / date_to are 'YYYY-MM-DD' strings, inclusive, compared against the UTC date of deployed_at.
    Return a dict with: total, success, failed, rolled_back, change_failure_rate (1 decimal),
    deploys_per_day (2 decimals), time_to_restore_min (int or None), last ({version, deployed_at} or None).
    Must not mutate `items`.
    """
    # TODO filter by env + window, sort by deployed_at (on a copy)
    # TODO counts and rates
    # TODO failure streaks -> durations in whole minutes -> nearest_rank(durations, 50)
    raise NotImplementedError
