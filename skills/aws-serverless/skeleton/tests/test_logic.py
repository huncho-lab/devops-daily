# SKELETON: move to skills/aws-serverless/tests/test_logic.py and replace every TODO with your own tests.
# Pure logic only: no boto3 / moto here. Expected numbers are in days/2026-11-29/TASK.md criteria 2-4.

# TODO imports


# TODO test: a valid body without deployed_at gets the current UTC time in YYYY-MM-DDTHH:MM:SSZ form

# TODO parametrized test: each invalid body from criterion 2 raises ValueError whose message starts with the field

# TODO test: checkout / prod window (2026-11-16..2026-11-27) gives exactly the criterion-3 numbers

# TODO test: checkout / staging -> change_failure_rate 30.0, time_to_restore_min 257

# TODO test: catalog / prod -> total 6, failed 1, time_to_restore_min None

# TODO test: unknown service -> zeros and None

# TODO test: shuffled input gives the same result, and the input list is not mutated

# TODO test: nearest_rank on a small list you work out by hand (and an empty list)
