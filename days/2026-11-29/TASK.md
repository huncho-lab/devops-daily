# AWS serverless: a deployment-tracking API (Lambda + HTTP API + DynamoDB, SAM) with DORA-style stats, tested offline with moto

- **Date:** 2026-11-29 (Sunday)
- **Track:** Skills track, day 7 (topic: **AWS serverless + IaC with SAM**)
- **Estimated time:** ~5 hours: **10 min first push**, **20 min setup/reading**, **C1 (70 min)**, **C2 (100 min)**, **C3 (~100 min)**
- **Branch:** `task/2026-11-29`
- **Work folder:** `skills/aws-serverless/` (the workflow goes to `.github/workflows/aws-serverless.yml` at the repo root)

> `skills/aws-serverless/fixtures/` holds **data**: 54 deployment records (`deployments.json`) and 3 sample API Gateway HTTP API (payload v2.0) events in `events/`. Don't edit them (criterion 14 checks the checksum). Skeleton files in `skills/aws-serverless/skeleton/` contain only TODO comments and empty function stubs describing *what* each file must do. You write every line of Python, YAML and Markdown yourself.

## The scenario

Your team ships three services (`checkout`, `catalog`, `auth`) to `staging` and `prod` many times a week. Every pipeline should report "I just deployed version X of service Y to env Z, and it succeeded / failed / was rolled back" to a tiny internal API. The engineering manager wants two numbers out of it per service, the same ones the DORA research uses: **change failure rate** and **time to restore**, plus deploys per day.

You build that API **serverless on AWS**: three Lambda functions behind an API Gateway **HTTP API**, one DynamoDB table, all defined in a **SAM template**. You test everything **offline** with `pytest` + `moto` (an in-memory fake of AWS), so **no AWS account, no credit card and no Docker** are needed for any graded criterion. Deploying for real is a stretch goal.

### The API (the contract)

| Method + path | Lambda handler | Does |
|---|---|---|
| `POST /deployments` | `app.create_handler` | Validate the JSON body, store one record, return **201** with the stored record (incl. a new `id`) |
| `GET /services/{service}/deployments?env=&limit=` | `app.list_handler` | Newest first; `env` optional (`dev`/`staging`/`prod`); `limit` 1–100, default 20 |
| `GET /services/{service}/stats?env=&from=&to=` | `app.stats_handler` | Stats for one service + env (default `prod`) over the inclusive UTC date window `from`..`to` (`YYYY-MM-DD`) |

**Record fields** (all strings): `id` (uuid4, set by the API), `service` (`^[a-z0-9-]{1,40}$`), `version` (1–40 chars), `env` (`dev` \| `staging` \| `prod`), `status` (`success` \| `failed` \| `rolled_back`), `deployed_at` (`YYYY-MM-DDTHH:MM:SSZ`, UTC; optional in the POST body, defaults to "now" in UTC). Any other key in the body is an error.

**DynamoDB key design:** partition key `service` (S), sort key `sk` (S) = `"<deployed_at>#<id>"`. Because ISO-8601 UTC timestamps sort as strings, one `Query` on `service` with `sk BETWEEN` gives you a time window, and `ScanIndexForward=False` gives you newest first. **No `Scan` anywhere.**

**Errors:** every 4xx response body is `{"error": "<field>: <reason>"}` where `<field>` is the offending field (`service`, `version`, `env`, `status`, `deployed_at`, `limit`, `from`, `to`) or `body` (not JSON, not an object, unknown key). Every response has `Content-Type: application/json`.

### Stats definitions (what `compute_stats` returns)

Only records of the requested **env** whose `deployed_at` **UTC date** is within `from`..`to` (inclusive) count. Sort them by `deployed_at` ascending.

- `total`, `success`, `failed`, `rolled_back`: counts.
- `change_failure_rate` = (failed + rolled_back) / total × 100, rounded to **1 decimal**; `0.0` if total is 0.
- `deploys_per_day` = total / number of days in the window (`to − from + 1`), rounded to **2 decimals**.
- **Time to restore:** a *failure streak* starts at a non-success record when no streak is open, and ends at the next `success` record. Its duration is the whole minutes between the two `deployed_at`s. A streak still open at the end of the window is ignored. `time_to_restore_min` = **nearest-rank** median of all durations (sort ascending, take the value at 1-based position `ceil(0.5 × n)`); `null` if there are none.
- `last`: `{"version", "deployed_at"}` of the newest counted record; `null` if total is 0.
- Response keys: `service`, `env`, `from`, `to`, `total`, `success`, `failed`, `rolled_back`, `change_failure_rate`, `deploys_per_day`, `time_to_restore_min`, `last`.

## Why it matters for DevOps jobs

Serverless on AWS (Lambda, API Gateway, DynamoDB) and **infrastructure as code** show up in almost every cloud/DevOps posting, and the AGCO intern role names AWS first. You've built a serverless chatbot before; today adds the parts interviewers probe: a **key design that avoids Scans**, **least-privilege IAM** per function, the **Limit + FilterExpression gotcha**, **testing AWS code without AWS**, and a **CI pipeline that lints and builds the IaC** on every push. DORA metrics (change failure rate, time to restore) are also a classic DevOps interview topic, and you'll have computed them yourself.

Today is independent of every earlier task. The branches `task/2026-11-16` to `task/2026-11-28` stay parked: push to any of them later and say `review now task/<date>` in Agent Hub.

## First push (10 min, no code) → criterion 0

Browser route: on https://github.com/huncho-lab/devops-daily switch to `task/2026-11-29`, open `days/2026-11-29/NOTES.md`, click the pencil, fill the 3 top lines, **Commit changes** to `task/2026-11-29`.

Terminal route:

```bash
git fetch origin && git switch task/2026-11-29
# edit days/2026-11-29/NOTES.md (3 lines at the top)
git add days/2026-11-29/NOTES.md && git commit -m "notes: start 2026-11-29" && git push
```

If anything fails, paste the exact error into Agent Hub (thread *tasks* or *review*). That counts as today's result.

## Setup (20 min)

1. Read the contract above. In NOTES.md, work out **by hand** the `checkout` / `prod` failure streaks between 2026-11-16 and 2026-11-27 from `fixtures/deployments.json` (sort by `deployed_at`; there are 3 streaks, one of them two records long). Their durations and nearest-rank median are what criterion 3 checks, so you'll know your logic is right before you run it.
2. Pick a route:
   - **Codespace (recommended):** Code → Codespaces → create on `task/2026-11-29`. Python 3.12 is preinstalled. `python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements-dev.txt`. Stop the Codespace when done.
   - **Browser only:** press `.` on the repo page (github.dev), push, and read test results in the **Actions** tab.
   - **WSL / laptop:** Python 3.12 + a venv.
3. Move the skeleton files into place (all relative to `skills/aws-serverless/` unless noted):
   - `skeleton/src/deployments/logic.py`, `app.py` → `src/deployments/` (keep an empty `src/deployments/__init__.py` only if your imports need it)
   - `skeleton/tests/test_logic.py`, `test_handlers.py`, `conftest.py` → `tests/`
   - `skeleton/template.yaml` → `template.yaml`, `skeleton/requirements-dev.txt` → `requirements-dev.txt`, `skeleton/README.md` → `README.md`
   - `skeleton/aws-serverless.yml` → `.github/workflows/aws-serverless.yml` (repo root)
   - Add `.aws-sam/`, `.venv/`, `__pycache__/`, `.coverage` to a `.gitignore`. Delete `skeleton/` when everything is moved (criterion 14).

## Plan

### C1, pass line (70 min): pure logic, no AWS at all
1. `requirements-dev.txt`: exact pins (`==`) for `pytest`, `pytest-cov`, `boto3`, `moto` (use the versions `pip install` gives you today, then `pip freeze` to read them). `boto3` is already in the Lambda runtime, so the function itself needs no `requirements.txt`.
2. `src/deployments/logic.py`: `validate_deployment(payload)` (returns the clean record or raises `ValueError("<field>: <reason>")`), `nearest_rank(values, q)`, `compute_stats(items, env, date_from, date_to)`.
3. `tests/test_logic.py`: load `fixtures/deployments.json` and check the numbers in criteria 2–4. Run `python3 -m pytest tests/test_logic.py -v`. Commit, push.

### C2, handlers + moto (100 min)
4. `src/deployments/app.py`: a small `respond(status, body)` helper, a `table()` helper that reads the name from the `TABLE_NAME` environment variable, then the three handlers. Parse the event yourself (payload v2.0: `body`, `isBase64Encoded`, `pathParameters`, `queryStringParameters`), call the logic, talk to DynamoDB with `boto3.resource("dynamodb")` + `boto3.dynamodb.conditions.Key`.
5. `tests/conftest.py`: a pytest fixture that sets fake AWS credentials + region + `TABLE_NAME`, starts `moto.mock_aws`, creates the table with **the same key schema as the template**, and (for read tests) loads all 54 fixture records.
6. `tests/test_handlers.py`: drive the handlers with the JSON files in `fixtures/events/` (copy and tweak them inside the test for the error cases).

### C3, IaC + CI + docs (100 min)
7. `template.yaml` (spec in criterion 10). Check locally with `cfn-lint template.yaml` (`pip install cfn-lint` in your venv) and, if you have the SAM CLI, `sam validate --lint` and `sam build`.
8. `.github/workflows/aws-serverless.yml` (spec in criterion 12): tests with coverage, cfn-lint, `sam validate --lint`, `sam build`, job summary. **No AWS credentials** in this workflow. Push until green.
9. README: badge, architecture, API with example requests, design decisions, cost, 3 "what I learned" bullets.

## Acceptance criteria (graded by the evening review)

Paths relative to `skills/aws-serverless/`. "In CI" = latest run of `aws-serverless.yml` on `task/2026-11-29`. `FX` = the 54 records in `fixtures/deployments.json`; the "checkout window" = `compute_stats([r for r in FX if r["service"] == "checkout"], "prod", "2026-11-16", "2026-11-27")`.

**First push**
- [ ] 0. `days/2026-11-29/NOTES.md` has the 3 top lines filled in (or an error pasted in Agent Hub), committed by you and pushed.

**C1, pass line (pure logic)**
- [ ] 1. `requirements-dev.txt` pins `pytest`, `pytest-cov`, `boto3` and `moto` with `==`; `python3 -m pytest tests/test_logic.py -v` passes with **6+ tests** and imports nothing from `boto3`/`moto` (pure logic).
- [ ] 2. `validate_deployment`: a valid body without `deployed_at` comes back with `deployed_at` set to the current UTC time in `YYYY-MM-DDTHH:MM:SSZ` form; it raises `ValueError` whose message starts with the field name for each of: service `"Checkout"`, version `""`, version of 41 chars, env `"production"`, status `"ok"`, deployed_at `"2026-11-27 10:00"`, deployed_at `"2026-13-01T00:00:00Z"`; and with `body:` for a non-dict payload and for an unknown key (a valid body plus `"branch": "main"`). Each case is a test (parametrize is fine).
- [ ] 3. The checkout window returns exactly: `total 14, success 10, failed 2, rolled_back 2, change_failure_rate 28.6, deploys_per_day 1.17, time_to_restore_min 72, last {"version": "1.6.8", "deployed_at": "2026-11-27T10:38:00Z"}` (durations 46, 72, 83).
- [ ] 4. Same window: `checkout`/`staging` → `change_failure_rate 30.0`, `time_to_restore_min 257` (two durations, nearest rank picks the first); `catalog`/`prod` → `total 6, failed 1, time_to_restore_min null` (one streak starts before the window, one is still open at the end); service `nosuch` → `total 0, change_failure_rate 0.0, deploys_per_day 0.0, time_to_restore_min null, last null`. A test shows a **shuffled** copy of the input gives the same result and the input list is **not mutated**.

**C2, handlers + moto**
- [ ] 5. `create_handler(events/post-deployment.json)` → status **201**, `Content-Type: application/json`, body has the 5 fields plus a 36-char `id`; the stored item has `sk == deployed_at + "#" + id`. A body with `isBase64Encoded: true` is decoded and works the same.
- [ ] 6. Bad input → **400** with `{"error": ...}` starting with the field name: invalid field, unknown key, body `"not json"`, body `"[1,2]"`, missing body. Nothing is written to the table on a 400 (assert it).
- [ ] 7. `list_handler` with all 54 records loaded: `events/list-deployments.json` (checkout, env prod, limit 5) → versions exactly `1.7.3, 1.7.2, 1.6.8, 1.6.7, 1.6.6`; no `env`, no `limit` → **20** items starting `1.7.3, 1.7.2, 1.7.1` and ending `1.5.4`; `limit` `0`, `101`, `abc` and env `qa` → 400. With an env filter the code keeps querying (`ExclusiveStartKey` / `LastEvaluatedKey`) until it has `limit` matching items or runs out: it does **not** pass `limit` straight to DynamoDB together with a `FilterExpression` (explain why in the README).
- [ ] 8. `stats_handler(events/get-stats.json)` → **200** and a body equal to the criterion-3 numbers plus `service`, `env`, `from`, `to`; `env` defaults to `prod`; missing `from` or `to`, a bad date (`2026-11-31`), `from` after `to`, or a window longer than 92 days → 400. It uses one `Query` with `Key("service").eq(...) & Key("sk").between(...)` and follows `LastEvaluatedKey`.
- [ ] 9. `python3 -m pytest --cov=src --cov-fail-under=85` passes with **16+ tests** in total (8+ in `test_handlers.py`, all under `moto.mock_aws`); the table name comes only from `TABLE_NAME` (not hard-coded in `app.py`); fake credentials are set in `conftest.py` so no test can reach real AWS; `grep -rn "scan(" src/` finds nothing.

**C3, IaC + CI + docs**
- [ ] 10. `template.yaml`: `Transform: AWS::Serverless-2016-10-31`; `Globals.Function` with `Runtime: python3.12`, `Architectures: [arm64]`, `Timeout` ≤ 10, `MemorySize` ≤ 256, `Environment` `TABLE_NAME: !Ref` the table; an `AWS::DynamoDB::Table` with `BillingMode: PAY_PER_REQUEST`, keys `service` (HASH) + `sk` (RANGE), point-in-time recovery enabled, `DeletionPolicy` + `UpdateReplacePolicy: Retain`; one `AWS::Serverless::HttpApi`; three `AWS::Serverless::Function`s with `CodeUri: src/deployments/`, handlers `app.create_handler` / `app.list_handler` / `app.stats_handler` and `HttpApi` events for exactly the 3 routes; **least privilege**: the create function has only `DynamoDBWritePolicy`, the two read functions only `DynamoDBReadPolicy` (no `DynamoDBCrudPolicy`, no `"*"` actions); an `AWS::Logs::LogGroup` per function (`/aws/lambda/${Fn}`) with `RetentionInDays: 14`; `Outputs.ApiUrl`.
- [ ] 11. In CI: `cfn-lint template.yaml` exits 0 with no warnings, `sam validate --lint` passes and `sam build` succeeds (all visible in the log).
- [ ] 12. `.github/workflows/aws-serverless.yml`: `push` on `task/**` with a paths filter (`skills/aws-serverless/**` + the workflow file) and `workflow_dispatch`; exact runner label; `timeout-minutes` ≤ 10; `permissions: contents: read`; every `uses:` pinned to a 40-char SHA with a version comment (checkout, setup-python, `aws-actions/setup-sam`); pip cache with `cache-dependency-path`; runs the full pytest suite with the coverage gate, cfn-lint, `sam validate --lint`, `sam build`; writes a Markdown table to `$GITHUB_STEP_SUMMARY` (tests passed, coverage %, checkout window: total, change failure rate, time to restore); **no AWS credentials, secrets or `configure-aws-credentials` step**. Latest run green.
- [ ] 13. `skills/aws-serverless/README.md` has every TODO section filled: badge; architecture (Mermaid or ASCII: client → HTTP API → 3 Lambdas → DynamoDB); API table with one example request + response per route; design decisions (key design and why no Scan, least privilege per function, the Limit + FilterExpression gotcha, why moto); a cost estimate for ~1,000 requests/day in your own words; 3 "what I learned" bullets.
- [ ] 14. `skeleton/` removed; no TODO-only files left; `fixtures/` unchanged (`sha256sum fixtures/deployments.json` = `cf9c80634857ea3bdb631f9221e2e4ffcdcd13ee70116b6c49eada94283fcdc7`); `.aws-sam/`, `.venv/` and `__pycache__/` not committed; 3+ commits of your own; no secrets, keys or `~/.aws` files.

## Unstick table

| Symptom | Where to look (official docs) |
|---|---|
| What does the Lambda event look like? | Open `fixtures/events/*.json`; API Gateway docs "Working with AWS Lambda proxy integrations for HTTP APIs" (payload format 2.0). `queryStringParameters` and `pathParameters` are **missing** (not empty) when there are none |
| What must the handler return? | Same page, "Lambda function response format": `statusCode`, `headers`, `body` (a **string**: `json.dumps(...)`) |
| `isBase64Encoded` | Python `base64.b64decode(...).decode("utf-8")` before `json.loads` |
| Date validation accepts `2026-13-01` | A regex alone isn't enough: also parse with `datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ")` (Python `datetime` docs) |
| Whole minutes between two timestamps | `(t2 - t1).total_seconds() // 60` (all fixture times are on whole minutes) |
| moto: "Requested resource not found" | The table must be created **inside** the `mock_aws` context, and the code must create its boto3 resource **after** the mock starts (create it inside the handler or a helper, not at import time). moto docs "Getting Started" |
| moto tries to reach real AWS / `NoCredentialsError` | Set `AWS_ACCESS_KEY_ID=testing`, `AWS_SECRET_ACCESS_KEY=testing`, `AWS_DEFAULT_REGION=eu-central-1` in the fixture (moto docs "Getting Started" → recommended usage) |
| `Query` with `env` filter returns fewer than `limit` items | That's the gotcha: DynamoDB applies `Limit` **before** `FilterExpression`. DynamoDB docs "Query" → "Filter expressions for Query" and "Paginating table query results" |
| Newest first | `ScanIndexForward=False` on `Query` (boto3 DynamoDB docs, `Table.query`) |
| `Decimal` in results | You only store strings, so you shouldn't see any; if you do, check you didn't store a number |
| Coverage below 85% | `pytest --cov=src --cov-report=term-missing` lists the uncovered lines; add error-path tests |
| cfn-lint warns about the log group / policies | cfn-lint rule IDs link to explanations; SAM docs "Policy templates" for `DynamoDBReadPolicy` / `DynamoDBWritePolicy` (`TableName: !Ref ...`) |
| `sam build` can't find python3.12 | Use `actions/setup-python` with `python-version: "3.12"` before `sam build` (SAM docs "sam build") |
| `sam validate` asks for credentials | Use `sam validate --lint` (runs cfn-lint locally, no AWS call); pass `--region eu-central-1` |
| Pinning actions | GitHub docs "Security hardening for GitHub Actions" → "Using third-party actions"; find the SHA on each action's Releases page |

## Stretch goals (optional, not graded)

- **Deploy for real** (AWS free tier): an IAM role for GitHub OIDC, a separate `workflow_dispatch` job using `aws-actions/configure-aws-credentials` (no long-lived keys), `sam deploy`, a `curl` smoke test against `ApiUrl`, then `sam delete`. Add a budget alarm first.
- Cursor pagination on the list route: return `next` (base64 of `LastEvaluatedKey`) and accept `?cursor=`.
- `GET /deployments/{id}` via a global secondary index on `id`; update the IAM policy to allow only that index.
- A React + Chart.js page (your strength) that calls the stats route and plots deploys per day and change failure rate per service.
- `sam local start-api` + DynamoDB Local in a Codespace, with a seed script that loads `fixtures/deployments.json`.

## Resources (official docs only)

- AWS SAM template anatomy: https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/sam-specification-template-anatomy.html
- SAM `AWS::Serverless::Function`: https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/sam-resource-function.html
- SAM `AWS::Serverless::HttpApi`: https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/sam-resource-httpapi.html
- SAM policy templates: https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/serverless-policy-templates.html
- SAM CLI `sam validate` / `sam build`: https://docs.aws.amazon.com/serverless-application-model/latest/developerguide/serverless-sam-cli-command-reference.html
- HTTP API Lambda proxy integration (payload 2.0): https://docs.aws.amazon.com/apigateway/latest/developerguide/http-api-develop-integrations-lambda.html
- DynamoDB Query (filter expressions, pagination): https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/Query.html
- DynamoDB partition/sort key design: https://docs.aws.amazon.com/amazondynamodb/latest/developerguide/bp-sort-keys.html
- boto3 DynamoDB `Table.query` and conditions: https://boto3.amazonaws.com/v1/documentation/api/latest/reference/services/dynamodb/table/query.html
- `AWS::DynamoDB::Table`: https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-dynamodb-table.html
- `AWS::Logs::LogGroup`: https://docs.aws.amazon.com/AWSCloudFormation/latest/UserGuide/aws-resource-logs-loggroup.html
- moto: https://docs.getmoto.org/en/latest/docs/getting_started.html
- pytest fixtures and parametrize: https://docs.pytest.org/en/stable/how-to/fixtures.html
- pytest-cov: https://pytest-cov.readthedocs.io/en/latest/
- cfn-lint: https://github.com/aws-cloudformation/cfn-lint
- aws-actions/setup-sam: https://github.com/aws-actions/setup-sam
- GitHub Actions job summaries: https://docs.github.com/en/actions/using-workflows/workflow-commands-for-github-actions#adding-a-job-summary
- DORA metrics: https://dora.dev/guides/dora-metrics-four-keys/
