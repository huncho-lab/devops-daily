"""Lambda handler: SQS batch -> DynamoDB, with partial batch responses (criteria 5-7).

MOVE TO: skills/aws-events/src/fleet/handler.py
Lambda handler string in Terraform will be "handler.handler" (the zip root is src/fleet/).
Importing logic: the zip root is src/fleet/, so inside Lambda `import logic` works; make the same import
work under pytest too (pytest.ini pythonpath) and say in the README which one you chose and why.
"""

# TODO: module-level imports only (json, logging, os, decimal, boto3, botocore.exceptions, logic).
# TODO: DO NOT create the boto3 resource/client at import time (moto must be started first in tests):
#       write a small cached helper that builds it on first use and reads the table name ONLY from TABLE_NAME.


def write_event(record):
    """Store ONE parsed record atomically. Return "processed" or "duplicate".

    TODO: one TransactWriteItems call with exactly two actions:
          1. Put  pk="EVT#<event_id>", sk="EVT"  (+ machine_id, kind, ts, value) with
             ConditionExpression attribute_not_exists(pk)            -> the idempotency marker
          2. Update pk="MACHINE#<machine_id>", sk="TOTALS" with ADD on hours / fuel / faults / events
    TODO: if the transaction is cancelled because the condition on the marker failed -> return "duplicate"
          (look at the CancellationReasons in the error response); any other error -> re-raise
    TODO: numbers go to DynamoDB as Decimal, never float
    """
    raise NotImplementedError


def handler(event, context):
    """SQS event -> {"batchItemFailures": [{"itemIdentifier": <messageId>}, ...]}.

    TODO: for every record: parse_message(body) -> write_event(...); a record whose parse or write raises
          goes into batchItemFailures (record order kept); the handler itself never raises
    TODO: duplicates are NOT failures
    TODO: log exactly ONE summary line per invocation, a JSON object with the keys from criterion 6
    TODO: 0 records -> {"batchItemFailures": []}
    """
    raise NotImplementedError
