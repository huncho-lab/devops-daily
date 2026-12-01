"""Pure flag logic: no Flask, no Firestore, no network. Spec: "The flag contract" in days/2026-12-01/TASK.md.

Move to: skills/gcp-cloudrun/src/flagsvc/logic.py (then delete this skeleton). You write every line.
Standard library only (hashlib, re). Graded by criteria 1-4.
"""

# TODO: imports and constants (allowed keys, required keys, the key regex, the country regex,
#       MAX_LIST = 50, the 5 reason strings in report order: disabled, denied, allowed, country, rollout)


def validate_flag(body):
    """TODO: return a NEW normalised dict (defaults filled in) or raise ValueError("<field>: <why>").

    Field names: key, enabled, rollout, allow, deny, countries, description; "body" for the whole object.
    Careful: in Python, True is an int. rollout=True must be rejected.
    Must not mutate `body`.
    """
    raise NotImplementedError


def bucket(flag_key, user_id):
    """TODO: deterministic 0..99 bucket = first 8 hex chars of sha256("<flag_key>:<user_id>") as int, mod 100."""
    raise NotImplementedError


def evaluate(flag, user):
    """TODO: return (enabled: bool, reason: str) following the 5-step order in the brief.

    `flag` is a validated flag dict; `user` is {"id": str, "country": optional str}.
    """
    raise NotImplementedError


def rollout_report(flag, users):
    """TODO: evaluate `flag` for every user and return
    {"flag", "total", "on", "off", "on_pct" (1 decimal), "by_reason" (all 5 reasons, zeros included)}.
    Empty `users` -> total 0, on_pct 0.0 (no ZeroDivisionError).
    """
    raise NotImplementedError
