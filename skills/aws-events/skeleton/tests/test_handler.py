"""Handler tests under moto (criteria 5-7).

MOVE TO: skills/aws-events/tests/test_handler.py
"""

# TODO: load fixtures/events/sqs-batch.json; run handler on an empty table; assert batchItemFailures is EXACTLY
#       the 3 messageIds ending in 03, 07, 09 (in that order)
# TODO: assert the 6 EVT# markers and the 3 totals items (pk MACHINE#<id>, sk TOTALS) with the numbers in criterion 5
# TODO: run the same event again -> same failures, totals unchanged (idempotency), summary line numbers change
# TODO: capture the ONE summary log line (caplog or capsys) and json.loads it
# TODO: transient error: make write_event raise a botocore ClientError with code
#       ProvisionedThroughputExceededException for event_id evt-b00740dd only (monkeypatch a wrapper);
#       that record (…05) joins the failures, nothing else changes
# TODO: {"Records": []} -> {"batchItemFailures": []}
