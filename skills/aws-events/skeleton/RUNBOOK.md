<!-- MOVE TO: skills/aws-events/RUNBOOK.md  (criterion 14) -->
# Runbook: fleet-ingest DLQ not empty

<!-- TODO: what the alarm means (one paragraph: which alarm, which queue, what a message there means) -->

## 1. Look before you touch
<!-- TODO: 2 aws CLI commands: how many messages, and peek at a few bodies WITHOUT deleting them -->

## 2. Decide: bad data or bad day?
<!-- TODO: how to tell a poison message (invalid body -> will fail again) from a transient failure
     (throttling, outage -> will succeed after redrive); which Lambda log line tells you -->

## 3. Fix the cause first
<!-- TODO: 2-3 bullets -->

## 4. Redrive
<!-- TODO: tools/redrive.py --dry-run first, then the real run; why send-then-delete (one sentence);
     what happens to poison messages (they come back to the DLQ, that's expected) -->

## 5. Verify and close
<!-- TODO: what numbers prove you're done (DLQ count, totals, the Lambda summary log line) -->
