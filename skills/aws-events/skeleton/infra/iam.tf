# MOVE TO: skills/aws-events/infra/iam.tf  (criterion 10)
# TODO: aws_iam_role with a trust policy for lambda.amazonaws.com (sts:AssumeRole)
# TODO: aws_iam_role_policy (inline) written with jsonencode() - NOT data "aws_iam_policy_document":
#       under mock_provider that data source returns a fake string and your terraform test can't read it.
#       Exactly these actions, each on ONE specific ARN (no "*" anywhere in Action or Resource):
#         sqs:ReceiveMessage, sqs:DeleteMessage, sqs:GetQueueAttributes            -> main queue ARN
#         dynamodb:PutItem, dynamodb:UpdateItem, dynamodb:ConditionCheckItem         -> table ARN
#         logs:CreateLogStream, logs:PutLogEvents                                    -> "<log group arn>:*"
#       (why no dynamodb:TransactWriteItems action? read the DynamoDB docs on transactions + IAM; README table)
# NOTE: the log stream ARN ends in ":*" - that is a resource suffix, not a wildcard action; keep it, and make
#       your terraform test's "no *" check look at Action and at Resource values that are exactly "*".
