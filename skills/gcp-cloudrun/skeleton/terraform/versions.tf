# Move to: skills/gcp-cloudrun/terraform/versions.tf. You write every line. Spec: criterion 12.
# TODO: terraform { required_version >= 1.6 ; required_providers google pinned with "~> <current major>.0" }
# TODO: provider "google" { project = var.project_id, region = var.region }
# No backend block (CI runs `terraform init -backend=false`).
