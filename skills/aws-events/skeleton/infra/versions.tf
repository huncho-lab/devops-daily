# MOVE TO: skills/aws-events/infra/versions.tf  (criterion 10)
# TODO: terraform { required_version ">= 1.9" ; required_providers aws (hashicorp/aws "~> 6.0") and archive ("~> 2.7") }
# TODO: NO backend block (state stays local; you never apply in CI)
# TODO: provider "aws" { region = var.region ; default_tags { tags = { project = "fleet-ingest", env = var.env, managed_by = "terraform" } } }
# TODO: run `terraform init -backend=false` once and COMMIT .terraform.lock.hcl (not .terraform/)
