"""faultsink pure logic. Standard library ONLY (criterion 1).

TODO: decode_envelope(env) -> dict
  - Checks in the order of the table in days/2026-12-11/TASK.md:
    envelope, data, event_id, machine_id, code, severity, ts.
  - Raise ValueError("<field>: <why>") on the first failure.
  - Return a NEW dict with exactly 6 keys: the 5 event fields + message_id.
  - Never mutate env.

TODO: fault_report(envelopes) -> dict
  - Keys: received, valid, duplicates, invalid, invalid_by_field, machines, fleet.
  - Duplicate = decodes fine and its event_id was already counted (first occurrence wins).
  - machines[<id>] = {events, info, warning, critical, last_ts}
  - fleet = {events, critical, critical_pct}; critical_pct rounded to 1 decimal, None with 0 events.
  - Order of the input must not matter; never mutate the input.
"""
