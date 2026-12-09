# MOVE TO: skills/aws-events/infra/lambda.tf  (criterion 10)
# TODO: data "archive_file" zipping "${path.module}/../src/fleet" (exclude __pycache__) to a path under .terraform-build/ (gitignored)
# TODO: aws_cloudwatch_log_group "/aws/lambda/<local.name>" with retention_in_days 14
# TODO: aws_lambda_function: function_name local.name, runtime python3.12, architectures ["arm64"],
#       handler "handler.handler", timeout var.lambda_timeout, memory_size 256, source_code_hash from the archive,
#       environment TABLE_NAME = the table name, role = the role from iam.tf, depends_on the log group
# TODO: aws_lambda_event_source_mapping: main queue -> function, batch_size 10,
#       maximum_batching_window_in_seconds 5, function_response_types ["ReportBatchItemFailures"],
#       scaling_config { maximum_concurrency = var.max_concurrency }
