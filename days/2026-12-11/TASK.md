# GCP level 2: a Pub/Sub push pipeline into Cloud Run + Firestore, with dead-lettering, tested on the emulators

- **Date:** 2026-12-11 (Friday)
- **Track:** Skills track, day 19 (topic: **GCP equivalent of an AWS task**: the GCP twin of day 17's SQS → Lambda → DynamoDB)
- **Estimated time:** ~5 hours: first push 10 min, setup 20 min, C1 80 min, C2 100 min, C3 90 min
- **Branch:** `task/2026-12-11`
- **Work folder:** `skills/gcp-pubsub/` (the GitHub Actions workflow goes to `.github/workflows/gcp-pubsub.yml`)

Same short format as yesterday: 10 criteria. **If you only have 2 hours, do the first push and C1** (pure Python, no cloud, no Docker). That is a complete, reviewable result.

## Goal

Tractors send fault events (engine code, severity) to a **Pub/Sub topic**. A **push subscription** delivers each message as an HTTP POST to **faultsink**, a small Flask service on **Cloud Run**. faultsink validates the message, stores it **exactly once** in **Firestore** (one transaction: an idempotency marker + per-machine counters), and answers with an HTTP status that tells Pub/Sub what to do next: ack, or retry and eventually **dead-letter**. You test all of it offline: unit tests, the official Firestore and Pub/Sub **emulators** in GitHub Actions, and the infrastructure in Terraform with `terraform test` and a mock provider.

No GCP account, card or token. The browser is enough; a Codespace is faster.

## Why it matters for DevOps jobs

The AGCO posting says **AWS/GCP**. Day 17 (9 Dec) did this pattern on AWS. Today you can answer the same interview questions for GCP, and the comparison itself:

- "Pub/Sub is at-least-once. How do you avoid double counting?" (dedupe on *your* event id, not on Pub/Sub's `messageId`: the fixture shows why)
- "Push or pull, and how does Pub/Sub know your service processed a message?" (the HTTP status is the ack)
- "A message can never be processed. What happens?" (retry policy → `max_delivery_attempts` → dead-letter topic, and the IAM grant almost everyone forgets)
- "How does Pub/Sub authenticate to a private Cloud Run service?" (OIDC token from a push service account + `roles/run.invoker`, no `allUsers`)
- "SQS vs Pub/Sub?" (visibility timeout vs ack deadline, partial batch response vs per-message status, `maxReceiveCount` vs `max_delivery_attempts`)

You don't need day 17's code.

## What you are given (don't edit)

`skills/gcp-pubsub/fixtures/envelopes.json`: 42 Pub/Sub **push envelopes**, exactly what Cloud Run receives, in delivery order. sha256 `0c9af598d101bda5c47b13ae1d8543dce7193730173b05b59943b8342abef702`.

```json
{
  "message": {
    "attributes": {"source": "telematics-gw"},
    "data": "<base64 of the event JSON>",
    "messageId": "1000000000012345",
    "publishTime": "2026-12-10T06:12:40.123Z"
  },
  "subscription": "projects/agco-fleet-dev/subscriptions/faults-push"
}
```

(Real envelopes also carry `message_id` / `publish_time` copies; ignore them.) The 42 hold 28 distinct valid events, 5 duplicates and 9 invalid messages. Of the duplicates, 3 are **redeliveries** (same `messageId`) and 2 are **publisher retries** (new `messageId`, same `event_id`).

Files in `skeleton/` hold only TODO comments. You write all the Python, Dockerfile, Bash, Terraform, YAML and docs.

## The event contract (`src/faultsink/logic.py`, standard library only)

`decode_envelope(env)` returns a **new** dict with exactly 6 keys (the 5 event fields + `message_id`) or raises `ValueError` whose message starts with `<field>:`. Checks in this order; the first failure wins:

| Field | Rule |
|---|---|
| `envelope` | `env` is a dict with a dict `message` that has a non-empty string `data` and a non-empty string `messageId` |
| `data` | strict base64 (`validate=True`) of UTF-8 JSON that is an object with **exactly** the keys `event_id, machine_id, code, severity, ts` |
| `event_id` | string matching `^evt-[0-9a-f]{8}$` |
| `machine_id` | string matching `^[A-Z]{2}-[0-9]{4}$` |
| `code` | an `int` from 1 to 9999. `True` is not allowed (in Python `bool` is a subclass of `int`); `12.0` is an error |
| `severity` | exactly `info`, `warning` or `critical` (lower case) |
| `ts` | `YYYY-MM-DDTHH:MM:SSZ`, and a real date (`2026-02-30T10:00:00Z` is an error) |

`fault_report(envelopes)` returns `{"received", "valid", "duplicates", "invalid", "invalid_by_field", "machines", "fleet"}`:

- An envelope is a **duplicate** when it decodes fine and its `event_id` was already counted. The first occurrence counts.
- `invalid_by_field` counts invalid envelopes by error prefix.
- `machines[<id>]` = `{"events", "info", "warning", "critical", "last_ts"}` over distinct valid events (`last_ts` = latest `ts`).
- `fleet` = `{"events", "critical", "critical_pct"}`; `critical_pct` is rounded to 1 decimal, `None` when there are no events.

## The HTTP contract (`src/faultsink/app.py`, `create_app(repo=None)`)

| Request | Status | Body |
|---|---|---|
| `POST /pubsub/push`, valid, new `event_id` | 200 | `{"status": "stored", "event_id": ...}` |
| `POST /pubsub/push`, valid, `event_id` already stored | 200 | `{"status": "duplicate", "event_id": ...}` |
| `POST /pubsub/push`, body not JSON or `decode_envelope` fails | 400 | `{"error": "<field>: ..."}` |
| `POST /pubsub/push`, the store raises `StoreUnavailable` | 503 | `{"error": "store: unavailable"}` |
| `GET /healthz` | 200 | `{"status": "ok", "backend": "memory"}` (or `"firestore"`) |
| `GET /machines/<id>` | 200 / 404 | the machine's 5 counters + `machine_id` / `{"error": "machine_id: not found"}` |

- Storage sits behind one interface, `store(event) -> "stored" | "duplicate"` and `machine(id) -> dict | None`, with `InMemoryRepo` and `FirestoreRepo` (collections `events/<event_id>` and `machines/<machine_id>`). `STORE_BACKEND=memory|firestore` chooses.
- Every push request writes **one JSON log line** to stdout: `{"severity", "message": "push", "status", "event_id", "message_id", "subscription"}`, with severity `INFO` for 200, `WARNING` for 400, `ERROR` for 503. Cloud Logging reads `severity` from such lines.
- Pub/Sub treats 102, 200, 201, 202 and 204 as an ack and anything else as a nack, so 400 and 503 both mean "retry". The README asks you to explain why that is still right for poison messages here.

## First push (10 min, no code): criterion 0

On GitHub, switch to `task/2026-12-11`, open `days/2026-12-11/NOTES.md`, click the pencil, fill in the 3 top lines and commit to that branch. If something fails, paste the error in Agent Hub; that counts.

## Setup (20 min)

1. Read the table above and decode two envelopes by hand: `python3 -c "import base64,json,sys; e=json.load(open('skills/gcp-pubsub/fixtures/envelopes.json'))[0]; print(base64.b64decode(e['message']['data']))"`.
2. Move the files out of `skeleton/` to the same paths in `skills/gcp-pubsub/`, and `skeleton/gcp-pubsub.yml` to `.github/workflows/`. Delete `skeleton/`. Add a `.gitignore` (`.venv/`, `__pycache__/`, `.coverage`, `.terraform/`, `*.tfstate*`).
3. `python3 -m venv .venv && . .venv/bin/activate`, then install your pinned `requirements-dev.txt`.

## Plan

### C1, pass line (80 min): the contract in pure Python
1. (35 min) `decode_envelope` + tests, one test per table row, then the edge cases of criterion 1.
2. (30 min) `fault_report` + tests against the real fixture.
3. (15 min) Push, even before CI exists.

### C2 (100 min): the service, Firestore, the container, CI
4. (30 min) `app.py` + `InMemoryRepo`, Flask test client tests over all 42 envelopes.
5. (30 min) `FirestoreRepo` with a transaction, tests against the Firestore emulator.
6. (40 min) Dockerfile, `smoke.sh`, the workflow. Push until green.

### C3 (90 min): Pub/Sub for real (emulator), Terraform, docs
7. (35 min) `e2e/compose.yaml` + `e2e/publish.py`: topic → push subscription → your container → Firestore.
8. (35 min) Terraform + `terraform test`.
9. (20 min) README.

## Acceptance criteria (graded by the evening review)

Paths are relative to `skills/gcp-pubsub/`. FIX = `fixtures/envelopes.json`. "In CI" means the latest run of `gcp-pubsub.yml` on `task/2026-12-11`.

**First push**
- [ ] 0. `days/2026-12-11/NOTES.md` has the 3 top lines filled in (or an error pasted in Agent Hub), committed by you and pushed.

**C1, pass line**
- [ ] 1. `logic.py` imports only the standard library. `decode_envelope` rejects the 9 invalid FIX envelopes with the right prefixes (envelope ×2, data ×2, event_id, machine_id, code, severity, ts), also rejects code `0`, `10000`, `12.0` and ts `2026-12-10T10:00:00+01:00` and `2026-12-10 10:00:00Z`, accepts code `1` and `9999`, returns a new dict with exactly 6 keys and does not mutate its input. `requirements-dev.txt` pins every package with `==`, `pytest.ini` sets `pythonpath` and `testpaths`, and `tests/test_logic.py` has 10+ tests that pass without Flask or any Google library installed.
- [ ] 2. `fault_report(FIX)` returns exactly: received 42, valid 28, duplicates 5, invalid 9, invalid_by_field `{code 1, data 2, envelope 2, event_id 1, machine_id 1, severity 1, ts 1}`; CH-5518 `{8, 6, 2, 0, 2026-12-10T14:49:55Z}`, FT-0942 `{6, 4, 2, 0, 2026-12-10T13:33:26Z}`, MF-7720 `{7, 3, 2, 2, 2026-12-10T15:04:08Z}`, VT-3105 `{7, 1, 2, 4, 2026-12-10T14:44:19Z}` (events, info, warning, critical, last_ts); fleet `{28, 6, 21.4}`. A shuffled FIX gives the same report, FIX is not mutated, and `[]` gives zeros, `{}` for both dicts and `critical_pct` `None`.

**C2, the service on the emulator**
- [ ] 3. With `InMemoryRepo`, posting the 42 FIX envelopes in order gives 28 × 200 `stored`, 5 × 200 `duplicate` and 9 × 400. Then `GET /machines/VT-3105` returns the criterion 2 numbers, an unknown id gives 404, and a repo that raises `StoreUnavailable` gives 503 with nothing stored. Each push writes one JSON log line with the right severity (tested with `capsys` or `caplog`).
- [ ] 4. `FirestoreRepo.store` uses **one** Firestore transaction (read marker → create marker + update the machine with `firestore.Increment`), with no read-modify-write of counters in Python. In CI, against the Firestore emulator: FIX through the app → 28 stored; FIX a second time → 0 stored and 33 duplicates; `events` has 28 documents, `machines` has 4 with the criterion 2 numbers. `pytest --cov=src --cov-fail-under=85` passes with 20+ tests in total.
- [ ] 5. `Dockerfile`: `python:3.12.<patch>-slim`, runs as uid 10001, listens on `$PORT` with gunicorn, HEALTHCHECK without curl. `scripts/smoke.sh <base-url>` (100755, shellcheck clean): exit 2 without an argument; 4 checks (healthz, stored, duplicate, invalid_400), all always run; last line `smoke: n/4 passed`; exit 0 only at 4/4. Workflow: push to `task/**` with a paths filter + `workflow_dispatch`, `permissions: contents: read`, concurrency per ref, `ubuntu-24.04`, `timeout-minutes` ≤ 15 per job, every `uses:` pinned to a full SHA with a version comment, pip cache. In CI the container runs with `PORT=9090`, `docker exec … id -u` prints 10001, and smoke prints `smoke: 4/4 passed`.

**C3, Pub/Sub end to end, Terraform, docs**
- [ ] 6. `e2e/compose.yaml` runs the Pub/Sub emulator, the Firestore emulator and your image (`STORE_BACKEND=firestore`) with health checks. `e2e/publish.py` (google-cloud-pubsub, `PUBSUB_EMULATOR_HOST`) creates topic `faults` and a **push** subscription `faults-push` to `http://app:<port>/pubsub/push`, publishes the decoded `data` of the 33 non-invalid FIX envelopes in file order (attribute `source`), polls Firestore for up to 60 s and ends with `e2e: published 33, stored 28, duplicates 5`, exit 0 only when the machine totals equal criterion 2. In CI its own job runs it, with `if: always()` logs of all 3 containers and `down -v`. (If the emulator refuses push to your container, paste the exact error in the README with a docs link, switch to a pull subscriber that posts envelopes to the app, and say so. The reviewer accepts that.)
- [ ] 7. `infra/`: `required_version >= 1.9`, the google provider pinned with `~>` and `.terraform.lock.hcl` committed, no backend. Variables `project_id`, `region` (default `europe-west3`), `env` (`dev`|`prod`, validated), `image` (must contain `@sha256:`, validated), `max_delivery_attempts` (5..100, default 5, validated). Resources: topic `faults`; DLQ topic `faults-dlq` + a pull subscription on it (7 days retention); push subscription `faults-push` (endpoint = Cloud Run URI + `/pubsub/push`, `oidc_token` with a dedicated push service account, ack deadline 30 s, retry policy 10 s..600 s, `dead_letter_policy` to `faults-dlq`); Cloud Run v2 service `faultsink` with its own runtime service account, `STORE_BACKEND=firestore`, max 5 instances, `deletion_protection` only in prod; `roles/run.invoker` for the push SA **on the service only**; `roles/datastore.user` for the runtime SA; the Pub/Sub **service agent** (`service-<project number>@gcp-sa-pubsub.iam.gserviceaccount.com`) gets `roles/pubsub.publisher` on `faults-dlq` and `roles/pubsub.subscriber` on `faults-push`; no `allUsers` or `allAuthenticatedUsers` anywhere; labels `env` + `service`; 4 outputs.
- [ ] 8. `infra/tests/faultsink.tftest.hcl` with `mock_provider "google"` has 6+ runs, including: endpoint ends with `/pubsub/push` and uses the push SA; `max_delivery_attempts` 5 by default and 10 when set; both service-agent bindings use the project number; no member contains `allUsers`; `deletion_protection` false in dev and true in prod; `expect_failures` for env `qa`, an image without a digest and `max_delivery_attempts = 4`. In CI: `terraform fmt -check`, `init -backend=false`, `validate`, a pinned tflint with the google ruleset (0 issues) and `terraform test` printing `Success! N passed, 0 failed.` with an exact Terraform version.
- [ ] 9. `README.md` has every section from the skeleton filled in, in your own words, including the AWS-vs-GCP table (day 17 ↔ today) and the "why 400 for a poison message" paragraph. `skeleton/` is gone, FIX is unchanged (sha256 above), no `.venv`, `__pycache__`, `.terraform/` or state committed, no secrets, and the branch has 3 or more commits of your own.

## Hints

| Problem | Where to look |
|---|---|
| `b64decode` accepts garbage | Pass `validate=True`; catch `binascii.Error` (a subclass of `ValueError`) and `UnicodeDecodeError`. |
| `True` passes your `code` check | `isinstance(True, int)` is `True`. Compare `type(x) is int`. |
| `strptime` accepts `2026-12-10T10:00:00+01:00` or a space | Check the shape with a regex first, then let `strptime` check the date. |
| Duplicates: `messageId` or `event_id`? | Count both kinds in the fixture. Which key catches all 5? Which one does a publisher retry change? |
| Testing the app without Firestore | `create_app(repo=InMemoryRepo())` + `app.test_client()`. A fake repo whose `store` raises gives you the 503 test. |
| Firestore transaction in Python | `@firestore.transactional` decorates a function that receives the transaction; read with `ref.get(transaction=t)`, write with `t.create` / `t.set(..., merge=True)`. Reads before writes. |
| Tests try to reach real Google | Set `FIRESTORE_EMULATOR_HOST` and a fake project id (`demo-faultsink`) before creating the client. Skip the emulator tests when the variable is missing, so C1 still runs locally. |
| Starting the emulators in Actions | Image `gcr.io/google.com/cloudsdktool/google-cloud-cli:emulators`; `gcloud emulators firestore start --host-port=0.0.0.0:8080` and `gcloud beta emulators pubsub start --project=demo-faultsink --host-port=0.0.0.0:8085`. Wait for the port in a loop, not `sleep 30`. |
| `$PORT` in a Dockerfile `CMD` | Exec form doesn't expand variables. Either a tiny shell form or gunicorn's own config reading `PORT`. Explain your choice. |
| Push subscription in the emulator can't reach the app | The emulator resolves `app` through the Compose network, not `localhost`. |
| `terraform test` fails on unknown values | Use `command = apply` with the mock provider so computed attributes get mock values. A data source needs `mock_data "google_project" { defaults = { number = "123456789012" } }`. |
| DLQ "works" in Terraform but messages never arrive | That's the service-agent IAM in criterion 7. Read "Grant forwarding permissions" in the dead-letter docs. |

The fixture numbers were checked with a scratch implementation before this was pushed; that implementation is not in the repo. The emulator push and the Terraform parts have no reference run, so if the contract seems impossible somewhere, say so in Agent Hub.

## Stretch goals (not graded)

- Message ordering: an ordering key per `machine_id`, and what that does to throughput.
- A `/pubsub/push` check that verifies the OIDC token (`google.oauth2.id_token.verify_oauth2_token`) when `VERIFY_OIDC=1`.
- Deploy for real in the free tier with your own project, and post the Cloud Logging screenshot of your structured log lines.

## Resources (official docs)

- Push subscriptions (envelope format, ack status codes): https://cloud.google.com/pubsub/docs/push
- Authentication for push (OIDC): https://cloud.google.com/pubsub/docs/authenticate-push-subscriptions
- Dead-letter topics, incl. forwarding permissions: https://cloud.google.com/pubsub/docs/handling-failures
- Exactly-once and duplicates: https://cloud.google.com/pubsub/docs/exactly-once-delivery
- Pub/Sub emulator: https://cloud.google.com/pubsub/docs/emulator
- Firestore emulator: https://cloud.google.com/firestore/docs/emulator
- Firestore transactions: https://cloud.google.com/firestore/docs/manage-data/transactions
- Cloud Run container contract: https://cloud.google.com/run/docs/container-contract
- Cloud Run + Pub/Sub tutorial: https://cloud.google.com/run/docs/tutorials/pubsub
- Structured logging: https://cloud.google.com/logging/docs/structured-logging
- Terraform google provider: https://registry.terraform.io/providers/hashicorp/google/latest/docs
- `terraform test` and mocks: https://developer.hashicorp.com/terraform/language/tests/mocking
- tflint google ruleset: https://github.com/terraform-linters/tflint-ruleset-google
- Gunicorn settings: https://docs.gunicorn.org/en/stable/settings.html
- GitHub Actions workflow syntax: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
