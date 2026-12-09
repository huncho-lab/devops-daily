# AWS serverless level 2: event-driven fleet telemetry ingest (SQS → Lambda → DynamoDB) with idempotency, partial batch failures, a DLQ + redrive drill, and Terraform tested offline

- **Date:** 2026-12-09 (Wednesday)
- **Track:** Skills track, day 17 (topic: **AWS serverless**, level 2)
- **Estimated time:** ~5 hours: **10 min first push**, **20 min setup/reading**, **C1 (70 min)**, **C2 (110 min)**, **C3 (~90 min)**
- **Branch:** `task/2026-12-09`
- **Work folder:** `skills/aws-events/` (the workflow goes to `.github/workflows/aws-events.yml` at the repo root)

> **Given, don't edit:** `skills/aws-events/fixtures/messages.json` (70 raw SQS message bodies: 53 unique valid, 6 duplicates, 11 invalid) and `fixtures/events/sqs-batch.json` (one 10-record SQS event for Lambda). Skeleton files in `skills/aws-events/skeleton/` contain only TODO comments and empty function stubs saying *what* each file must do. You write every line of Python, HCL, YAML and Markdown yourself.

## Where this fits

Day 7 (29 Nov) was **synchronous** serverless: HTTP API → Lambda → DynamoDB, defined in SAM. Today is the **asynchronous** version that most real AWS backends also have: producers drop messages on a queue, Lambda consumes them in batches, and you have to deal with the three things queues bring: **duplicates** (SQS standard delivers at least once), **partial failures** (one bad record in a batch of 10), and **messages that never succeed** (dead-letter queue, alarm, redrive). The infrastructure is in **Terraform** this time, tested offline with `terraform test` and a mock provider. Every topic in the rotation has been used in the last 14 days, so AWS serverless, the least recently practised one, comes back at level 2.

- **Browser is enough.** Everything graded runs in GitHub Actions: `pytest` + `moto` (in-memory AWS) and `terraform test` with `mock_provider`. A Codespace is nicer (Python 3.12 is preinstalled; install Terraform with the official apt repo), but not required.
- **No AWS account, card or token.** Nothing is deployed. Deploying for real is a stretch goal.
- **The pass line is C1**: pure Python with exact expected numbers, so you know you're right before touching AWS.
- **Days not fitting?** One line in Agent Hub, thread *tasks*: `lighter tasks`, `pause until <date>`, `weekends only`. Earlier branches stay parked: push any time and say `review now task/<date>`.

## The scenario

A dealer network streams telemetry from tractors (think AGCO's Massey Ferguson, Fendt, Valtra): each machine reports **engine hours**, **fuel used** and **fault codes**. Messages arrive on an SQS queue. Your Lambda validates each one, stores it **exactly once**, and keeps running totals per machine so a dashboard can show fuel per engine hour. Bad messages and outages must never lose data or double-count it.

### Message contract (one SQS message body = one JSON object)

| Field | Rule (first failing field wins, check in this order) | Error message starts with |
|---|---|---|
| (whole body) | valid JSON, a JSON **object**, no keys other than the 5 below | `body:` |
| (missing key) | all 5 keys present | `<field>: required` |
| `event_id` | string matching `^evt-[0-9a-f]{8}$` | `event_id:` |
| `machine_id` | string matching `^[A-Z]{2}-[0-9]{4}$` | `machine_id:` |
| `kind` | `hours` \| `fuel` \| `fault` | `kind:` |
| `ts` | `YYYY-MM-DDTHH:MM:SSZ`, a real UTC date-time | `ts:` |
| `value` | a number, **not** a boolean; `hours`: 0 < v ≤ 24; `fuel` (litres): 0 < v ≤ 1000; `fault`: an **integer** 1..9999 | `value:` |

Order of checks: JSON → object → unknown keys → missing keys (contract order) → `event_id` → `machine_id` → `kind` → `ts` → `value`. `parse_message` returns a **new** dict with exactly the 5 fields or raises `ValueError("<field>: <reason>")`. The reason text after the colon is yours.

### The 11 invalid bodies in `fixtures/messages.json`

| Body (short) | Expected prefix |
|---|---|
| `not json at all` | `body:` |
| `[1,2,3]` | `body:` |
| valid fields + `"source":"can-bus"` | `body:` |
| `"event_id":"EVT-6234ABCD"` | `event_id:` |
| `"machine_id":"mf-7720"` | `machine_id:` |
| `"kind":"oil"` | `kind:` |
| `"ts":"2026-12-31T25:00:00Z"` | `ts:` |
| `"value"` missing | `value:` |
| hours `"value":true` | `value:` |
| fuel `"value":1200` | `value:` |
| fault `"value":2.5` | `value:` |

### `fleet_report(bodies)` contract

```text
{
  "received": int,                 # len(bodies)
  "valid": int,                    # unique valid events (by event_id)
  "duplicates": int,               # valid bodies whose event_id was already seen
  "invalid": int,
  "invalid_by_field": {field: int, ...},     # keys sorted, prefix before ":" of the error
  "machines": {                    # keys sorted
    "<machine_id>": {"hours": float, "fuel": float, "faults": int,
                     "fuel_per_hour": float | None, "last_ts": str}
  },
  "fleet": {"hours": float, "fuel": float, "faults": int, "fuel_per_hour": float | None}
}
```

`hours`/`fuel` are sums rounded to **1** decimal, `fuel_per_hour` = fuel / hours rounded to **2** decimals (`None` if hours is 0), `last_ts` = the latest `ts` of that machine's unique valid events. Duplicates in this fixture are byte-identical redeliveries, so the result does not depend on order.

### DynamoDB design (one table, single-table style)

| Item | `pk` | `sk` | Attributes | Written how |
|---|---|---|---|---|
| idempotency marker | `EVT#<event_id>` | `EVT` | machine_id, kind, ts, value | `Put` with `ConditionExpression attribute_not_exists(pk)` |
| per-machine totals | `MACHINE#<machine_id>` | `TOTALS` | hours, fuel, faults, events (Numbers) | `Update` with `ADD` |

Both actions go into **one `TransactWriteItems`** per valid record. If the marker's condition fails, the whole transaction is cancelled, nothing is added, and the record is a **duplicate** (success, not failure).

## Why it matters for DevOps jobs

The AGCO posting names AWS first; "how do you make a queue consumer idempotent?", "what's a DLQ for?", "what happens if one message in a batch fails?" and "how do you test infrastructure code?" are standard cloud interview questions. Today you answer each with code, a test and a number from CI: at-least-once delivery, **partial batch responses**, **visibility timeout maths**, **transactions vs two writes**, **least-privilege IAM** (including why there's no `dynamodb:TransactWriteItems` action), a **DLQ alarm + runbook + redrive tool**, and **Terraform** with variable validation, `terraform test`, `tflint` and a security scan. Terraform is the IaC tool most job ads ask for; day 7 used SAM, so you'll also be able to compare the two.

## First push (10 min, no code) → criterion 0

Browser route: on https://github.com/huncho-lab/devops-daily switch to `task/2026-12-09`, open `days/2026-12-09/NOTES.md`, click the pencil, fill the 3 top lines, **Commit changes** to `task/2026-12-09`.

Terminal route:

```bash
git fetch origin && git switch task/2026-12-09
# edit days/2026-12-09/NOTES.md (3 lines at the top)
git add days/2026-12-09/NOTES.md && git commit -m "notes: start 2026-12-09" && git push
```

If anything fails, paste the exact error into Agent Hub (thread *tasks* or *review*). That counts as today's result.

## Setup (20 min)

1. Read the contract above, then answer the 5 prediction questions in NOTES.md **by hand** (the batch fixture has 10 records; open it and decide which fail).
2. Pick a route:
   - **Codespace (recommended):** Code → Codespaces → create on `task/2026-12-09`. `cd skills/aws-events && python3 -m venv .venv && . .venv/bin/activate && pip install pytest pytest-cov boto3 "moto[sqs,dynamodb]"`, then `pip freeze` for the pins. Terraform: HashiCorp's official install page (apt). Stop the Codespace when done.
   - **Browser only:** press `.` on the repo page (github.dev), push, and read results in the **Actions** tab.
3. Move the skeleton files into place (relative to `skills/aws-events/` unless noted):
   - `skeleton/src/fleet/*.py` → `src/fleet/`; `skeleton/tools/redrive.py` → `tools/`; `skeleton/tests/*.py` → `tests/`
   - `skeleton/requirements-dev.txt`, `skeleton/pytest.ini`, `skeleton/README.md`, `skeleton/RUNBOOK.md` → same names here; `skeleton/gitignore` → `.gitignore`
   - `skeleton/infra/*.tf` → `infra/`; `skeleton/infra/tflint.hcl` → `infra/.tflint.hcl`; `skeleton/infra/tests/ingest.tftest.hcl` → `infra/tests/`
   - `skeleton/aws-events.yml` → `.github/workflows/aws-events.yml` (repo root)
   - Delete `skeleton/` when everything is moved (criterion 14).

## Plan

### C1, pass line (70 min): pure logic, no AWS
1. `requirements-dev.txt` + `pytest.ini`.
2. `src/fleet/logic.py`: `parse_message`, `fleet_report`.
3. `tests/test_logic.py`: the 11 invalid bodies, the boundaries, and the whole criterion-3 dict. `python3 -m pytest tests/test_logic.py -v`. Commit, push.

### C2 (110 min): handler, moto, two drills, redrive
4. `src/fleet/handler.py`: lazy boto3 resource, `write_event` (one transaction), `handler` (partial batch response + one JSON summary log line).
5. `tests/conftest.py` + `tests/test_handler.py` with `fixtures/events/sqs-batch.json`.
6. `tools/redrive.py` with `main(argv) -> int`.
7. `tests/test_drill.py`: a small `drain()` that imitates Lambda's event source mapping, the **poison** drill and the **outage + redrive** drill. Push; the coverage gate is 85 %.

### C3 (~90 min): Terraform, CI, docs
8. `infra/*.tf` (criterion 10) → `terraform fmt`, `init -backend=false`, `validate`.
9. `infra/tests/ingest.tftest.hcl` → `terraform test`.
10. `.github/workflows/aws-events.yml`, `.tflint.hcl`, trivy. Push until both jobs are green.
11. README + RUNBOOK.

## Acceptance criteria (graded at 21:12)

Paths relative to `skills/aws-events/`. **MSG** = the 70 bodies in `fixtures/messages.json`; **BATCH** = `fixtures/events/sqs-batch.json`; message IDs are written by their last two digits (`…03` = `0b6c1e2a-0000-4000-8000-000000000003`). "In CI" = latest run of `aws-events.yml` on `task/2026-12-09`.

**First push**
- [ ] 0. `days/2026-12-09/NOTES.md` has the 3 top lines filled in (or an error pasted in Agent Hub), committed by you and pushed.

**C1, pass line (pure logic)**
- [ ] 1. `requirements-dev.txt` pins `pytest`, `pytest-cov`, `boto3`, `moto` (with the `sqs,dynamodb` extras) using `==`; `pytest.ini` sets `pythonpath` and `testpaths`; `src/fleet/logic.py` imports only the standard library; `python3 -m pytest tests/test_logic.py -v` passes with **10+ tests** and `test_logic.py` imports neither `boto3` nor `moto`.
- [ ] 2. `parse_message`: each of the 11 invalid MSG bodies raises `ValueError` with the prefix in the table above; also rejected with the right prefix: hours `24.1`, hours `0`, fuel `0`, fault `0`, fault `1203.0`, ts `2026-02-30T10:00:00Z`, a non-string `machine_id` (`7720`); accepted: hours `24`, fuel `1000`, fault `9999`. A valid body returns a new dict with exactly the 5 keys.
- [ ] 3. `fleet_report(MSG)` returns exactly: `received 70, valid 53, duplicates 6, invalid 11, invalid_by_field {body 3, event_id 1, kind 1, machine_id 1, ts 1, value 4}`; machines `CH-5518 {hours 47.3, fuel 791.6, faults 2, fuel_per_hour 16.74, last_ts 2026-12-08T18:30:30Z}`, `FT-0942 {34.8, 715.1, 2, 20.55, 2026-12-08T19:00:30Z}`, `MF-7720 {30.3, 458.9, 2, 15.15, 2026-12-08T20:58:30Z}`, `VT-3105 {29.2, 279.9, 1, 9.59, 2026-12-08T20:15:30Z}`; fleet `{hours 141.6, fuel 2245.5, faults 7, fuel_per_hour 15.86}` (asserted as one whole dict).
- [ ] 4. A shuffled copy of MSG gives the same report; MSG is not mutated (compare with a deep copy); `fleet_report([])` → all counts 0, `invalid_by_field {}`, `machines {}`, fleet `{0.0, 0.0, 0, None}`; a machine with fuel but no hours → `fuel_per_hour None`.

**C2, handler + moto + drills**
- [ ] 5. `handler(BATCH, None)` on an empty moto table returns exactly `{"batchItemFailures": [{"itemIdentifier": …03}, {"itemIdentifier": …07}, {"itemIdentifier": …09}]}`; afterwards the table has **6** `EVT#` markers and 3 totals items: `MF-7720 hours 2.8, fuel 41.9, faults 0, events 2`; `FT-0942 8.1, 170.9, 0, 2`; `CH-5518 9.2, 0, 1, 2` (compare as `Decimal`). The table name comes only from `TABLE_NAME`; no boto3 client/resource is created at import time.
- [ ] 6. Idempotency: each valid record is written with **one** `transact_write_items` (marker Put with `attribute_not_exists(pk)` + totals Update with `ADD`), no `put_item`/`update_item` calls in `src/`; handling BATCH a second time returns the same 3 failures and leaves every total unchanged. Exactly one JSON summary line per invocation with keys `level, msg, received, processed, duplicates, failed`: first run `"msg": "batch done", received 10, processed 6, duplicates 1, failed 3`, second run `processed 0, duplicates 7, failed 3` (asserted in tests).
- [ ] 7. A `ClientError` `ProvisionedThroughputExceededException` for `evt-b00740dd` only → failures `…03, …05, …07, …09` and FT-0942 fuel stays 0 while everything else is stored; `{"Records": []}` → `{"batchItemFailures": []}`; the handler never raises.
- [ ] 8. Poison drill (moto, `tests/test_drill.py`): main queue + DLQ with `RedrivePolicy maxReceiveCount 3`; all 70 MSG bodies sent; your `drain()` (receive ≤ 10 → handler → delete successes → visibility 0 for failures → repeat, with an iteration limit) ends with the main queue empty, the DLQ holding **exactly the 11 invalid bodies** (compare as a sorted list), **53** markers and per-machine totals equal to criterion 3. The test prints `drill poison: dlq=11 markers=53`.
- [ ] 9. Outage + redrive drill: with every write raising `ProvisionedThroughputExceededException`, drain → DLQ **70**, table empty; `redrive.main(["--from", dlq, "--to", main, "--dry-run"])` returns 0, prints `redrive: would move 70 messages`, moves nothing; `redrive.main([...])` prints `redrive: moved 70 messages`; DynamoDB back, drain → totals equal criterion 3, DLQ **11**; missing `--to` → exit 2. Prints `drill outage: dlq=70 redriven=70 dlq_after=11`. Whole suite: `pytest --cov=src --cov=tools --cov-fail-under=85` passes with **22+ tests**; fake credentials set in `conftest.py`.

**C3, Terraform + CI + docs**
- [ ] 10. `infra/`: `required_version >= 1.9`, `aws ~> 6.0` and `archive` providers, `.terraform.lock.hcl` committed, no backend, `default_tags`; variables `env` (validation dev|prod), `lambda_timeout` (1..60, default 10), `max_concurrency` (2..1000, default 5); main queue `visibility_timeout_seconds = 6 * var.lambda_timeout`, SSE on, `redrive_policy` via `jsonencode` with `maxReceiveCount 3`; DLQ with 14-day retention + `aws_sqs_queue_redrive_allow_policy` (byQueue); table PAY_PER_REQUEST `pk`/`sk`, PITR, SSE, deletion protection only for prod; Lambda python3.12 arm64, handler `handler.handler`, 256 MB, `source_code_hash` from `archive_file`, `TABLE_NAME`; log group with 14-day retention; event source mapping batch 10, window 5 s, `ReportBatchItemFailures`, `scaling_config.maximum_concurrency`; inline policy via `jsonencode` with exactly the 8 actions in `iam.tf`, each on one specific ARN; DLQ alarm (`ApproximateNumberOfMessagesVisible` > 0, Maximum, 60 s, notBreaching); 4 outputs with descriptions.
- [ ] 11. `infra/tests/ingest.tftest.hcl` with `mock_provider "aws"`: **8+ run blocks** covering visibility timeout (default and `lambda_timeout = 20` → 120), `maxReceiveCount` 3, ESM response types + batch size + concurrency, table billing + PITR, deletion protection dev false / prod true, log retention, the policy's 8 actions with no `"*"` Action/Resource, the alarm, and `expect_failures` for `env = "qa"` and `lambda_timeout = 0`. In CI `terraform test` ends with `Success! N passed, 0 failed.` (N ≥ 8).
- [ ] 12. In CI: `terraform fmt -check -recursive`, `init -backend=false`, `validate` pass; `tflint` (pinned, aws ruleset pinned in `.tflint.hcl`) reports 0 issues; `trivy config` (pinned) at `HIGH,CRITICAL` with `exit-code 1` passes (any `.trivyignore` line has a reason comment).
- [ ] 13. `.github/workflows/aws-events.yml`: push on `task/**` with a paths filter (`skills/aws-events/**` + the workflow file) and `workflow_dispatch`; `permissions: contents: read`; concurrency per ref; jobs `python` and `terraform`, both `ubuntu-24.04`, `timeout-minutes` ≤ 10; every `uses:` pinned to a 40-char SHA with a version comment; pip cache on `requirements-dev.txt`; exact Terraform version; **no AWS credentials, secrets or `configure-aws-credentials`**; a `$GITHUB_STEP_SUMMARY` table with tests passed, coverage %, batch failures (3), poison DLQ (11), outage 70 → 70 → 11, `terraform test` passed count, tflint issues, trivy result. Latest run: both jobs green.
- [ ] 14. README every section filled (badge, Mermaid, contract, 4 design decisions, IAM table with the TransactWriteItems sentence, drill table with run links, SAM vs Terraform 3–5 sentences, cost for 100,000 messages/day with arithmetic + pricing links, how to run, 3 "what I learned"); `RUNBOOK.md` all 5 sections; `skeleton/` removed; no TODO-only files; fixtures unchanged (`sha256sum fixtures/messages.json` = `321da80c743cd3fe176347e405c6fde63289070293db702fe0a3c504c6998968`, `fixtures/events/sqs-batch.json` = `12f5fa4926513e8b414983cbf16b68ed77d76093bfd7c2924c56218e9545a811`); `.venv/`, `__pycache__/`, `.terraform/`, `*.tfstate*`, `*.zip` not committed; 3+ commits of your own; no secrets or `~/.aws` files.

## Hints (no solutions)

| Symptom | Where to look |
|---|---|
| What does the SQS event look like / what must I return? | Open BATCH. Lambda docs "Using Lambda with Amazon SQS" → "Handling errors" → "Implementing partial batch responses" |
| `0.1 + 0.2` breaks the totals | `decimal.Decimal(str(value))` (Python `decimal` docs); boto3 refuses `float` for DynamoDB numbers anyway |
| How do I spot a duplicate in a cancelled transaction? | botocore `ClientError`, code `TransactionCanceledException`; `err.response.get("CancellationReasons")` has one entry per action, `Code` `ConditionalCheckFailed` on the marker. Print it once under moto to see the shape. DynamoDB docs "TransactWriteItems" |
| Test 2 sees test 1's data / "ResourceNotFoundException" | The boto3 resource was created before `mock_aws` started, or it's cached across tests: build it lazily and reset the cache in a fixture. moto docs "Getting Started" |
| `redrive.main()` in a subprocess talks to real AWS | Call `main([...])` in-process; a subprocess doesn't share moto's mock |
| Drain never ends / message never reaches the DLQ | Failures must become visible again (`change_message_visibility` to 0); the move to the DLQ happens on the receive **after** the count passes `maxReceiveCount`; keep an iteration limit. SQS docs "Using dead-letter queues" |
| Why 6 × the function timeout? | Lambda docs "Using Lambda with Amazon SQS" → "Configuring a queue to use with Lambda" |
| Why is `maximum_concurrency` at least 2? | Same page → "Configuring maximum concurrency for Amazon SQS event sources" |
| IAM for transactions | DynamoDB docs "Using IAM with DynamoDB transactions" |
| `terraform test` says a value is unknown | Use `command = apply` in that run: with `mock_provider` it creates nothing real but gives computed attributes (ARNs) fake values. Terraform docs "Tests" → "Mocks" |
| Policy can't be asserted under mocks | Build it with `jsonencode()`, then `jsondecode(aws_iam_role_policy.x.policy)` in the assert |
| Variable validation test | `expect_failures = [var.env]` in a run block (Terraform docs "Tests" → "Expecting failures") |
| tflint wants `required_version` / unused declarations | That's the `recommended` preset doing its job; fix the code, don't disable the rule |
| trivy flags something | Read the AVD ID page; fix it in HCL first; a `.trivyignore` line only with a `# reason` |

## Stretch goals (optional, not graded)

- Deploy for real (free tier): GitHub OIDC role, a `workflow_dispatch` job with `configure-aws-credentials`, `terraform apply`, send 70 messages with the AWS CLI, check the DLQ alarm, `terraform destroy`. Set a budget alarm first.
- Replace `tools/redrive.py` with SQS's native `StartMessageMoveTask` and compare.
- Lambda Powertools `BatchProcessor` + `idempotent` decorator: rewrite the handler and compare line counts and behaviour.
- A Terraform **module** (`modules/queue-consumer`) used twice (dev + prod) from a root config.
- A React + Chart.js page (your strength) plotting fuel per hour per machine from the totals items.

## Resources (official docs only)

- Lambda + SQS (batching, partial batch responses, scaling): https://docs.aws.amazon.com/lambda/latest/dg/with-sqs.html
- Partial batch responses: https://docs.aws.amazon.com/lambda/latest/dg/services-sqs-errorhandling.html
- SQS dead-letter queues and redrive: https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-dead-letter-queues.html
- SQS visibility timeout: https://docs.aws.amazon.com/AWSSimpleQueueService/latest/SQSDeveloperGuide/sqs-visibility-timeout.html
- DynamoDB transactions: https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/transaction-apis.html
- DynamoDB transactions and IAM: https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/transaction-apis-iam.html
- boto3 `transact_write_items`: https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/dynamodb/client/transact_write_items.html
- moto: https://docs.getmoto.org/en/latest/docs/getting_started.html
- Terraform tests and mocks: https://developer.hashicorp.com/terraform/language/tests and https://developer.hashicorp.com/terraform/language/tests/mocking
- Terraform variable validation: https://developer.hashicorp.com/terraform/language/values/variables#custom-validation-rules
- AWS provider (SQS, DynamoDB, Lambda, ESM): https://registry.terraform.io/providers/hashicorp/aws/latest/docs
- setup-terraform: https://github.com/hashicorp/setup-terraform
- TFLint + AWS ruleset: https://github.com/terraform-linters/tflint and https://github.com/terraform-linters/tflint-ruleset-aws
- Trivy misconfiguration scanning: https://trivy.dev/latest/docs/scanner/misconfiguration/
- Pricing: https://aws.amazon.com/sqs/pricing/, https://aws.amazon.com/lambda/pricing/, https://aws.amazon.com/dynamodb/pricing/on-demand/
- GitHub Actions security hardening (pinning actions): https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions
