"""Pure logic for the fleet telemetry ingest (criteria 1-4).

MOVE TO: skills/aws-events/src/fleet/logic.py
Rules: standard library only (json, re, datetime, decimal are enough). No boto3, no I/O, no globals that change.
The message contract and the expected numbers are in days/2026-12-09/TASK.md.
"""


def parse_message(body):
    """Validate ONE raw SQS message body (a str) and return a NEW dict with the 5 fields.

    TODO: json.loads the body          -> ValueError("body: ...") if it isn't JSON or isn't a JSON object
    TODO: unknown key                  -> ValueError("body: unknown key <name>")
    TODO: missing key                  -> ValueError("<field>: required")      (check fields in contract order)
    TODO: event_id, machine_id, kind, ts, value rules from the contract table, first failing field wins,
          message always starts with "<field>:"
    TODO: remember bool is a subclass of int in Python (True must be rejected)
    """
    raise NotImplementedError


def fleet_report(bodies):
    """Summarise a list of raw bodies exactly like the brief's 'fleet_report contract'.

    TODO: count received / valid (unique) / duplicates (same event_id seen before) / invalid,
          invalid_by_field = {field: count} using the prefix before ':' of the ValueError message
    TODO: per machine (keys sorted): hours, fuel (sum, rounded to 1 decimal), faults (count),
          fuel_per_hour (fuel / hours rounded to 2 decimals, None when hours is 0), last_ts (max ts)
    TODO: fleet: hours, fuel, faults, fuel_per_hour over all machines
    TODO: sum with decimal.Decimal(str(value)) so 0.1 + 0.2 problems never reach your rounding
    TODO: never mutate the input list
    """
    raise NotImplementedError
