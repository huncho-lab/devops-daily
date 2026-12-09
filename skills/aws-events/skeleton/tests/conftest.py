"""Shared pytest fixtures (criteria 5-9).

MOVE TO: skills/aws-events/tests/conftest.py
"""

# TODO: fixture `fixtures_dir` -> pathlib.Path of skills/aws-events/fixtures (no hard-coded absolute paths)
# TODO: fixture `messages` -> the 70 bodies from fixtures/messages.json
# TODO: fixture `aws` (autouse for the moto tests only, not test_logic.py):
#       set AWS_ACCESS_KEY_ID / AWS_SECRET_ACCESS_KEY to "testing", AWS_DEFAULT_REGION=eu-central-1,
#       TABLE_NAME=fleet-test, start moto's mock_aws, yield, stop it
# TODO: fixture `table` -> create the DynamoDB table inside the mock with THE SAME key schema as infra/dynamodb.tf
#       (pk HASH, sk RANGE, both S, PAY_PER_REQUEST)
# TODO: fixture `queues` -> main queue + DLQ, RedrivePolicy maxReceiveCount 3, return both URLs
# TODO: reset any cached boto3 resource in handler.py between tests (otherwise test 2 talks to test 1's mock)
