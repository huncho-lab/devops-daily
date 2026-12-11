# faultsink: Pub/Sub push → Cloud Run → Firestore

<!-- TODO: CI badge for gcp-pubsub.yml -->

## Architecture
<!-- TODO: Mermaid diagram: publisher → topic faults → push sub faults-push (OIDC) → Cloud Run faultsink → Firestore; dead-letter → faults-dlq -->

## Contracts
<!-- TODO: the event contract and the HTTP status table, in your own words -->

## Exactly once on an at-least-once system
<!-- TODO: why event_id and not messageId (use the fixture's 3 + 2 duplicates); what the transaction guarantees -->

## Why 400 for a poison message
<!-- TODO: what Pub/Sub does with 400 vs 200 vs 503, and why dead-lettering after max_delivery_attempts is the right place to stop -->

## IAM
<!-- TODO: table identity → role → scope → why (push SA, runtime SA, Pub/Sub service agent x2) -->

## AWS (day 17) vs GCP (today)
<!-- TODO: table: queue, trigger, ack/visibility, partial failures, retries + DLQ, idempotent write, IaC tests -->

## Results
<!-- TODO: links to green runs; smoke 4/4; e2e line; terraform test line -->

## How to run
<!-- TODO: local unit tests, emulator tests, container, e2e, terraform -->

## What I learned
<!-- TODO: 3 points -->
