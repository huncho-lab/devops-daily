# Day log, 2026-12-11 (fill in yourself)

## First push (criterion 0: fill in these 3 lines, commit, push)
- Working from (browser / Codespaces / WSL / laptop): ______
- Time I have today: ______
- What I want from the daily tasks (keep as is / lighter tasks / pause until <date> / weekends only): ______

Errors (if any):

## Predictions (5 min, before you code)
- Which key catches all 5 duplicates in the fixture, `messageId` or `event_id`? Why does the other one miss some? ______
- A poison message gets 400 and `max_delivery_attempts` is 5. Roughly how long until it reaches `faults-dlq` with a 10 s..600 s retry policy? ______
- Which identity needs `roles/run.invoker`, and which one needs `roles/pubsub.publisher` on the DLQ topic? ______

## Checkpoints
- [ ] C1: decode_envelope + fault_report, 10+ tests green
- [ ] C2: app + Firestore emulator + container smoke green in CI
- [ ] C3: Pub/Sub emulator e2e, terraform test, README

## Time log
| Block | Start | End | Notes |
|---|---|---|---|
| C1 | | | |
| C2 | | | |
| C3 | | | |
