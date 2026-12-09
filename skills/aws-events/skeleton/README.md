<!-- MOVE TO: skills/aws-events/README.md  (criterion 14). Replace every TODO; delete these comments. -->
# fleet-ingest: SQS → Lambda → DynamoDB, idempotent, with a DLQ you can drain

<!-- TODO: CI badge for .github/workflows/aws-events.yml on task/2026-12-09 -->

## Architecture
<!-- TODO: Mermaid diagram: producer -> SQS main (visibility 60s) -> ESM (batch 10, window 5s, max concurrency 5)
     -> Lambda -> DynamoDB (marker + totals, one transaction); main -> DLQ after 3 receives -> alarm -> you -->

## Message contract
<!-- TODO: the 5 fields with rules, 2 example bodies (one valid, one invalid + its error) -->

## Design decisions
<!-- TODO: idempotency: why SQS standard delivers at least once, why the marker + ADD must be ONE transaction
     (what goes wrong with two separate writes if the Lambda dies between them) -->
<!-- TODO: partial batch response: what happens to the 9 good messages without ReportBatchItemFailures -->
<!-- TODO: visibility timeout = 6 x function timeout: what breaks if it's shorter -->
<!-- TODO: poison messages vs transient errors; why invalid bodies still go to the DLQ in this design, and one
     alternative (and its trade-off) -->

## IAM: every action and why
<!-- TODO: table action | resource | why it's needed (8 rows), plus one sentence on TransactWriteItems -->

## Drills (numbers from CI)
<!-- TODO: table: drill | DLQ after | markers | totals match | run link (poison, outage + redrive) -->

## Day 7 (SAM) vs today (Terraform)
<!-- TODO: 3-5 sentences: what each made easy/hard, how you tested each without AWS, which you'd pick and when -->

## Cost
<!-- TODO: 100,000 messages/day, batch 10: SQS requests, Lambda invocations x duration x 256 MB on arm64,
     DynamoDB write units (a transaction costs 2x per item!), CloudWatch alarm. Show the arithmetic, cite
     the pricing pages, say what's inside the free tier -->

## How to run
<!-- TODO: venv + pytest; terraform init/validate/test; what you'd add to deploy for real -->

## What I learned
<!-- TODO: 3 bullets in your own words -->
