"""Queue drills under moto: poison messages and an outage + redrive (criteria 8-9).

MOVE TO: skills/aws-events/tests/test_drill.py
"""

# TODO: write a tiny drain(queue_url) helper that pretends to be Lambda's event source mapping:
#       receive up to 10 -> build an SQS-shaped event (Records with messageId, receiptHandle, body, attributes)
#       -> handler() -> delete the successes -> change_message_visibility(0) for the failures
#       -> repeat until a few receives in a row return nothing (keep a hard iteration limit so it can't hang)
# TODO: drill 1 (poison): send all 70 bodies, drain -> DLQ has exactly the 11 invalid bodies,
#       main queue empty, 53 EVT# markers, totals == criterion 3 per machine
# TODO: drill 2 (outage + redrive): DynamoDB "down" (every write_event raises ProvisionedThroughputExceeded)
#       -> drain -> DLQ 70, table empty; then redrive.main(["--from", dlq, "--to", main, "--dry-run"]) -> 70,
#       nothing moved; redrive.main([...]) -> moved 70; DynamoDB back; drain -> totals == criterion 3, DLQ 11
# TODO: print one line per drill, e.g. "drill poison: dlq=11 markers=53" so CI can grep it for the summary
