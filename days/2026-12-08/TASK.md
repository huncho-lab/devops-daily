# Monitoring level 2: instrument a service, run Prometheus + Alertmanager + Grafana as code, and prove every alert fires and resolves (with measured time-to-alert)

- **Date:** 2026-12-08 (Tuesday)
- **Track:** Skills track, day 16 (topic: **monitoring**, level 2)
- **Estimated time:** ~5 hours: **10 min first push**, **20 min setup/reading**, **C1 (70 min)**, **C2 (110 min)**, **C3 (~90 min)**
- **Branch:** `task/2026-12-08`
- **Work folder:** `skills/obs-stack/` (the workflow goes to `.github/workflows/obs-stack.yml` at the repo root)

> **Given, don't edit:** `skills/obs-stack/app/` (`app.py`, `test_app.py`, `Dockerfile`), `skills/obs-stack/alertsink/` (`sink.py`, `test_sink.py`, `Dockerfile`) and `fixtures/expected-metrics.txt`. Skeleton files in `skills/obs-stack/skeleton/` contain only TODO comments and empty method stubs saying *what* each file must do. You write every line of Python, YAML, JSON, bash and Markdown yourself.

## Where this fits

Day 6 (28 Nov) was monitoring **after the fact**: logs in, report out, alert rules checked offline with `promtool`. Today is the live version: **you** expose the metrics, **you** run the whole monitoring stack from config files, and you prove in CI that a real fault pages the right receiver, how long that took, and that the alert resolves when the fault is fixed. Every topic in the rotation has been used once in the last 14 days, so monitoring, the least recently practised one, comes back at level 2.

- **Browser is enough.** Docker Compose runs inside the GitHub Actions runner. A Codespace is nicer for C2 (you can open Grafana on a forwarded port), but not required.
- **No account, card or token.** Every image is public; the Grafana admin password is generated per run and never committed.
- **The pass line is C1.** A hand-written Prometheus exposition that matches the spec byte for byte and passes `promtool check metrics` is already a good interview story ("I know what a histogram actually is").
- **Days not fitting?** One line in Agent Hub, thread *tasks*: `lighter tasks`, `pause until <date>`, `weekends only`. Earlier branches stay parked: push any time and say `review now task/<date>`.

## Goal

Make the given `orders` API observable and prove the alerting works end to end:

1. **Instrument** it: write `app/instrumentation.py` (stdlib only), which produces RED metrics (Rate, Errors, Duration) in the Prometheus text format.
2. **Run the stack as code**: Prometheus (scrape + recording rules + alert rules), Alertmanager (routing to 3 receivers + an inhibition rule), Grafana (datasource + dashboard provisioned from files) and the given `alertsink`, all in one `compose.yaml`.
3. **Drill it in CI**: generate load, inject errors, then latency, then kill the service, and measure how many seconds each alert took to **fire** and to **resolve**, compared with your own prediction.

## Why it matters for DevOps jobs

The AGCO posting lists **monitoring** next to CI/CD, Docker and Kubernetes. In interviews that means: what are counters, gauges and histograms (and why you can't average percentiles), why label cardinality matters, what recording rules are for, how Alertmanager groups, routes and inhibits, what a Watchdog (dead man's switch) alert is, and "how fast would you find out?". Monitoring config that lives in Git, is tested in CI and comes with measured alert latencies is exactly what platform teams do.

## The given services

**`orders`** (`app/app.py`, port 8080, stdlib, runs as uid 10001):

| Endpoint | Behaviour |
|---|---|
| `GET /healthz` | `200 {"status":"ok","version":...}` |
| `GET /api/orders`, `POST /api/orders`, `GET /api/orders/<id>` | a tiny in-memory order API (POST body `{"item": "1-40 chars", "qty": 1-100}`) |
| `GET /metrics` | `instrumentation.REGISTRY.render()`; **501** until you write `instrumentation.py` |
| `GET`/`POST /admin/chaos` | only with `CHAOS_ENABLED=true`: `{"error_rate": 0..1, "latency_ms": 0..5000}` applies to `/api/*` only. `error_rate` is exact (0.25 fails exactly every 4th `/api` request) |

`app.py` calls exactly five methods on `instrumentation.REGISTRY`: `set_info(version)`, `observe_request(method, route, status, seconds)` (for every request except `/metrics`, with `route` already a template such as `/api/orders/{id}` or `other`), `order_created()`, `set_chaos(error_ratio, latency_seconds)` and `render()`.

**`alertsink`** (`alertsink/sink.py`, port 9095): a fake pager. Point each Alertmanager webhook receiver at `http://alertsink:9095/hook/<receiver-name>`; `GET /alerts?alertname=X&status=firing&receiver=page` returns what arrived, with a `received_at` timestamp. Read its docstring.

### Exposition contract (criterion 1)

`render()` returns these families **in this order** (sorted by name), each preceded by exactly these `# HELP` and `# TYPE` lines:

| Family | Type | HELP text | Labels / notes |
|---|---|---|---|
| `app_info` | gauge | `Build information.` | `version`; value `1`; family omitted entirely until `set_info` was called |
| `chaos_error_ratio` | gauge | `Configured chaos error ratio (0-1).` | no labels; value printed with Python `repr(float)` (`0.0`, `0.25`) |
| `chaos_latency_seconds` | gauge | `Configured chaos latency in seconds.` | same |
| `http_request_duration_seconds` | histogram | `HTTP request latency in seconds.` | `method`, `route`; buckets `le` = `0.05`, `0.1`, `0.25`, `0.5`, `1`, `2.5`, `+Inf`, then `_sum` (`repr(round(sum, 6))`) and `_count` |
| `http_requests_total` | counter | `HTTP requests by method, route and status code.` | `method`, `route`, `status` (always a string, `"200"`) |
| `orders_created_total` | counter | `Orders created.` | no labels |

Series within a family are sorted by their label values in the order listed; integer values have no decimal point; label values escape `\` → `\\`, `"` → `\"`, newline → `\n`; the text ends with exactly one `\n`. HELP/TYPE lines are printed even when a family has no series yet.

**Worked example** (your test must render exactly `fixtures/expected-metrics.txt`):

```python
r = Registry()
r.set_info("1.0.0")
r.observe_request("GET", "/api/orders", 200, 0.03)
r.observe_request("GET", "/api/orders", 200, 0.2)
r.observe_request("POST", "/api/orders", 201, 0.7)
r.observe_request("GET", "/api/orders", 500, 3.0)
r.observe_request("GET", "/healthz", 200, 0.001)
r.order_created()
r.set_chaos(0.25, 0.8)
```

Given files' sha256 (criterion 14 checks they're unchanged):

```
5a563b99ae26cc5cb2acc7fc69b6c7d62afb884d5ea38a2ae08f5b16055b0c0a  app/app.py
6b0967b5eeebb9a3099fed1721cff02c51f78f8dd5e0ef0cd3eee74770b1874f  app/test_app.py
8a28c87a5d644458aa243d38d31bdc0e857b9c2c7bd40f39779f8b690cce7324  app/Dockerfile
e9a9b081e7fca63da2c65e15f47ba48c0a553798d02f41d028a3a52c78a07b32  alertsink/sink.py
f2bd5a3fbf907069b5c3106868f7457e9719afedf584b17d8b1a7faa3611df11  alertsink/test_sink.py
742f9207263a7df8fdd65a4216f10d1fb6cf139dc351ed1aeb1b9735268f1547  alertsink/Dockerfile
08084ad1860b01af2ff5913dacd39378b2822c50f20349cec0088d13da946ec0  fixtures/expected-metrics.txt
```

### Recording rules and alerts (criteria 4-6)

Recording rules (only `/api/*` routes count; `/healthz` traffic from health checks would otherwise hide errors):

| Name | Meaning |
|---|---|
| `service:http_requests:rate1m` | requests per second, by `service` |
| `service:http_errors:ratio_rate1m` | share of 5xx responses (0-1), by `service` |
| `service:http_request_duration_seconds:p95_1m` | p95 latency in seconds from the histogram, by `service` |

Alerts:

| Alert | Fires when | `for` | `severity` | Receiver |
|---|---|---|---|---|
| `OrdersHighErrorRate` | error ratio > 5 % | 30s | `page` | `page` |
| `OrdersHighLatencyP95` | p95 > 0.5 s | 30s | `ticket` | `ticket` |
| `OrdersTargetDown` | the `orders` scrape target is down | 15s | `page` | `page` |
| `Watchdog` | always (dead man's switch: if it ever stops arriving, alerting itself is broken) | none | `none` | `watchdog` |

Inhibition: while `OrdersTargetDown` fires, `severity="ticket"` alerts with the same `service` are muted.

promtool input for the recording-rule test (interval `15s`, evaluate at `5m`; every series also has `job="orders", service="orders"`):

| Series | Values |
|---|---|
| `http_requests_total{method="GET",route="/api/orders",status="200"}` | `0+15x40` |
| `http_requests_total{method="GET",route="/api/orders",status="500"}` | `0+1.5x40` |
| `http_requests_total{method="GET",route="/healthz",status="200"}` | `0+150x40` |

Expected: `service:http_requests:rate1m` = **1.1**, `service:http_errors:ratio_rate1m` = **1/11 ≈ 0.0909** (if promtool shows float noise in the last digits, copy its exact value). If you get 11.1 or 0.0090, `/healthz` leaked into your rule.

## First push (10 min, no code) → criterion 0

Browser route: on https://github.com/huncho-lab/devops-daily switch to `task/2026-12-08`, open `days/2026-12-08/NOTES.md`, click the pencil, fill the 3 top lines, **Commit changes** to `task/2026-12-08`.

Terminal route:

```bash
git fetch origin && git switch task/2026-12-08
# edit days/2026-12-08/NOTES.md (3 lines at the top)
git add days/2026-12-08/NOTES.md && git commit -m "notes: start 2026-12-08" && git push
```

If anything fails, paste the exact error into Agent Hub (thread *tasks* or *review*). That counts as today's result.

## Setup (20 min)

1. Read `app/app.py` and `alertsink/sink.py` (both short) and this brief. Fill the **predictions** in NOTES.md, especially the time-to-alert estimate, *before* you build anything.
2. Move every skeleton file to the path on its first line (`MOVE TO:`): `app/instrumentation.py`, `tests/`, `compose.yaml`, `prometheus/`, `alertmanager/`, `grafana/`, `scripts/*.sh` (keep mode 100755), `README.md`, and `obs-stack.yml` → `.github/workflows/obs-stack.yml`. Add `.env` to a `.gitignore` in `skills/obs-stack/`. Delete `skeleton/` once everything is moved.
3. Pick a route: **browser** (press `.` on the repo page; read results in the Actions tab) or **Codespace** (`docker compose up -d --wait`, then open ports 9090, 9093 and 3000 from the Ports tab; stop the Codespace when done).

### Target layout

```
skills/obs-stack/
├── app/                 app.py, test_app.py, Dockerfile (given) + instrumentation.py (yours)
├── alertsink/           (given)
├── fixtures/            expected-metrics.txt (given)
├── tests/               test_instrumentation.py
├── compose.yaml
├── prometheus/          prometheus.yml, rules/recording.yml, rules/alerts.yml, tests/rules.test.yml
├── alertmanager/        alertmanager.yml
├── grafana/             provisioning/datasources/prometheus.yml, provisioning/dashboards/dashboards.yml, dashboards/orders.json
├── scripts/             check_stack.sh, load.sh, drill.sh
├── .gitignore           (.env)
└── README.md
```

### Unstick table

| Symptom | Where to look (official docs) |
|---|---|
| Workflow doesn't run after push | The `paths` filter must cover `skills/obs-stack/**` **and** `.github/workflows/obs-stack.yml` |
| `promtool check metrics` complains about a histogram | `le` buckets must be cumulative, end with `+Inf`, and `_count` must equal the `+Inf` bucket. Prometheus docs "Exposition formats" and "Metric types" |
| promtool/amtool "not found" in CI | Use a pinned release tarball from GitHub, or run the pinned image with `--entrypoint promtool` / `--entrypoint amtool` and the files mounted |
| Recording-rule test returns nothing | Prometheus 3 range selectors are left-open: with a 1-minute sample interval a `[1m]` window holds one sample, and `rate()` needs two. That's why the test input uses `interval: 15s` |
| `histogram_quantile` returns NaN or nothing | Aggregate the bucket **rates** with `sum by (service, le)`; keep `le`. Prometheus docs "Histograms and summaries" |
| Target `orders` is down in Prometheus | Inside Compose, Prometheus reaches `orders:8080`, not `127.0.0.1:8080`. Status → Targets in the UI shows the exact error |
| Alert is "pending" forever / never reaches alertsink | Check `for`, Prometheus `alerting:` config, Alertmanager status page, and `amtool config routes test`. Alertmanager docs "Configuration → route" |
| Grafana dashboard missing | Provider `path` must be the folder you mounted; dashboard JSON must not contain an `id` from another instance. Grafana docs "Provisioning" |
| `docker compose up --wait` times out | `docker compose ps` + `docker inspect --format '{{json .State.Health}}' <container>`: the health check command may not exist in that image |
| Drill never resolves | Resolution needs `send_resolved: true` **and** the condition to clear for a full evaluation, plus `group_interval`. Note `resolve_timeout` too |

## Plan

### C1, pass line (70 min): real metrics, byte for byte
1. `app/instrumentation.py`: the `Registry` class (one lock), the 6 families, cumulative buckets, sorted output.
2. `tests/test_instrumentation.py`: worked example vs. the fixture, edges, escaping, thread safety.
3. Workflow job `lint`: given tests, your tests, and `promtool check metrics` on your render of the worked example.

### C2, the stack as code (110 min)
4. `prometheus.yml` + recording rules + alert rules + `rules.test.yml` (promtool tests).
5. `alertmanager.yml` with routes, receivers, inhibition; `amtool check-config` + `amtool config routes test`.
6. Grafana datasource + dashboard provisioning + `orders.json`.
7. `compose.yaml` (5 services, pinned, health checks, localhost-only ports, limits).
8. `check_stack.sh` and the `stack` job up to 8/8.

### C3, drills and numbers (90 min)
9. `load.sh` running in the background, then `drill.sh errors`, `latency`, `down`, and a Watchdog check.
10. Summary table, artifact, diagnostics, README with **predicted vs measured** time-to-alert.

## Acceptance criteria (graded at 21:12)

Paths are relative to `skills/obs-stack/` unless they start with `.github/` or `days/`. "In CI" means visible in the log of the **latest** run of `obs-stack.yml` on `task/2026-12-08`, unless stated otherwise.

**First push**
- [ ] **0.** `days/2026-12-08/NOTES.md` has the 3 top lines filled in (or an error pasted in Agent Hub), committed by you and pushed.

**C1, pass line (instrumentation)**
- [ ] **1.** `app/instrumentation.py`: stdlib only (no `prometheus_client`), class `Registry` with the 5 methods and a module-level `REGISTRY`, one `threading.Lock`; output follows the exposition contract above.
- [ ] **2.** `tests/test_instrumentation.py`: 8+ stdlib `unittest` tests: worked example equals `fixtures/expected-metrics.txt` exactly; fresh registry (no `app_info`, gauges `0.0`, `orders_created_total 0`); bucket edges (0.05 in `le="0.05"`, 0.0500001 not, 99 only in `+Inf`); `_count` == `+Inf` bucket; escaping of `"` `\` newline; `200` and `"200"` same series; single trailing newline + sort order; 8 threads × 1000 observations = exactly 8000.
- [ ] **3.** Workflow `.github/workflows/obs-stack.yml`: `push` on `task/**` with a `paths` filter + `workflow_dispatch`; `permissions: contents: read`; `concurrency` per workflow + ref; job `lint` (`ubuntu-24.04`, `timeout-minutes` ≤ 10) runs the 7 given app tests, the 3 given sink tests, your tests and `shellcheck scripts/*.sh` (clean), and a **pinned** `promtool check metrics` on your render of the worked example with no errors and no warnings; every `uses:` pinned to a 40-char SHA with a version comment.

**C2, the stack as code**
- [ ] **4.** `prometheus/prometheus.yml`: scrape and evaluation interval 5s, `external_labels` `env: ci`, both rule files, `alerting` → `alertmanager:9093`, 4 jobs `prometheus`, `orders` (target label `service="orders"`), `alertmanager`, `grafana`; `recording.yml` has the 3 rules with the exact names above, filtered to `/api/*`; `promtool check config` and `check rules` pass in CI.
- [ ] **5.** `alerts.yml`: the 4 alerts from the table (expressions use the recording rules where they apply; `for`, `severity`, `service` labels; `summary`, `description` with a humanized value, `runbook_url` into your README); `prometheus/tests/rules.test.yml`: the recording-rule test with the input above (1.1 and 1/11), and for each of the 3 Orders alerts one firing case (exact `exp_labels` + `exp_annotations`) and one not-firing case, plus Watchdog; `promtool test rules` passes in CI.
- [ ] **6.** `alertmanager/alertmanager.yml`: `group_by [alertname, service]`, `group_wait 5s`, `group_interval 10s`, `repeat_interval 4h`; child routes with `matchers:` for Watchdog → `watchdog`, `severity="page"` → `page`, `severity="ticket"` → `ticket`; 3 webhook receivers to `http://alertsink:9095/hook/<name>` with `send_resolved: true`; inhibit rule (`OrdersTargetDown` mutes `severity="ticket"`, `equal: [service]`); in CI a pinned `amtool check-config` passes and 3 `amtool config routes test` calls print `page`, `ticket` and `watchdog` (asserted).
- [ ] **7.** `compose.yaml`: 5 services (`orders` built from `./app` with `CHAOS_ENABLED=true`, `alertsink` built from `./alertsink`, `prometheus`, `alertmanager`, `grafana` with exact version tags), every port bound to `127.0.0.1`, config mounted read-only, named volumes for Prometheus and Grafana data, health checks on all 5, `depends_on` with `service_healthy`, memory limits and json-file log rotation on all; Grafana admin password only via `${GF_ADMIN_PASSWORD}`, anonymous access off; datasource provisioned with `uid: prometheus`; dashboard `uid: orders-red` with 6+ panels (rate, error ratio with 5 % threshold, p95 with 0.5 s threshold, by status, orders/min, firing alerts), every panel on datasource uid `prometheus`, checked with `jq` in `lint`; `docker compose config -q` passes in `lint`.
- [ ] **8.** `scripts/check_stack.sh` (100755, shellcheck clean): exit 2 + usage when `GF_ADMIN_PASSWORD` is unset; the 8 checks from the skeleton, all always run, one `PASS`/`FAIL` line each; last line `check-stack: <n>/8 passed`; exit 0 only at 8/8. In CI, job `stack` (`needs: lint`, `ubuntu-24.04`, `timeout-minutes` ≤ 20) generates a random password (masked, written to a gitignored `.env`), runs `docker compose up -d --wait`, and `check_stack.sh` prints **8/8**.

**C3, drills and numbers**
- [ ] **9.** `scripts/load.sh <base-url> <seconds> <rps>` (100755, shellcheck clean): bad or missing args → exit 2; mixes the 3 `/api` requests; last line `load: <total> requests, <non2xx> non-2xx in <s>s`. In CI it runs in the background during all drills (≥ 5 rps) and its last line is printed at the end.
- [ ] **10.** `scripts/drill.sh <errors|latency|down>` (100755, shellcheck clean): unknown scenario → exit 2; injects the fault from the skeleton, polls alertsink, undoes the fault, waits for `resolved`; last line `drill <scenario>: fired in <f>s, resolved in <r>s`; exit 0 only within 120 s / 180 s. In CI all 3 drills exit 0, each alert arrives on the **right receiver** (`page`, `ticket`, `page`).
- [ ] **11.** In CI: Watchdog has arrived on receiver `watchdog` (asserted); the full `GET /alerts` JSON is uploaded as artifact `alerts`; `if: always()` diagnostics (compose ps, last 50 log lines per service, Prometheus `/api/v1/alerts`) and `docker compose down -v` always run.
- [ ] **12.** `$GITHUB_STEP_SUMMARY` table: given + own test counts, promtool rule tests, amtool routes, check-stack n/8, each drill's fire and resolve seconds next to your **predicted** seconds, Watchdog yes/no, load totals; latest run both jobs green.
- [ ] **13.** README "time-to-alert" section: your formula (scrape interval, rule window, evaluation interval, `for`, `group_wait`, and for resolve `group_interval`), predicted vs measured for the 3 drills from **3 runs** (links), and 3-5 sentences on why measured differs from predicted.
- [ ] **14.** README every section from the skeleton (badge, Mermaid, metrics table, rules + alert table + inhibition, time-to-alert, one runbook section per alert, dashboard panels, how to run, 3 "what I learned"); `skeleton/` removed; no TODO-only files; given files unchanged (sha256 above); scripts 100755; `.env`, `__pycache__` and passwords not committed; 3+ own commits.

## Hints (no solutions)

- A histogram bucket counts observations **≤ le**, and each bucket includes all smaller ones. `histogram_quantile` interpolates linearly inside a bucket, so with these buckets a p95 of "0.8 s" will show as somewhere between 0.5 and 1. Explain in the README why that's fine for an alert at 0.5 s.
- Recording rules in one group are evaluated in order, so a later rule may use an earlier one.
- `rate()` over `[1m]` with a 5 s scrape sees ~12 samples. When chaos starts, the error ratio doesn't jump to 0.2: it ramps up as new samples enter the window. Use that in your prediction.
- Inside the `stack` job the host can reach the services on `127.0.0.1:<port>` (published ports); containers reach each other by service name.
- `curl -fsS`, `jq -e` and `--retry` keep scripts short. `date +%s` is enough for timing.
- `amtool config routes test --config.file=... severity=page alertname=X` prints the receiver name.
- In Alertmanager, `group_wait` delays the *first* notification of a new group; `group_interval` delays later changes, including the resolved message.
- PromQL: `up{job="orders"} == 0` is empty (not 0) when the target is up; that's what makes it a good alert expression.

## Stretch goals

- Playwright (Python or Node) screenshot of the `orders-red` dashboard in the `stack` job, uploaded as an artifact and embedded in the README.
- A multi-window, multi-burn-rate SLO alert (99.5 % availability; 5m + 1h windows) with its own promtool tests, and a one-paragraph comparison with your plain 5 % alert.
- Add `blackbox_exporter` probing `orders:8080/healthz` and an alert on `probe_success == 0`; compare its time-to-alert with `OrdersTargetDown`.
- Prove the inhibition rule in CI: during `drill.sh down`, POST latency chaos first so a ticket alert would fire, and show it never reaches `ticket`.

## Resources (official docs only)

- Exposition formats: https://prometheus.io/docs/instrumenting/exposition_formats/
- Metric types: https://prometheus.io/docs/concepts/metric_types/
- Instrumentation best practices (labels, cardinality): https://prometheus.io/docs/practices/instrumentation/ and https://prometheus.io/docs/practices/naming/
- Histograms and summaries: https://prometheus.io/docs/practices/histograms/
- Configuration (scrape, alerting, rule_files): https://prometheus.io/docs/prometheus/latest/configuration/configuration/
- Recording rules (and naming): https://prometheus.io/docs/prometheus/latest/configuration/recording_rules/ and https://prometheus.io/docs/practices/rules/
- Alerting rules: https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/
- Unit testing rules: https://prometheus.io/docs/prometheus/latest/configuration/unit_testing_rules/
- Prometheus HTTP API: https://prometheus.io/docs/prometheus/latest/querying/api/
- Alertmanager configuration (route, matchers, inhibit_rules, webhook_config): https://prometheus.io/docs/alerting/latest/configuration/
- Alertmanager concepts (grouping, inhibition): https://prometheus.io/docs/alerting/latest/alertmanager/
- amtool: https://github.com/prometheus/alertmanager#amtool
- Prometheus / Alertmanager releases: https://github.com/prometheus/prometheus/releases and https://github.com/prometheus/alertmanager/releases
- Grafana provisioning: https://grafana.com/docs/grafana/latest/administration/provisioning/
- Grafana HTTP API (health, datasources, dashboards): https://grafana.com/docs/grafana/latest/developers/http_api/
- Grafana Docker configuration: https://grafana.com/docs/grafana/latest/setup-grafana/configure-docker/
- Compose file reference (healthcheck, depends_on, deploy.resources, logging): https://docs.docker.com/reference/compose-file/services/
- `docker compose up --wait`: https://docs.docker.com/reference/cli/docker/compose/up/
- Google SRE book, "Monitoring Distributed Systems" (four golden signals): https://sre.google/sre-book/monitoring-distributed-systems/
- GitHub Actions workflow syntax: https://docs.github.com/en/actions/writing-workflows/workflow-syntax-for-github-actions
- Security hardening (pin actions to SHAs): https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions
- Job summaries: https://docs.github.com/en/actions/writing-workflows/choosing-what-your-workflow-does/workflow-commands-for-github-actions#adding-a-job-summary
