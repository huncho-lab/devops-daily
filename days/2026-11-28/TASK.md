# Monitoring + log analysis: incident report from nginx logs, SLO error budget, Prometheus alerts as code

- **Date:** 2026-11-28 (Saturday)
- **Track:** Skills track, day 6 (topic: **monitoring / log analysis**)
- **Estimated time:** ~5 hours: **10 min first push**, **15 min setup/reading**, **C1 (65 min)**, **C2 (105 min)**, **C3 (~105 min)**
- **Branch:** `task/2026-11-28`
- **Work folder:** `skills/observability/` (the workflow goes to `.github/workflows/observability.yml` at the repo root)

> `skills/observability/fixtures/` holds the **evidence**: real-shaped nginx access logs. Don't edit them (criterion 14 checks their checksums). Skeleton files in `skills/observability/skeleton/` contain only TODO comments and empty function stubs describing *what* each file must do. You write every line of Python, YAML and Markdown yourself.

## The scenario

Thursday 26 Nov, 10:00–11:00 UTC. Customers complained that checkout "hung and then failed" for a few minutes. The on-call engineer saved one hour of nginx access logs (`fixtures/access.log`, 1,236 lines) and went home. Your team lead asks three questions on Monday morning:

1. **How bad was it?** Error rate, latency percentiles, which endpoints, when exactly it started and stopped.
2. **Did we break our promise?** The service has a **99.5% availability SLO**. How much of the error budget did this hour burn?
3. **Why didn't anything page us?** Write the Prometheus alert rules that *would* have paged, and prove with unit tests that they fire when they should and stay quiet when they shouldn't.

You answer 1 and 2 with a small Python tool (stdlib only, no pip installs), and 3 with Prometheus rules tested by `promtool`, all running in GitHub Actions.

## Why it matters for DevOps jobs

The AGCO intern posting lists **monitoring** next to CI/CD and Kubernetes. In practice that means: reading logs under pressure, knowing what p95/p99 latency and error rate mean (and why averages lie), talking in **SLOs and error budgets**, and keeping **alerts as code** with tests so a typo can't silently disable paging. "Here is a script that turns raw logs into an incident timeline, and here are the alert rules with unit tests in CI" is a strong, concrete interview story.

Today is independent of every earlier task. The branches `task/2026-11-16` to `task/2026-11-27` stay parked: push to any of them later and say `review now task/<date>` in Agent Hub.

## First push (10 min, no code) → criterion 0

Browser route: on https://github.com/huncho-lab/devops-daily switch to `task/2026-11-28`, open `days/2026-11-28/NOTES.md`, click the pencil, fill the 3 top lines, **Commit changes** to `task/2026-11-28`.

Terminal route:

```bash
git fetch origin && git switch task/2026-11-28
# edit days/2026-11-28/NOTES.md (3 lines at the top)
git add days/2026-11-28/NOTES.md && git commit -m "notes: start 2026-11-28" && git push
```

If anything fails, paste the exact error into Agent Hub (thread *tasks* or *review*). That counts as today's result.

## Setup (15 min)

1. Open `fixtures/access-small.log` (11 lines). Work out **by hand** in NOTES.md: how many lines parse, the status-class counts, the error rate. These are exactly the numbers in criterion 2, so you'll know your parser is right before you run it on the big file.
2. Pick a route:
   - **Codespace (recommended):** Code → Codespaces → create on `task/2026-11-28`. Python 3 is preinstalled; nothing to `pip install`. Stop the Codespace when done.
   - **Browser only:** press `.` on the repo page (github.dev). Push, and the workflow runs your tests; read results in the **Actions** tab.
   - **WSL / laptop:** any Python ≥ 3.10.
3. Move the skeleton files into place:
   - `skeleton/scripts/log_report.py` → `scripts/log_report.py`
   - `skeleton/tests/test_log_report.py` → `tests/test_log_report.py`
   - `skeleton/rules/alerts.yml` and `skeleton/rules/alerts.test.yml` → `rules/`
   - `skeleton/README.md` → `skills/observability/README.md`
   - `skeleton/observability.yml` → `.github/workflows/observability.yml` (repo root)
   - Delete `skeleton/` once everything is moved (criterion 14).

## Log format and definitions (the contract your tool implements)

Each valid line is nginx "combined" format plus `$request_time` (seconds, 3 decimals) at the end:

```
198.51.100.35 - - [26/Nov/2026:10:00:03 +0000] "GET /api/orders HTTP/1.1" 200 3627 "-" "curl/8.5.0" 0.102
```

- **lines** = every line in the file. **parsed** = lines matching the format above in full. **malformed** = the rest (a line ending in `-` instead of a number is malformed).
- **Status classes:** `2xx`, `3xx`, `4xx`, `5xx` by first digit. **error_rate** = 5xx / parsed × 100, 2 decimals. 4xx are client errors and do **not** count against availability.
- **Latency:** request_time × 1000 rounded to an integer (ms). Percentiles use the **nearest-rank** method: sort ascending, pXX = value at 1-based position `ceil(XX/100 × n)`.
- **Top lists** (`--top N`, default 3): sort by count descending, ties broken by the key ascending (string order). Printed as `key=count`.
- **Suspicious IPs:** ≥ 20 requests **and** ≥ 90% of them 4xx.
- **Incident minutes:** minutes (`HH:MM`, UTC from the timestamp) with ≥ 10 requests **and** 5xx share **> 10%**. The incident window is first–last such minute; `none` if there are none.
- **SLO (`--slo P`):** availability = (parsed − 5xx) / parsed × 100. allowed errors = (1 − P/100) × parsed, 2 decimals. consumed = 5xx / allowed × 100, 1 decimal. **BREACHED** (exit 1) if availability < P, else **OK** (exit 0).
- **Exit codes:** 0 normal, 1 SLO breached, 2 usage error or unreadable file (message on stderr, nothing on stdout).

### Text output format (exact keys, one block per line; order as shown)

```
lines=1236 parsed=1233 malformed=3
2xx=1063 3xx=69 4xx=80 5xx=21
error_rate=1.70%
latency_ms p50=66 p95=120 p99=958 max=2891
top_5xx_paths /api/orders=15 /api/checkout=5 /api/products=1
top_ips 10.244.0.1=104 203.0.113.66=45 198.51.100.17=41
suspicious_ips 203.0.113.66
incident=10:40-10:44 (5 min)
```

With `--slo 99.5` one more line: `slo=99.5 availability=98.30% allowed_errors=6.17 used=21 consumed=340.6% BREACHED`.

## Plan

### C1, pass line (65 min): parse and count
1. In `scripts/log_report.py`: `argparse` CLI (`logfile`, `--json`, `--top`, `--slo`), a compiled regex for one line, a parse function returning records or `None` for malformed lines.
2. Count lines / parsed / malformed and status classes; print the first 3 output lines.
3. Check against `access-small.log` (your hand-worked numbers), then `access.log`. Commit, push.

### C2, the incident report (105 min)
4. Nearest-rank percentile function (write it yourself; no `statistics.quantiles`, it uses a different method and gives different numbers).
5. Top 5xx paths, top IPs, suspicious IPs, per-minute buckets → incident window.
6. `--slo` with error budget and exit code 1 on breach; `--json` emitting the same data as one JSON object.
7. `tests/test_log_report.py` with `unittest`: build tiny log strings inside the tests (or use `access-small.log`) so each test checks one rule. Run `python3 -m unittest discover -s tests -v` from `skills/observability/`.

### C3, alerts as code + CI + docs (105 min)
8. `rules/alerts.yml`: one recording rule and three alerts (spec in criterion 11). Use metric names `http_requests_total{job, code}`, `http_request_duration_seconds_bucket{job, le}` and `up{job}`.
9. `rules/alerts.test.yml`: `promtool` unit tests with synthetic series (spec in criterion 12).
10. `.github/workflows/observability.yml`: Python tests + report on the fixture into the job summary, then promtool check + test. Push until green.
11. README: badge, how to run, report output, alert design table, a short runbook for `HighErrorRate`, 3 "what I learned" bullets.

## Acceptance criteria (graded by the evening review)

Paths relative to `skills/observability/`. `R` = `python3 scripts/log_report.py`, `F` = `fixtures`. "In CI" = latest run of `observability.yml` on `task/2026-11-28`.

**First push**
- [ ] 0. `days/2026-11-28/NOTES.md` has the 3 top lines filled in (or an error pasted in Agent Hub), committed by you and pushed.

**C1, pass line**
- [ ] 1. `R --help` exits 0 and prints a line starting with `usage:` that mentions `--json`, `--top` and `--slo`.
- [ ] 2. `R F/access-small.log` exits 0; first three lines exactly `lines=11 parsed=10 malformed=1`, `2xx=6 3xx=1 4xx=1 5xx=2`, `error_rate=20.00%`.
- [ ] 3. `R F/access.log` exits 0; first three lines exactly `lines=1236 parsed=1233 malformed=3`, `2xx=1063 3xx=69 4xx=80 5xx=21`, `error_rate=1.70%`.
- [ ] 4. `R /no/such/file` and `R` (no argument) both exit 2 with a message on stderr and nothing on stdout.

**C2, the incident report**
- [ ] 5. Latency line: small file `latency_ms p50=20 p95=1250 p99=1250 max=1250`; big file `latency_ms p50=66 p95=120 p99=958 max=2891`.
- [ ] 6. Big file: `top_5xx_paths /api/orders=15 /api/checkout=5 /api/products=1`, `top_ips 10.244.0.1=104 203.0.113.66=45 198.51.100.17=41`, `suspicious_ips 203.0.113.66`. Small file ties: `top_ips 198.51.100.10=5 198.51.100.11=2 198.51.100.12=2`, `suspicious_ips none`. `--top 1` on the big file prints only `/api/orders=15` and `10.244.0.1=104`.
- [ ] 7. Big file `incident=10:40-10:44 (5 min)`; small file `incident=none`.
- [ ] 8. `R F/access.log --slo 99.5` prints `slo=99.5 availability=98.30% allowed_errors=6.17 used=21 consumed=340.6% BREACHED` and exits 1; `--slo 98` prints `... allowed_errors=24.66 used=21 consumed=85.2% OK` and exits 0.
- [ ] 9. `R F/access.log --json --slo 99.5` prints exactly one JSON object (parses with `python3 -m json.tool`) where `.parsed == 1233`, `.status["5xx"] == 21`, `.error_rate == 1.7` (number, not string), `.latency_ms.p95 == 120`, `.incident.start == "10:40"`, `.incident.end == "10:44"`, `.slo.verdict == "BREACHED"`; without `--slo`, `.slo` is `null`. Exit code same as text mode.
- [ ] 10. `python3 -m unittest discover -s tests -v` passes with **10+ tests**, stdlib only (no `requirements.txt` needed), covering criteria 2, 5, 6 (incl. a tie), 7, 8, a malformed line and an **empty file** (empty file: `parsed=0`, `error_rate=0.00%`, no crash, exit 0).

**C3, alerts as code + CI + docs**
- [ ] 11. `rules/alerts.yml` passes `promtool check rules` and contains: recording rule `job:http_requests:error_ratio_rate5m` (5xx rate / total rate over 5m, summed **by job**); alert `HighErrorRate` (that ratio > 0.05, `for: 5m`, label `severity: page`); alert `HighLatencyP95` (`histogram_quantile(0.95, …)` over 5m by `job, le` > 0.5 seconds, `for: 10m`, `severity: ticket`); alert `TargetDown` (`up == 0`, `for: 2m`, `severity: page`). Every alert has annotations `summary`, `description` (using `{{ $labels.job }}`) and `runbook_url`.
- [ ] 12. `promtool test rules rules/alerts.test.yml` passes with **6+ test cases**: for each of the 3 alerts, one case where it fires (with exact `exp_labels`) and one where it does not (below threshold, or before `for` has elapsed); plus at least one `promql_expr_test` checking the recording rule's value.
- [ ] 13. `.github/workflows/observability.yml`: `push` on `task/**` with a paths filter (`skills/observability/**` + the workflow file) and `workflow_dispatch`; exact runner label; `timeout-minutes` ≤ 10; `permissions: contents: read`; every `uses:` pinned to a 40-char SHA with a version comment; runs the unittest suite, runs `R F/access.log --slo 99.5 --json` and writes a Markdown table (parsed, error rate, p95, p99, incident window, budget consumed) to `$GITHUB_STEP_SUMMARY` (the expected exit 1 must **not** fail the job); runs `promtool check rules` + `promtool test rules` with a **pinned** Prometheus version (release tarball with sha256 check, or a docker image pinned by tag + digest). Latest run green.
- [ ] 14. `skills/observability/README.md` has every TODO section filled (badge, how to run, report output, alert design table with *why* each threshold/`for`, `HighErrorRate` runbook, 3 "what I learned" bullets); `skeleton/` removed; no TODO-only files left; `fixtures/` unchanged; 3+ commits of your own; no secrets.

## Unstick table

| Symptom | Where to look (official docs) |
|---|---|
| Regex matches too much / too little | Python docs `re` → "Regular Expression Syntax"; anchor with `^…$` and use `\S+`, `"[^"]*"` for the quoted fields. Test it on the 3 malformed lines in the big file first |
| Percentiles off by one | Re-read the nearest-rank rule: 1-based position, then `- 1` for a Python list index. `math.ceil` |
| Timestamps / minutes | You don't need `datetime` for the minute bucket: `HH:MM` can come straight from the regex groups |
| `error_rate` prints `1.7%` | Format with `f"{x:.2f}"` (Python docs "Format Specification Mini-Language") |
| Exit code / stderr | `sys.exit(code)`, `print(..., file=sys.stderr)`; `argparse` already exits 2 on a missing argument |
| `unittest` finds 0 tests | Files must be named `test_*.py`, classes subclass `unittest.TestCase`, methods start with `test_`; run from `skills/observability/` with `-s tests` |
| Testing a CLI from unittest | `subprocess.run([sys.executable, "scripts/log_report.py", ...], capture_output=True, text=True)`, or import your functions directly |
| `promtool check rules` YAML errors | Prometheus docs "Recording rules" and "Alerting rules": `groups: → - name: → rules: → - record:/alert:` |
| promtool test: alert never fires | `for` needs the condition true at *every* evaluation for the whole duration; check `eval_time` ≥ start + `for`, and `interval` in the test file. Prometheus docs "Unit testing for rules" |
| `histogram_quantile` returns nothing in tests | You need several `_bucket` series with different `le` labels **including `le="+Inf"`**, all increasing. Prometheus docs "Histograms and summaries" |
| Series notation `0+60x20` | Expanding notation in "Unit testing for rules" → `input_series` |
| Job fails because `--slo` exits 1 | Capture the exit code (`set +e`, `|| rc=$?`) or `continue-on-error` on just that step; GitHub docs "Workflow syntax" |
| Installing promtool | Prometheus "Download" page / GitHub releases (tarball + `sha256sums.txt`), or Docker Hub `prom/prometheus` with `--entrypoint promtool` |

## Stretch goals (optional, not graded)

- `--exclude-path /health` (probe traffic skews latency and top IPs; compare p50 with and without).
- A multi-window, multi-burn-rate alert (1h + 5m at 14.4× burn) instead of the plain 5% threshold, with tests. See the Google SRE Workbook chapter "Alerting on SLOs".
- In a Codespace: `docker compose` with Prometheus + Grafana + node-exporter, load your `alerts.yml`, provision one Grafana dashboard from JSON, screenshot it into the README.
- Alertmanager config with a route that sends `severity=page` and `severity=ticket` to different receivers, validated with `amtool check-config` in CI.

## Resources (official docs only)

- Python `re`: https://docs.python.org/3/library/re.html
- Python `argparse`: https://docs.python.org/3/library/argparse.html
- Python `json`: https://docs.python.org/3/library/json.html
- Python `unittest`: https://docs.python.org/3/library/unittest.html
- nginx log format (`log_format`, `$request_time`): https://nginx.org/en/docs/http/ngx_http_log_module.html
- Prometheus recording rules: https://prometheus.io/docs/prometheus/latest/configuration/recording_rules/
- Prometheus alerting rules: https://prometheus.io/docs/prometheus/latest/configuration/alerting_rules/
- Prometheus rule unit tests: https://prometheus.io/docs/prometheus/latest/configuration/unit_testing_rules/
- Histograms and `histogram_quantile`: https://prometheus.io/docs/practices/histograms/
- Prometheus downloads: https://prometheus.io/download/
- Google SRE Book, "Service Level Objectives": https://sre.google/sre-book/service-level-objectives/
- Google SRE Workbook, "Alerting on SLOs": https://sre.google/workbook/alerting-on-slos/
- GitHub Actions job summaries: https://docs.github.com/en/actions/using-workflows/workflow-commands-for-github-actions#adding-a-job-summary
- GitHub Actions security hardening (pinning actions): https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions
