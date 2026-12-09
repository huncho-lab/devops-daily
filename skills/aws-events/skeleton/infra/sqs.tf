# MOVE TO: skills/aws-events/infra/sqs.tf  (criterion 10)
# TODO: aws_sqs_queue "dlq": name <local.name>-dlq, message_retention_seconds 14 days, sqs_managed_sse_enabled
# TODO: aws_sqs_queue "main": name <local.name>, visibility_timeout_seconds = 6 * var.lambda_timeout,
#       sqs_managed_sse_enabled, redrive_policy = jsonencode({ deadLetterTargetArn = ..., maxReceiveCount = 3 })
# TODO: aws_sqs_queue_redrive_allow_policy on the DLQ: only the main queue may use it (redrivePermission "byQueue")
