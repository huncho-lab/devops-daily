"""Unit tests for flagsvc.logic (criteria 1-4). Move to: skills/gcp-cloudrun/tests/test_logic.py.

TODO (6+ tests, no Flask / Firestore imports here):
- validate_flag: defaults filled, input not mutated, each invalid case in criterion 2 -> ValueError starting with the field
- bucket: the 3 exact values in criterion 3, and 0 <= bucket < 100
- evaluate: the 8 exact (enabled, reason) pairs in criterion 3
- rollout_report: the 5 flags x 200 users table in criterion 4, plus empty users
"""
