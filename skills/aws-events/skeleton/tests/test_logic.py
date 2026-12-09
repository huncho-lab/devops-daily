"""Pure logic tests (criteria 1-4). Must not import boto3 or moto.

MOVE TO: skills/aws-events/tests/test_logic.py
"""

# TODO: parametrized test: each of the 11 invalid fixture bodies -> ValueError whose message starts with the
#       expected "<field>:" (table "The 11 invalid bodies" in the brief)
# TODO: boundary tests from criterion 2 (hours 24 ok, 24.1 not; fault 0 / 2.5 not; 2026-02-30 not; ...)
# TODO: valid body -> new dict, equal fields, not the same object as anything you passed in
# TODO: fleet_report(messages) == the exact numbers of criterion 3 (assert the whole dict, not 2 keys)
# TODO: shuffled copy -> same report; input list unchanged afterwards; [] -> zeros; hours 0 -> fuel_per_hour None
