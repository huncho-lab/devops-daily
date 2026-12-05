# Fixtures (GIVEN, don't edit)

Test data served by `api/server.py`. Criterion 14 checks the sha256 of every file here.

| File | Shape | Notes |
|---|---|---|
| `services.json` | `[{id, name, slo_target, latency_slo_ms}]` | 3 services: `checkout` (99.5 %, 300 ms), `catalog` (99.0 %, 400 ms), `search` (99.9 %, 250 ms) |
| `metrics.json` | `{<service id>: [{ts, requests, errors, p95_ms}]}` | 72 five-minute buckets per service, 2026-12-01 12:00–18:00 UTC. `ts` is the bucket **start**. `catalog` has one scrape gap (16:20, `requests: 0`, `p95_ms: null`) |
| `deploys.json` | `[{id, service, version, deployed_at, author, commit}]` | 25 deploys from 25 Nov to 1 Dec (checkout 13, catalog 7, search 5). Only some fall inside the metrics window |

The story: on 1 Dec at 14:36 UTC `checkout 1.8.0` went out and the error rate jumped. `1.8.1` at 15:06 fixed it. Your dashboard should make that obvious to someone who has never seen this data.

`p95_ms` is the 95th-percentile latency **of that bucket**. You can't average or add p95 values into a p95 for the whole window (percentiles don't aggregate); that's why the spec asks for the worst bucket and the share of buckets within the latency SLO instead.
