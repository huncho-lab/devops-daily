# MOVE TO: skills/aws-events/infra/tests/ingest.tftest.hcl  (criterion 11)
# Runs with `terraform test` from infra/. No AWS account: every run uses the mock provider.
#
# TODO: mock_provider "aws" {}
# TODO: variables { env = "dev" }  (file-level defaults)
# TODO: 8+ run blocks. Use command = apply with the mock provider when an assert needs values that only
#       exist after "creation" (ARNs inside the policy); the mock creates nothing real.
#       Ideas (one assert or more each, every assert with a clear error_message):
#   - visibility timeout == 6 x lambda_timeout (default 10 -> 60, and a run with lambda_timeout = 20 -> 120)
#   - jsondecode(redrive_policy).maxReceiveCount == 3
#   - ESM: function_response_types == ["ReportBatchItemFailures"], batch_size 10, maximum_concurrency 5
#   - table: PAY_PER_REQUEST, PITR on; deletion protection false for dev and true in a run with env = "prod"
#   - log group retention 14
#   - policy: exactly the 8 actions of iam.tf, no Action "*" and no Resource "*"
#   - alarm threshold 0 on the DLQ's name
#   - expect_failures = [var.env] for env = "qa"; expect_failures = [var.lambda_timeout] for 0
