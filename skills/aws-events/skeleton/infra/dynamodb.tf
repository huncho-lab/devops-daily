# MOVE TO: skills/aws-events/infra/dynamodb.tf  (criterion 10)
# TODO: aws_dynamodb_table "fleet": PAY_PER_REQUEST, hash_key "pk", range_key "sk" (both type S),
#       point_in_time_recovery enabled, server_side_encryption enabled,
#       deletion_protection_enabled = true only when var.env == "prod"
#       (same key schema as tests/conftest.py!)
