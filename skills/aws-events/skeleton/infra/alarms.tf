# MOVE TO: skills/aws-events/infra/alarms.tf  (criterion 10)
# TODO: aws_cloudwatch_metric_alarm "<local.name>-dlq-not-empty": namespace AWS/SQS,
#       metric ApproximateNumberOfMessagesVisible, dimension QueueName = the DLQ name, statistic Maximum,
#       period 60, evaluation_periods 1, comparison GreaterThanThreshold, threshold 0,
#       treat_missing_data "notBreaching", alarm_description that points to RUNBOOK.md
