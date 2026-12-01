# GCP: a feature-flag API on Cloud Run + Firestore, tested against the Firestore emulator, infrastructure in Terraform

- **Date:** 2026-12-01 (Tuesday)
- **Track:** Skills track, day 9 (topic: **GCP equivalent of an AWS task**: Cloud Run + Firestore + Terraform, the GCP twin of day 7's Lambda + DynamoDB + SAM)
- **Estimated time:** ~5 hours: **10 min first push**, **20 min setup/reading**, **C1 (70 min)**, **C2 (100 min)**, **C3 (~100 min)**
- **Branch:** `task/2026-12-01`
- **Work folder:** `skills/gcp-cloudrun/` (the workflow goes to `.github/workflows/gcp-cloudrun.yml` at the repo root)

> **Given, don't edit** (criterion 14 checks they are unchanged): `skills/gcp-cloudrun/fixtures/flags.json` (5 flags) and `fixtures/users.json` (200 users).
>
> Skeleton files in `skills/gcp-cloudrun/skeleton/` contain only TODO comments and empty stubs describing *what* each file must do. You write every line of Python, Dockerfile, Bash, Terraform, YAML and Markdown yourself.

## The scenario

The platform team wants **feature flags** so risky changes (a new checkout, a canary API) can ship dark and be switched on for 1 %, 25 %, 100 % of users, or killed in seconds, without a redeploy. You build the service, **flagsvc**, on Google Cloud:

1. A small **Flask** API running on **Cloud Run** (containers, scale to zero), storing flags in **Firestore** (Native mode).
2. **Deterministic percentage rollout**: the same user always gets the same answer for the same flag, and different flags bucket users independently (the classic `hash(flag:user) mod 100` trick used by LaunchDarkly, Unleash and friends).
3. Everything graded runs **offline in GitHub Actions**: unit tests with an in-memory store, integration tests against the official **Firestore emulator**, a container smoke test, and `terraform validate` + `tflint` on the infrastructure. **No GCP account, no credit card, no billing** needed for any graded criterion. Deploying for real is a stretch goal.

### The flag contract (`src/flagsvc/logic.py`, standard library only)

A flag is a JSON object with these keys (anything else is an error):

| Field | Required | Rule (error message must start with `<field>:`) | Default |
|---|---|---|---|
| `key` | yes | string matching `^[a-z][a-z0-9-]{1,39}$` (2–40 chars) | |
| `enabled` | yes | a real `bool` (`"yes"`, `1` are errors) | |
| `rollout` | yes | an `int` from 0 to 100; **`True` is not allowed** (in Python `bool` is a subclass of `int`), `50.5` and `"25"` are errors | |
| `allow` | no | list of non-empty strings, ≤ 50 items, no duplicates | `[]` |
| `deny` | no | same rules as `allow`; an id in both lists is an error starting with `deny:` | `[]` |
| `countries` | no | list of codes matching `^[A-Z]{2}$` | `[]` |
| `description` | no | string ≤ 200 chars | `""` |

`validate_flag(body)` returns a **new** dict with all 7 keys (defaults filled in) and never mutates `body`. A non-dict body or an unknown key raises `ValueError` starting with `body:`.

`bucket(flag_key, user_id)` = `int(sha256("<flag_key>:<user_id>").hexdigest()[:8], 16) % 100`.

`evaluate(flag, user)` returns `(enabled, reason)`, checking in this order (first match wins):

1. flag not `enabled` → `(False, "disabled")`
2. `user["id"]` in `deny` → `(False, "denied")`
3. `user["id"]` in `allow` → `(True, "allowed")`
4. `countries` non-empty and the user's `country` is missing or not in it → `(False, "country")`
5. otherwise → `(bucket(...) < rollout, "rollout")`

`rollout_report(flag, users)` returns `{"flag", "total", "on", "off", "on_pct", "by_reason"}`, where `on_pct` is rounded to 1 decimal and `by_reason` **always** has all 5 reasons (zeros included). With no users, `total` is 0 and `on_pct` is `0.0`.

### API contract (`src/flagsvc/app.py`, `create_app(repo=None)`)

Every response body is JSON. Every error is `{"error": "<field>: <why>"}`.

| Route | Success | Errors |
|---|---|---|
| `GET /healthz` | 200 `{"status": "ok", "backend": "memory"}` (or `"firestore"`) | |
| `GET /flags` | 200 `{"flags": [...]}` sorted by key | |
| `GET /flags/<key>` | 200 the stored flag | 404 `key: ...` |
| `PUT /flags/<key>` | **201** when created, **200** when replaced; body = the validated flag. If the body has no `key`, the URL key is used | 400 when the body is not JSON or not an object (`body: ...`), the body `key` differs from the URL (`key: ...`), or validation fails. Nothing is stored on any 400 |
| `POST /evaluate` | 200 `{"flag", "user_id", "enabled", "reason", "bucket"}` | 400 `flag: ...` (missing), 400 `user: ...` (missing, not an object, or no non-empty `id`), 404 `flag: ...` (unknown flag) |
| `POST /flags/<key>/report` | 200 `rollout_report(flag, body["users"])` | 400 `users: ...` (missing, not a list, > 1000 items, an item without `id`), 404 `key: ...` |

Storage sits behind one interface (`get(key)`, `put(flag) -> created?`, `list()`) with two implementations: `InMemoryRepo` (unit tests, local runs) and `FirestoreRepo` (collection `flags`, **document id = flag key**). `FLAGS_BACKEND=memory|firestore` picks one.

## Why it matters for DevOps jobs

The AGCO posting says **AWS/GCP**, and interviewers like candidates who can map one cloud onto the other instead of knowing only one. Today you do the GCP version of a classic serverless API: **Cloud Run** (the container contract: listen on `$PORT`, stateless, non-root), **Firestore**, a **least-privilege service account**, **Artifact Registry**, and **Terraform** (the IaC tool most job ads name, and cloud-neutral, unlike SAM). Testing against the **official emulator** instead of mocks is how real teams test cloud code in CI without credentials. Feature flags and percentage rollouts are themselves a DevOps topic: they decouple *deploy* from *release*, which is how teams do canaries and instant kill switches. The `AWS-vs-GCP.md` you write is a ready answer to "have you used GCP?".

Today is independent of every earlier task (you don't need day 7's code). The branches `task/2026-11-16` to `task/2026-11-30` stay parked: push to any of them later and say `review now task/<date>` in Agent Hub.

## First push (10 min, no code) → criterion 0

Browser route: on https://github.com/huncho-lab/devops-daily switch to `task/2026-12-01`, open `days/2026-12-01/NOTES.md`, click the pencil, fill the 3 top lines, **Commit changes** to `task/2026-12-01`.

Terminal route:

```bash
git fetch origin && git switch task/2026-12-01
# edit days/2026-12-01/NOTES.md (3 lines at the top)
git add days/2026-12-01/NOTES.md && git commit -m "notes: start 2026-12-01" && git push
```

If anything fails, paste the exact error into Agent Hub (thread *tasks* or *review*). That counts as today's result.

## Setup (20 min)

1. Read the two contracts above. In NOTES.md, **by hand**, predict `evaluate` for the 4 cases listed there (no code yet), then compare with criterion 3.
2. Pick a route:
   - **Codespace (recommended):** Code → Codespaces → create on `task/2026-12-01`. `cd skills/gcp-cloudrun && python3 -m venv .venv && . .venv/bin/activate && pip install -r requirements-dev.txt` (once you've written it). Docker works in a Codespace too. The Firestore emulator needs `gcloud` + Java; it's fine to run emulator tests **only in CI**. Stop the Codespace when done.
   - **Browser only:** press `.` on the repo page (github.dev), push, and read results in the **Actions** tab.
   - **WSL / laptop:** Python 3.12, Docker, optionally Terraform + tflint.
3. Move the skeleton files into place (relative to `skills/gcp-cloudrun/` unless noted):
   - `skeleton/src/flagsvc/*` → `src/flagsvc/`; `skeleton/tests/*` → `tests/`
   - `skeleton/requirements.txt`, `requirements-dev.txt`, `pytest.ini`, `Dockerfile`, `.dockerignore`, `README.md`, `AWS-vs-GCP.md` → `skills/gcp-cloudrun/`
   - `skeleton/scripts/smoke.sh` → `scripts/` (keep it executable: `git update-index --chmod=+x` if you moved it in the browser)
   - `skeleton/terraform/*` (including `.tflint.hcl`) → `terraform/`
   - `skeleton/gcp-cloudrun.yml` → `.github/workflows/gcp-cloudrun.yml` (repo root)
   - Add `.venv/`, `__pycache__/`, `.pytest_cache/`, `.coverage`, `coverage.xml`, `terraform/.terraform/`, `*.tfstate*` to a `.gitignore` (but **commit** `terraform/.terraform.lock.hcl`). Delete `skeleton/` when everything is moved (criterion 14).

## Plan

### C1, pass line (70 min): the pure logic
1. `requirements.txt`, `requirements-dev.txt`, `pytest.ini` (criterion 1).
2. `src/flagsvc/logic.py`: `validate_flag`, `bucket`, `evaluate`, `rollout_report`.
3. `tests/test_logic.py`: hit the exact numbers in criteria 2–4. Commit, push.

### C2, store + API + emulator (100 min)
4. `src/flagsvc/repo.py`: `InMemoryRepo`, `FirestoreRepo`, `repo_from_env`.
5. `src/flagsvc/app.py`: the 6 routes; `tests/conftest.py` + `tests/test_app.py` (criteria 5–8).
6. `tests/test_firestore_emulator.py` and the first two jobs (`test`, `emulator`) of `.github/workflows/gcp-cloudrun.yml`. Push until both are green (criterion 9).

### C3, container + Terraform + docs (100 min)
7. `Dockerfile`, `.dockerignore`, `scripts/smoke.sh`, job `container` (criteria 10–11).
8. `terraform/*.tf`, `.tflint.hcl`, job `terraform` (criterion 12). Generate the lock file with `terraform init -backend=false` (Codespace) or download it from a CI artifact.
9. Job summary (criterion 13), `AWS-vs-GCP.md` and `README.md` (criterion 14).

## Acceptance criteria (graded by the evening review)

Paths relative to `skills/gcp-cloudrun/`. `FX` = `fixtures/`. "In CI" = latest run of `gcp-cloudrun.yml` on `task/2026-12-01`. "The 5 flags" = `FX/flags.json` run through `validate_flag`; "the 200 users" = `FX/users.json`.

**First push**
- [ ] 0. `days/2026-12-01/NOTES.md` has the 3 top lines filled in (or an error pasted in Agent Hub), committed by you and pushed.

**C1, pass line (pure logic)**
- [ ] 1. `requirements.txt` pins `flask`, `gunicorn`, `google-cloud-firestore` with `==`; `requirements-dev.txt` starts with `-r requirements.txt` and pins `pytest`, `pytest-cov` with `==`; `pytest.ini` sets `pythonpath = src` and registers the `emulator` marker. `src/flagsvc/logic.py` imports only the standard library. `pytest tests/test_logic.py` passes with **6+ tests** and imports no Flask or Firestore.
- [ ] 2. `validate_flag({"key": "dark-mode", "enabled": True, "rollout": 100})` returns exactly `{"key": "dark-mode", "enabled": True, "rollout": 100, "allow": [], "deny": [], "countries": [], "description": ""}` and doesn't mutate its input. `ValueError` whose message starts with the field name for each of: key `"New-Checkout"`, `"a"` and 41 chars; enabled `"yes"`; rollout `101`, `-1`, `50.5`, `"25"`, `True`, and rollout missing; allow `"u-007"` (not a list), 51 items, `[""]`, `["u-1", "u-1"]`; deny overlapping allow (`deny:`); countries `["hu"]` and `["HUN"]`; description of 201 chars. `body:` for `[1]` and for an unknown key `"owner"`. All 5 flags in `FX/flags.json` validate.
- [ ] 3. `bucket("new-checkout", "u-001") == 48`, `bucket("new-checkout", "u-002") == 13`, `bucket("canary-api", "u-004") == 79`. With the 5 flags and the 200 users: `evaluate` gives new-checkout u-001 `(False, "rollout")`, u-002 `(True, "rollout")`, u-007 `(True, "allowed")`, u-013 `(False, "denied")`; beta-search u-001 `(True, "rollout")`, u-002 `(False, "rollout")`, u-003 `(False, "country")`, u-196 `(False, "country")` (no country key); payments-v2 u-001 `(False, "disabled")`; canary-api u-002 `(True, "allowed")`, u-100 `(False, "denied")`, u-004 `(False, "rollout")`.
- [ ] 4. `rollout_report` for each of the 5 flags over the 200 users (`by_reason` order: disabled / denied / allowed / country / rollout):

  | flag | on | off | on_pct | by_reason |
  |---|---|---|---|---|
  | new-checkout | 46 | 154 | 23.0 | 0 / 1 / 2 / 0 / 197 |
  | dark-mode | 200 | 0 | 100.0 | 0 / 0 / 0 / 0 / 200 |
  | beta-search | 19 | 181 | 9.5 | 0 / 0 / 0 / 122 / 78 |
  | payments-v2 | 0 | 200 | 0.0 | 200 / 0 / 0 / 0 / 0 |
  | canary-api | 3 | 197 | 1.5 | 0 / 1 / 3 / 0 / 196 |

  `total` is 200 and `flag` is the key in every row. Shuffled users give the same report; the input list is not mutated; `rollout_report(flag, [])` → total 0, on 0, off 0, on_pct 0.0, all 5 reasons 0. (Note: a 25 % rollout gave 22 % here: buckets are uniform only on average. Mention it in README.)

**C2, store + API + emulator**
- [ ] 5. With `create_app(InMemoryRepo())`: `GET /healthz` → 200 `{"status": "ok", "backend": "memory"}`; `PUT /flags/new-checkout` with the fixture flag → 201, the same PUT again → 200; `GET /flags/new-checkout` → 200 with `"description": "New checkout flow"`; after PUTting all 5 flags, `GET /flags` → keys in order `beta-search, canary-api, dark-mode, new-checkout, payments-v2`; `GET /flags/nope` → 404 with an error starting with `key:`. `InMemoryRepo.get` returns a copy (changing it doesn't change the stored flag).
- [ ] 6. `POST /evaluate` `{"flag": "new-checkout", "user": {"id": "u-007"}}` → 200 exactly `{"flag": "new-checkout", "user_id": "u-007", "enabled": true, "reason": "allowed", "bucket": 1}`; beta-search with `{"id": "u-003", "country": "DE"}` → `enabled false, reason "country", bucket 54`; unknown flag → 404 `flag:`; no `user`, `"user": "u-1"`, and `{"user": {"id": ""}}` → 400 `user:`. `POST /flags/new-checkout/report` with `{"users": <the 200 users>}` → 200 with `on 46`, `on_pct 23.0`; 1001 users or a user without `id` → 400 `users:`.
- [ ] 7. `PUT /flags/new-checkout` with the body `not json`, with `[1, 2]`, with `{"key": "other", "enabled": true, "rollout": 5}`, and with `rollout: 101` → 400, error starting with `body:`, `body:`, `key:`, `rollout:`; after all four, `GET /flags/new-checkout` is still 404. Every error response has a JSON content type.
- [ ] 8. `pytest -m "not emulator" --cov=src --cov-fail-under=85` passes locally and in CI with **14+ tests** (8+ in `tests/test_app.py`). `repo_from_env()` returns `InMemoryRepo` by default, `FirestoreRepo` for `FLAGS_BACKEND=firestore`, and raises `ValueError` otherwise (tested). Unit tests make no network calls.
- [ ] 9. In CI, job `emulator` installs the Firestore emulator with `google-github-actions/setup-gcloud` (`install_components`), starts it, and runs `pytest -m emulator` with **3+ tests passed, 0 skipped** (visible in the log): put → `True` then `False`, `get` round-trip equals the validated flag, `get` of an unknown key → `None`, `list` sorted, plus one PUT → evaluate flow through `create_app(FirestoreRepo(...))`. `FirestoreRepo` stores each flag under document id = key and reads one flag with `document(key).get()` (no `stream()` over the whole collection to find one flag). No credentials or `auth` step anywhere.

**C3, container + Terraform + docs**
- [ ] 10. `Dockerfile`: base `python:3.12.<patch>-slim` (pinned patch, no `latest`); `requirements.txt` copied and installed (`--no-cache-dir`) **before** `src/` is copied; runs as a non-root user with uid 10001; listens on `$PORT` (default 8080) via gunicorn and `'flagsvc.app:create_app()'`; `.dockerignore` keeps `tests/`, `terraform/`, `.venv/` out. In CI: the image is ≤ 300 MB and `docker inspect` shows a non-root `Config.User`.
- [ ] 11. `scripts/smoke.sh <base-url>` (mode 100755, `set -euo pipefail`, shellcheck clean): exit 2 with a usage line on stderr when no argument; retries `/healthz`; PUTs `new-checkout` from `FX/flags.json` (201), evaluates u-007 (`allowed`) and posts the 200 users to the report endpoint (`on` 46); one PASS/FAIL line per check; exit 1 on failure. In CI it passes against the container started with `-e PORT=9090 -p 9090:9090` (proves `$PORT` is honoured), and `docker logs` is printed if it fails.
- [ ] 12. `terraform/`: `required_version >= 1.6`, google provider pinned with `~>`, `.terraform.lock.hcl` committed, no backend block; variables `project_id`, `region` (default `europe-central2`), `image`, `public` (bool, default `false`), each with type + description; `google_project_service` (run, firestore, artifactregistry, iam; `disable_on_destroy = false`), `google_artifact_registry_repository` (`flagsvc`, DOCKER), `google_firestore_database` (`(default)`, `FIRESTORE_NATIVE`), `google_service_account` `flagsvc-run` with **only** `roles/datastore.user`, `google_cloud_run_v2_service` (that SA, `var.image`, port 8080, env `FLAGS_BACKEND=firestore` + `GOOGLE_CLOUD_PROJECT`, limits cpu `1` / memory `512Mi`, scaling min 0 / max 2, startup and liveness probes on `/healthz`, `deletion_protection = false`), `roles/run.invoker` for `allUsers` **only when** `var.public` (count); outputs `service_url`, `image_repository`, `runtime_service_account_email`. In CI: `terraform fmt -check -recursive`, `terraform init -backend=false`, `terraform validate` and `tflint` (google ruleset, pinned version in `.tflint.hcl`) all pass. No credentials, no `apply`.
- [ ] 13. `.github/workflows/gcp-cloudrun.yml`: `push` on `task/**` with a paths filter (`skills/gcp-cloudrun/**` + the workflow file) and `workflow_dispatch`; `permissions: contents: read`; 4 jobs `test`, `emulator`, `container`, `terraform`, each with an exact runner label and `timeout-minutes` ≤ 10; every `uses:` pinned to a 40-char SHA with a version comment (checkout, setup-python, setup-gcloud, setup-terraform, setup-tflint); pip cache with `cache-dependency-path`; pinned Terraform and tflint versions; a Markdown table in `$GITHUB_STEP_SUMMARY` (unit tests passed + coverage %, emulator tests passed, image size MB, smoke result, terraform validate / tflint result). No secrets. **Latest run green.**
- [ ] 14. `AWS-vs-GCP.md`: **12+ row** table (concept | AWS | GCP | official GCP doc link) covering at least compute, HTTP entry point, NoSQL DB, container registry, identity for the code, CI login without keys (OIDC ↔ Workload Identity Federation), IaC, logs, metrics/alerts, secrets, object storage, messaging; 3 Lambda-vs-Cloud-Run differences; a cost estimate for ~1,000 requests/day from the official pricing pages with the arithmetic shown; 3–5 sentences "which would I pick", in your own words. `README.md` has every TODO section filled (badge, architecture diagram, API table with curl examples, local commands, design decisions, results with a green run link + image size + the rollout table you got, stretch or "not attempted", 3 "what I learned"). `skeleton/` removed; no TODO-only files; `sha256sum fixtures/flags.json fixtures/users.json` = `77b9fa89e059bba589e11d8d3c7753b88831d5ef4226d2c10c4dfd7898492753` / `d5b38f89e198cc846380c517d2c87bf2d06451eb57887e404b123291cadeaafc`; `.venv/`, `__pycache__/`, `.pytest_cache/`, `.coverage`, `terraform/.terraform/`, state files and service-account key files not committed; 3+ commits of your own; no secrets.

## Unstick table

| Symptom | Where to look (official docs) |
|---|---|
| `rollout=True` passes validation | `isinstance(True, int)` is `True` in Python: check `type(x) is int` or exclude `bool` first (Python docs, "Numeric types") |
| Bucket numbers don't match criterion 3 | Hash the exact string `f"{flag_key}:{user_id}"` encoded as UTF-8, take `hexdigest()[:8]`, `int(..., 16) % 100` (Python `hashlib` docs) |
| Flask returns HTML on errors / `get_json` raises | Flask docs: `request.get_json(silent=True)` returns `None` on bad JSON; return `jsonify(...)`, status |
| `flask --app` / gunicorn can't find the app | Flask "Application factories" pattern; gunicorn accepts `'flagsvc.app:create_app()'` (quote it); `pytest.ini` `pythonpath = src`, and in the image set `PYTHONPATH` or `WORKDIR` to `src` |
| Emulator tests are *skipped* in CI | `FIRESTORE_EMULATOR_HOST` not set in that step's `env:`; the skip condition is doing its job |
| Emulator won't start | `gcloud emulators firestore start --host-port=127.0.0.1:8085 &` then poll with `curl -s 127.0.0.1:8085` until it answers; it needs Java 11+ (GitHub runners have it; otherwise `actions/setup-java`). Use a project id like `demo-flagsvc` |
| `DefaultCredentialsError` | Only happens without the emulator variable: in tests always construct `firestore.Client(project="demo-flagsvc")` with `FIRESTORE_EMULATOR_HOST` set (Firestore emulator docs) |
| Old data in emulator runs | Use a unique collection name per test session (`uuid4`) |
| Container ignores `-e PORT=9090` | Cloud Run "container runtime contract"; exec-form `CMD [...]` doesn't expand `$PORT`, see the Cloud Run Python quickstart Dockerfile (`CMD exec gunicorn --bind :$PORT ...`) |
| Image too big | Docker "Building best practices": slim base, `--no-cache-dir`, `.dockerignore`; check with `docker image inspect --format '{{.Size}}'` |
| `tflint` can't find the google plugin | `tflint --init` before `tflint`, with `.tflint.hcl` in the dir you run it from (or `--chdir`); tflint-ruleset-google README |
| `terraform validate` wants credentials | It doesn't; `init -backend=false` + `validate` work offline. Only `plan`/`apply` need credentials |
| Which IAM role for Firestore? | Firestore "IAM" page: `roles/datastore.user` (read/write data, no admin); Cloud Run "Service identity" page |
| Pinning actions / job summary | GitHub docs "Security hardening for GitHub Actions" (third-party actions); "Workflow commands" → *Adding a job summary* |

## Stretch goals (optional, not graded)

- **Deploy for real.** Needs a GCP billing account (the free tier covers this service, but Google asks for a card), so only if you're comfortable. `terraform apply` with your project id, push the image to Artifact Registry, open the URL.
- **Keyless deploys from GitHub:** add a Workload Identity Pool + provider in Terraform with `attribute_condition` restricted to `huncho-lab/devops-daily`, a deployer service account, and a `deploy.yml` (workflow_dispatch + a GitHub environment with required reviewers) using `google-github-actions/auth` + `gcloud run deploy`. No JSON keys.
- **Canary on Cloud Run itself:** deploy a second revision with `--no-traffic --tag canary`, then split traffic 90/10 and describe how flags and traffic splitting differ.
- A `GET /metrics` endpoint (Prometheus text format) counting evaluations by flag and reason.
- Add `"plans"` targeting (free/pro) as rule 4b, with tests.

## Resources (official docs only)

- Cloud Run overview: https://cloud.google.com/run/docs/overview/what-is-cloud-run
- Cloud Run Python quickstart (Dockerfile, gunicorn, `$PORT`): https://cloud.google.com/run/docs/quickstarts/build-and-deploy/deploy-python-service
- Cloud Run container runtime contract: https://cloud.google.com/run/docs/container-contract
- Cloud Run service identity: https://cloud.google.com/run/docs/securing/service-identity
- Cloud Run health checks: https://cloud.google.com/run/docs/configuring/healthchecks
- Cloud Run pricing: https://cloud.google.com/run/pricing
- Firestore data model: https://cloud.google.com/firestore/docs/data-model
- Firestore add/get data (Python): https://cloud.google.com/firestore/docs/manage-data/add-data · https://cloud.google.com/firestore/docs/query-data/get-data
- Firestore Python client reference: https://cloud.google.com/python/docs/reference/firestore/latest
- Firestore emulator (`gcloud emulators firestore`): https://cloud.google.com/sdk/gcloud/reference/emulators/firestore/start
- Firestore IAM roles: https://cloud.google.com/firestore/docs/security/iam
- Firestore pricing: https://cloud.google.com/firestore/pricing
- Free tier: https://cloud.google.com/free/docs/free-cloud-features
- Artifact Registry Docker repos: https://cloud.google.com/artifact-registry/docs/docker/store-docker-container-images
- Workload Identity Federation for deployment pipelines: https://cloud.google.com/iam/docs/workload-identity-federation-with-deployment-pipelines
- Terraform Google provider: https://registry.terraform.io/providers/hashicorp/google/latest/docs
  (resources `google_cloud_run_v2_service`, `google_firestore_database`, `google_artifact_registry_repository`, `google_service_account`, `google_project_iam_member`, `google_project_service`, `google_cloud_run_v2_service_iam_member`)
- Terraform CLI `fmt`, `init`, `validate`: https://developer.hashicorp.com/terraform/cli/commands
- `hashicorp/setup-terraform`: https://github.com/hashicorp/setup-terraform
- tflint: https://github.com/terraform-linters/tflint · google ruleset: https://github.com/terraform-linters/tflint-ruleset-google · `setup-tflint`: https://github.com/terraform-linters/setup-tflint
- `google-github-actions/setup-gcloud`: https://github.com/google-github-actions/setup-gcloud · `auth` (stretch): https://github.com/google-github-actions/auth
- Flask testing: https://flask.palletsprojects.com/en/stable/testing/ · app factories: https://flask.palletsprojects.com/en/stable/patterns/appfactories/
- gunicorn settings: https://docs.gunicorn.org/en/stable/settings.html
- pytest markers / skipping: https://docs.pytest.org/en/stable/how-to/mark.html · https://docs.pytest.org/en/stable/how-to/skipping.html · pytest-cov: https://pytest-cov.readthedocs.io/
- Python `hashlib`: https://docs.python.org/3/library/hashlib.html
- Docker build best practices: https://docs.docker.com/build/building/best-practices/
- ShellCheck: https://www.shellcheck.net/
- GitHub Actions security hardening: https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions
