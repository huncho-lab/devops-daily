# MOVE TO: skills/aws-events/infra/variables.tf  (criterion 10)
# TODO: region   (string, default "eu-central-1")
# TODO: env      (string, no default; validation: only "dev" or "prod", error message names the allowed values)
# TODO: lambda_timeout  (number, default 10; validation 1..60)
# TODO: max_concurrency (number, default 5;  validation 2..1000 - why 2? see the ESM docs in the brief)
# TODO: a locals block with name = "fleet-ingest-${var.env}" used for every resource name
