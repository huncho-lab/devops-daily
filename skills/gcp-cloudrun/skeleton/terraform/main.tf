# Move to: skills/gcp-cloudrun/terraform/main.tf. You write every line. Spec: criterion 12.
#
# TODO: google_project_service for run, firestore, artifactregistry, iam (for_each, disable_on_destroy = false)
# TODO: google_artifact_registry_repository  repository_id "flagsvc", format DOCKER, location var.region
# TODO: google_firestore_database            name "(default)", FIRESTORE_NATIVE, location_id var.region
# TODO: google_service_account               account_id "flagsvc-run" (the runtime identity)
# TODO: google_project_iam_member            that SA gets roles/datastore.user and NOTHING else
# TODO: google_cloud_run_v2_service "flagsvc": service_account, image var.image, container port 8080,
#       env FLAGS_BACKEND=firestore + GOOGLE_CLOUD_PROJECT, limits cpu "1" memory "512Mi",
#       scaling min 0 max 2, startup_probe + liveness_probe http_get /healthz, deletion_protection = false,
#       depends_on the APIs
# TODO: google_cloud_run_v2_service_iam_member roles/run.invoker for allUsers ONLY when var.public (count)
