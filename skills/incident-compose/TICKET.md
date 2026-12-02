# INC-2026-1202: checkout visit counter down after Monday night's "cleanup" deploy

**Severity:** SEV-3 (internal service; the shop still sells, but the checkout funnel dashboard shows nothing)
**Reported by:** on-call, Tuesday 07:41 ("dashboard flat since ~23:00, `curl localhost:8080/api/visits` fails on the box")
**Assigned to:** you

## What happened
On Monday evening a colleague "tidied up" the Docker Compose deployment of **visits-api** (renamed the Redis service, removed "unused" tools from the healthcheck, changed some ports, moved the Redis volume) and deployed it straight to the host with `docker compose up -d`. No CI checks the Compose files. The files exactly as deployed are in `skills/incident-compose/broken/`.

## What the runbook says the stack must look like
- Three services in Compose project **`visits`**: `proxy` (nginx), `api` (visits-api) and `cache` (Redis). Images: `nginx:1.27.3-alpine`, `python:3.12.8-slim`, `redis:7.4.1-alpine`.
- The app is `skills/incident-compose/app/server.py` (standard library only, mounted read-only into the python image). **The app code is correct: every fault is in the deployment config.** Its docstring lists its env vars and routes.
- From the host, **`http://127.0.0.1:8080`** reaches nginx, and nginx forwards everything except `/nginx-health` to the api.
  - `GET /nginx-health` → 200 `ok` (answered by nginx itself)
  - `GET /healthz` → 200 `{"status": "ok"}` (liveness; never touches Redis)
  - `GET /readyz` → 200 `{"status": "ready", "redis": "PONG"}`
  - `GET /api/visits` → 200 `{"service": "visits-api", "visits": <n>}`, and `n` goes up by exactly 1 per call
- The api's container healthcheck uses **`/healthz`** (liveness), so a Redis blip doesn't take the proxy down with it.
- **The visit count must survive a redeploy** (`docker compose down` without `-v`, then `docker compose up -d`). It is business data.
- Redis is internal: nothing outside the Compose network needs to reach it.

## What the reviewer knows
There are **exactly 5 independent faults** in `broken/` (4 in `compose.yaml`, 1 in `nginx/default.conf`). Each one produces a *different* symptom, and they surface one after another: you only see the next once the previous is fixed. The fifth only shows up after a redeploy. Find each with evidence (`docker compose ps`, `logs`, `exec`, `port`, `config`, `docker inspect`, `curl -v`), not by guessing.

(Publishing Redis on host port 6379 is a security smell, not one of the 5 faults: it "works". You remove it during hardening.)

## Rules
- Leave `broken/` and `app/` byte-for-byte unchanged. Copy `broken/` to `compose/` and fix there.
- One commit per fault; the commit message names the symptom (e.g. `fix: <symptom> caused by <root cause>`).
- Write it up in `INCIDENT.md` as a blameless postmortem.
