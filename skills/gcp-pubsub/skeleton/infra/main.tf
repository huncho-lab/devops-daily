# TODO (criterion 7):
#   - data google_project (for the project number)
#   - topics faults + faults-dlq, pull subscription on faults-dlq (7 days retention)
#   - push subscription faults-push: endpoint "<cloud run uri>/pubsub/push", oidc_token (push SA),
#     ack deadline 30 s, retry_policy 10s..600s, dead_letter_policy -> faults-dlq
#   - service accounts: push SA, runtime SA
#   - google_cloud_run_v2_service faultsink: runtime SA, STORE_BACKEND=firestore, max 5 instances,
#     deletion_protection only in prod
#   - IAM: run.invoker for the push SA on the service only; datastore.user for the runtime SA;
#     Pub/Sub service agent: publisher on faults-dlq, subscriber on faults-push
#   - labels env + service everywhere it is supported; no allUsers / allAuthenticatedUsers
