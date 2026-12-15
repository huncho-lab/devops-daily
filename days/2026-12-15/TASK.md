# React + Chart.js level 3: a live release board (Server-Sent Events with reconnect + dedupe, one container image for staging and prod, nginx caching/SSE/security headers, Playwright against the container)

- **Date:** 2026-12-15 (Tuesday)
- **Track:** Skills track, day 23 (topic: **React + Chart.js dashboard**, level 3. Day 4 on 20 Nov read a static fixture, day 13 on 5 Dec polled a flaky paginated API with Axios. Today the data is **pushed** to the browser, and you ship the dashboard the way a DevOps team would: one container image, configured at start-up, behind nginx)
- **Estimated time:** ~5 hours: first push 10 min, setup 20 min, C1 70 min, C2 100 min, C3 100 min
- **Branch:** `task/2026-12-15`
- **Work folder:** `skills/release-board/` (plus `.github/workflows/release-board.yml` at the repo root)

Same short format as the last days: 10 criteria. **If you only have 2 hours, do the first push and C1** (pure JavaScript, one file and its tests, no browser, no Docker). That is a complete, reviewable result. No account, card or token: a Codespace is enough (it has Node, Python and Docker), and GitHub Actions runs everything graded.

## Goal

During a release, the on-call engineer wants one screen: which version is live in each environment, what is deploying right now, which alerts are firing, and how the day is going (change failure rate, deploy duration, time to resolve). A deploy bot pushes those events as a **Server-Sent Events** stream (`api/stream.py`, given). The stream is realistic: it drops your connection every 20 events, and when the browser reconnects it re-sends the last 2 events (at-least-once delivery). Some events are malformed.

You build:

1. `board.js`: pure logic that turns frames into board state (dedupe, validate, apply), with exact numbers.
2. `stream.js` + a React UI (`useReducer`), with a Chart.js chart of deploys per hour.
3. A container: multi-stage build, nginx-unprivileged, **runtime** config (`/config.js` written at start-up from `ENV_NAME`), cache headers, a CSP, and an `/api/` proxy that doesn't buffer SSE.
4. Proof in CI: the **same image Id** runs as staging and as prod, headers are checked, and Playwright reads the exact numbers from the running container.

## Why it matters for DevOps jobs

"Build once, deploy many" (no rebuild per environment) is a standard interview topic, and frontends are where teams most often get it wrong (`VITE_*`/`REACT_APP_*` variables are baked into the bundle at build time). Cache headers for hashed assets vs `index.html`, an nginx proxy silently buffering a streaming response, and the `add_header` inheritance trap are real production bugs. At-least-once delivery with dedupe by id is the same idea as the SQS and Pub/Sub days (9 and 11 Dec), now in the browser. And the board's numbers (change failure rate, deploy duration, time to restore) are DORA metrics, which the AGCO posting's "monitoring" line is about.

## What you are given (don't edit; `SHA256SUMS` checks them)

```
skills/release-board/
  api/stream.py          the SSE server, Python stdlib (read its docstring: endpoints, frame format, resume, settings)
  api/test_stream.py     its 10 tests: python3 -m unittest discover -s api -v  (from skills/release-board)
  fixtures/events.jsonl  63 events, 7 of them invalid (one per field)
  fixtures/recording.json  the 69 frames a client received with CHAOS_DROP_EVERY=20, REPLAY_OVERLAP=2
  fixtures/README.md     what the two fixtures are
  SHA256SUMS             run from skills/release-board/: sha256sum -c SHA256SUMS
  skeleton/              TODO-only files: src/lib/{board,stream}.js + tests, 5 components + test, App.jsx, board.css,
                         public/config.js, vite.config.js, playwright.config.js, e2e/board.spec.js,
                         docker/{Dockerfile,dockerignore,nginx.conf,40-runtime-config.sh}, compose.yaml,
                         scripts/check-headers.sh, release-board.yml, gitignore, README.md
```

SHA256SUMS itself has sha256 `f40821f6d6bdf7b853b8c7c6d2a1db852cdd17cdc34f9e8ef90eed2bdbe56bdc`.

## Event contract (`parseEvent(id, data)`)

A frame is `{ id, data }`, both strings (what `MessageEvent.lastEventId` and `MessageEvent.data` give you). Check in this order; the first failure throws `Error('<field>: <why>')`:

| Field | Rule |
|---|---|
| `id` | the frame id matches `^[1-9][0-9]*$` (`"0"`, `"01"`, `"abc"` are invalid) |
| `json` | `data` parses with `JSON.parse` and is a plain object (not an array, not null) |
| `type` | one of `deploy_started`, `deploy_finished`, `alert_firing`, `alert_resolved`, `heartbeat` |
| `ts` | matches `^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$` **and** is a real UTC date-time (`2026-02-30T10:00:00Z` and `...:61Z` are invalid; hint: build a `Date` and compare its ISO string without milliseconds) |
| `service` | all types except heartbeat: `^[a-z][a-z0-9-]{1,30}$` |
| `env` | all types except heartbeat: exactly `staging` or `prod` |
| `version` | `deploy_*` only: `^\d+\.\d+\.\d+$` (`v2.4.1` and `1.2` are invalid) |
| `ok` | `deploy_finished` only: a JSON boolean (the string `"true"` is invalid) |
| `alert` | `alert_*` only: `^[A-Z][A-Za-z0-9]{2,63}$` |
| `severity` | `alert_firing` only: exactly `page` or `ticket` |

Return a **new** object `{ id: <number>, type, ts }` plus only the fields that type uses (extra keys in the JSON are dropped).

The 7 invalid lines of `events.jsonl` (= SSE ids) and their field: 17 `env` (qa), 23 `version` (v2.4.1), 31 `type` (rollback), 36 `ts` (:61), 44 `ok` ("true"), 45 `json` (truncated), 59 `severity` (critical).

## Board rules and exact numbers

`reduce(state, frame)`, in this order:

1. `received + 1`.
2. If the frame's numeric id is `<= lastId` → `duplicates + 1`, **nothing else changes** (an already-seen invalid frame is a duplicate too).
3. `lastId = id`. Parse. Invalid → `invalid + 1`, `invalidByField[field] + 1`. Done.
4. Valid → `applied + 1`, `firstTs` (first applied ts), `lastTs` (latest applied ts). `heartbeat` does nothing else.
5. Per cell (`service` + `env`, created on its first valid non-heartbeat event):
   - `deploy_started`: `pending = { version, ts }` (replaces any earlier pending).
   - `deploy_finished`: if `pending` has the same version → record a deploy `{ ok, durationS = finished ts − started ts }`; `ok` → `live = version`; `lastResult = ok ? 'ok' : 'failed'`; `pending = null`. Otherwise → `orphans + 1`, nothing else.
   - `alert_firing`: if that alert name is already firing in the cell → no-op (a re-fire). Else it fires `{ severity, since: ts }`.
   - `alert_resolved`: if it's firing → remove it and record `(ts − since)` in minutes. Otherwise → `orphans + 1`.
6. Cell status, first that applies: `PAGE` (a `page` alert firing) > `DEPLOYING` (pending) > `FAILED` (lastResult failed) > `WARN` (a `ticket` alert firing) > `OK` (live set) > `UNKNOWN`.

`summary(state)`: `changeFailureRatePct` = failed / finished deploys × 100, 1 decimal (null if none); `deployDurationMedianS` = median of `durationS` (even count → mean of the middle two; null if none); `mttrMinutes` = mean of the resolved minutes, 1 decimal (null if none); `openAlerts` / `openPages` = firing at the end.

**Expected for `processFrames(recording)`** (checked against a private reference implementation):

| Key | Value |
|---|---|
| received / duplicates / invalid / applied / orphans | 69 / 6 / 7 / 56 / 2 |
| invalidByField | `{ env: 1, json: 1, ok: 1, severity: 1, ts: 1, type: 1, version: 1 }` |
| deploys | `{ total: 16, ok: 13, failed: 3 }` |
| changeFailureRatePct / deployDurationMedianS / mttrMinutes | 18.8 / 97.5 / 15 |
| openAlerts / openPages / lastEventTs | 2 / 1 / `2026-12-14T11:06:00Z` |
| deploysPerHour | 08:00 ok 8 failed 1, 09:00 4/1, 10:00 1/1, 11:00 0/0 (hours as `2026-12-14THH:00:00Z`) |

| service | env | live | pending | status | alerts |
|---|---|---|---|---|---|
| dealer-portal | prod | 4.1.1 | – | PAGE | PortalDown |
| dealer-portal | staging | 4.1.1 | – | OK | – |
| telemetry-ingest | prod | 1.9.0 | – | FAILED | – |
| telemetry-ingest | staging | 1.9.0 | – | OK | – |
| tractor-api | prod | 2.4.1 | 2.5.0 | DEPLOYING | – |
| tractor-api | staging | 2.5.0 | – | WARN | ApiHighLatency |

(In `boardRows()` an empty pending is `null` and alerts are an array; "–" is only how the UI shows them.) `events.jsonl` fed as frames with ids 1..63 gives the same board with `received 63, duplicates 0`.

Worth noticing before you code: why is `telemetry-ingest staging` still on 1.9.0 when a `deploy_finished 1.9.1 ok` arrives at 10:05? And why is `tractor-api prod` on 2.4.1 and not 2.4.0?

## UI contract (data-testids, exact texts for the full recording)

| testid | text |
|---|---|
| `env-banner` | `Environment: staging` / `Environment: prod` (from `/config.js`, never from the build) |
| `stream-status` | `connecting`, `live`, `reconnecting`, `complete` (after `event: end`) or `error` |
| `stream-reconnects`, `stream-last-id` | a number; the last id (`63` at the end) |
| `kpi-applied` / `kpi-duplicates` / `kpi-invalid` | `56` / `6` / `7` |
| `kpi-deploys` / `kpi-cfr` | `16 (3 failed)` / `18.8%` |
| `kpi-median` / `kpi-mttr` / `kpi-open` | `97.5 s` / `15.0 min` / `2 (1 page)` |
| `row-<service>-<env>` with cells `live`, `pending`, `status`, `alerts` | the board table above |

## First push (10 min, no code): criterion 0

On GitHub, switch to `task/2026-12-15`, open `days/2026-12-15/NOTES.md`, click the pencil, fill in the 3 top lines and commit to that branch. If something fails, paste the error in Agent Hub; that counts.

## Setup (20 min)

1. **Codespace (recommended):** repo page → **Code** → **Codespaces** → create on `task/2026-12-15`. Stop it when you're done.
2. Check the given server: `cd skills/release-board && sha256sum -c SHA256SUMS && python3 -m unittest discover -s api -v`. Then `CHAOS_DROP_EVERY=20 DELAY_MS=200 python3 api/stream.py` and in a second terminal `curl -N localhost:8787/api/events`: watch it stop after 20, then `curl -N -H 'Last-Event-ID: 20' localhost:8787/api/events` and see ids 19 and 20 again. Fill the **Predictions** in NOTES.md.
3. `node -v` must be **20.19+ or 22.12+**. Scaffold and add libraries:
   ```bash
   cd skills/release-board
   npm create vite@latest app -- --template react
   cd app && npm install
   npm install chart.js react-chartjs-2
   npm install -D vitest jsdom @testing-library/react @testing-library/jest-dom @playwright/test
   ```
   Add `"test": "vitest run"` and `"e2e": "playwright test"` to `package.json` scripts.
4. Move the skeleton: `src/`, `public/config.js`, `vite.config.js`, `playwright.config.js`, `e2e/` into `app/`; `docker/Dockerfile` → `skills/release-board/Dockerfile`, `docker/dockerignore` → `skills/release-board/.dockerignore`, the other two `docker/` files → `skills/release-board/docker/`; `compose.yaml`, `scripts/` → `skills/release-board/`; `gitignore` → `.gitignore`; `release-board.yml` → `.github/workflows/`; `README.md` → `skills/release-board/README.md`. Delete `skeleton/`. `chmod 755` the two `.sh` files.

## Plan

### C1, pass line (70 min): the logic
1. (35 min) `parseEvent`, `initialState`, `reduce`, `processFrames`.
2. (15 min) `boardRows`, `summary`, `deploysPerHour`.
3. (20 min) Tests against the tables above. `npm test` green, `npm run lint` clean.

### C2 (100 min): live in the browser
4. (25 min) `stream.js` + its tests with a fake EventSource.
5. (45 min) Components, `App.jsx` with `useReducer`, the chart. Run `python3 api/stream.py` with chaos on and `npm run dev`: watch the status go `live → reconnecting → live → … → complete` and the numbers land on the tables.
6. (30 min) Component tests; workflow job `unit`; push, get it green.

### C3 (100 min): ship it like a DevOps team
7. (30 min) Dockerfile, `.dockerignore`, `40-runtime-config.sh`, `nginx.conf`. `docker build -t release-board:ci .` then `docker run --rm -e ENV_NAME=qa release-board:ci` (must fail) and with `staging` (must serve).
8. (20 min) `compose.yaml` + `check-headers.sh`. First try once **without** `proxy_buffering off` and note what `sse_unbuffered` and the browser do.
9. (25 min) Playwright specs; job `e2e`.
10. (25 min) README.

## Acceptance criteria (paths relative to `skills/release-board/`; "in CI" = the latest run of `release-board.yml` on `task/2026-12-15`)

**First push**
- [ ] 0. `days/2026-12-15/NOTES.md` has the 3 top lines filled in (or an error pasted in Agent Hub), committed by you and pushed.

**C1, pass line**
- [ ] 1. `app/` is a Vite React app with `package.json` + `package-lock.json` committed (chart.js, react-chartjs-2 deps; vitest, jsdom, @testing-library/react, @playwright/test devDeps; scripts dev/build/preview/lint/test/e2e). `app/src/lib/board.js` imports nothing and exports `parseEvent`, `initialState`, `reduce`, `processFrames`, `boardRows`, `summary`, `deploysPerHour`. `parseEvent` follows the event contract: the 7 invalid lines → the 7 field prefixes; also `id` `"0"`/`"01"`/`"abc"` → `id:`, `ts` `2026-02-30T10:00:00Z` → `ts:`, version `"1.2"` → `version:`, alert `"apiDown"` → `alert:`; a heartbeat with extra keys → exactly `{ id, type, ts }`; input never mutated.
- [ ] 2. `processFrames(recording)` gives exactly the summary, the 6 rows and `deploysPerHour` above; `events.jsonl` as frames 1..63 → duplicates 0, same rows; reducing in two halves frame by frame `toEqual` processing all at once; a deep-frozen recording works (no mutation); `[]` → received 0, rows `[]`, `deploysPerHour` `[]`, `changeFailureRatePct` and `mttrMinutes` null. `board.test.js` has 12+ tests on the real fixtures; `npm test` green and `npm run lint` exits 0.

**C2, live in the browser**
- [ ] 3. `app/src/lib/stream.js` exports `connect(url, { onFrame, onStatus }, { EventSourceImpl })` following the skeleton's rules (status `connecting` first; `live` on open; `reconnecting` + reconnect count on error while CONNECTING; `error` when CLOSED; named event `end` → close + `complete`; returns a close function). `stream.test.js` has 6+ tests with a fake EventSource (no network).
- [ ] 4. UI: `EnvBanner`, `StatusPill`, `KpiTiles`, `BoardTable` (real table with caption and `th scope`), `DeploysChart` (stacked ok/failed per hour, only the Chart.js pieces you use registered, wrapper `role="img"` with an `aria-label` containing `16 deploys, 3 failed`); `App.jsx` uses `useReducer` with your `reduce` and opens exactly one stream (also under StrictMode); all data-testids and texts of the UI contract; null → `–`. 3+ component tests (chart mocked): KpiTiles' 8 texts, the `tractor-api prod` row, EnvBanner with and without config. 25+ tests in total, all green.
- [ ] 5. `.github/workflows/release-board.yml`: push to `task/**` with a paths filter + `workflow_dispatch`, `permissions: contents: read`, concurrency per workflow + ref, every `uses:` pinned to a full SHA with a version comment. Job `unit` (`ubuntu-24.04`, timeout ≤ 15): `sha256sum -c SHA256SUMS`, the 10 given API tests, setup-node 22 with npm cache on `app/package-lock.json`, `npm ci`, lint, test, build, gzipped `dist/assets/*.js` total printed and enforced ≤ 200 KB, `shellcheck scripts/*.sh docker/*.sh` clean.

**C3, ship it**
- [ ] 6. `Dockerfile` multi-stage: `node:22.<minor>.<patch>-alpine` build stage (lock file copied and `npm ci` before the sources) → `nginxinc/nginx-unprivileged:<exact version>-alpine` (no Node in the final image), `USER 101`, `EXPOSE 8080`, 3 OCI labels incl. revision from an ARG, `HEALTHCHECK` on `/healthz`; allowlist `.dockerignore` (no `node_modules`/`dist` in the context). `docker/40-runtime-config.sh` (POSIX sh, 100755): `ENV_NAME` must be `staging` or `prod` (else `config: ENV_NAME must be staging or prod` on stderr and the container exits non-zero), `STREAM_URL` defaults to `/api/events` and must start with `/`, writes `window.__CONFIG__` to the file nginx serves as `/config.js`. No `VITE_` env variable decides the environment. In CI: image size printed and ≤ 80 MB; `docker run -e ENV_NAME=qa` exits non-zero (asserted).
- [ ] 7. `docker/nginx.conf`: SPA fallback; `/healthz`; `/config.js` `no-store`; `/assets/` `public, max-age=31536000, immutable`; `index.html` `no-cache`; `/api/` proxied to the stream service with HTTP/1.1, `Connection ""`, `proxy_buffering off`, a long read timeout; on **every** response a CSP with `connect-src 'self'` and `frame-ancestors 'none'`, `X-Content-Type-Options: nosniff`, `Referrer-Policy`. `scripts/check-headers.sh <base-url>` (100755, shellcheck clean): no arg → exit 2; the 6 checks of the skeleton, all always run; last line `check-headers: n/6 passed`; exit 0 only at 6/6. In CI: 6/6.
- [ ] 8. `compose.yaml`: `stream` (pinned python slim, read-only mounts of `api/` + `fixtures/`, `HOST=0.0.0.0`, `CHAOS_DROP_EVERY=20`, `REPLAY_OVERLAP=2`, `DELAY_MS=20`, healthcheck, no published port) + `web` (`release-board:ci`, `127.0.0.1:8080:8080`, `ENV_NAME` required via `${ENV_NAME:?…}`, `read_only` + tmpfs, `cap_drop: [ALL]`, `no-new-privileges`, `depends_on` healthy, healthcheck, memory limit, log rotation). Job `e2e` (`needs: unit`, `ubuntu-24.04`, timeout ≤ 20): build the image **once**, `compose up -d --wait` with `ENV_NAME=staging`, check-headers 6/6, Playwright (chromium, retries 0, `BASE_URL` against the container) with 5+ specs: the 8 KPI texts; the 6 rows; reconnects ≥ 1 with duplicates `6` and status `complete`; the env banner = `EXPECT_ENV`; at 375×812 no horizontal scroll and the tiles in one column. Then `web` recreated with `ENV_NAME=prod`: the running container's image Id equals the built one (asserted, both printed) and the banner spec passes with `EXPECT_ENV=prod`. `if: always()`: compose ps + logs of both services, upload `playwright-report`, `compose down -v`. Step summary table (API tests, unit tests, gzipped KB, image MB, qa refused, check-headers, e2e passed/total, reconnects, same image Id). Latest run: both jobs green.
- [ ] 9. README has every skeleton section in your own words (badge, Mermaid, how to run, desktop + 375 px screenshots, the numbers, at-least-once delivery, build once deploy many, nginx caching/SSE/headers table, 2+ CI runs with links, 3 "what I learned"); `skeleton/` is gone; `sha256sum -c SHA256SUMS` passes; scripts are 100755; no `node_modules`, `dist`, `test-results`, `playwright-report`, `__pycache__` or `.env` committed; 3+ commits of your own.

## Hints and unstick table

| Stuck on | Look at |
|---|---|
| Valid date check without a library | `const d = new Date(ts); !isNaN(d) && d.toISOString().replace('.000Z', 'Z') === ts`. `Date` rolls `02-30` over to `03-02`, so the strings differ. |
| Median | Sort a **copy** (`[...xs].sort((a, b) => a - b)`); the default sort compares strings. |
| `toEqual` fails on state | Keep the state plain JSON (objects and arrays, no `Map`/`Set`), so tests can compare and React can tell it changed. |
| Deep freeze in a test | A small recursive `Object.freeze`; then any `push` or assignment in your code throws in strict mode, which is exactly the bug you want to find. |
| Importing the fixture | `import recording from '../../../fixtures/recording.json'` works in Vitest; for `events.jsonl` use `readFileSync(new URL('../../../fixtures/events.jsonl', import.meta.url), 'utf8')`. |
| `end` never arrives in your handler | It's a **named** event: `es.addEventListener('end', …)`, not `onmessage`. |
| Two streams in dev | React StrictMode mounts, unmounts and mounts again. If your effect returns the close function, the first stream is closed. The server log shows one line per connection. |
| The browser reconnects but you get ids 19 and 20 twice | Working as intended: the server replays 2. Your reducer drops them (`duplicates`). |
| Status stuck on `reconnecting` | After `end` you must `close()`, or the browser reconnects forever (the server would replay 62 and 63 and end again). |
| `sse_unbuffered` fails, the board fills in one go at the end | nginx buffers proxied responses by default. `proxy_buffering off` in `location /api/` (the server also sends `X-Accel-Buffering: no`, but check what your config does without it). |
| `X-Content-Type-Options` missing on assets | An `add_header` inside a `location` replaces **all** `add_header`s from `server`. Repeat them, or use `include` of a shared snippet file. |
| `/config.js` can't be written | The image's html directory belongs to root and the container runs as uid 101 with a read-only root filesystem. Write to `/tmp/config.js` (tmpfs) and serve it with `location = /config.js { alias /tmp/config.js; }`. |
| Container exits at once with ENV_NAME=staging | `docker logs`: a failing script in `/docker-entrypoint.d/` stops the start. Check the shebang is `#!/bin/sh` (no bash in alpine) and the file is executable in the image. |
| CSP blocks something | The browser console names the directive. Vite's production build has no inline scripts; `/config.js` is a file, so `script-src 'self'` is fine. |
| Same image Id | `docker image inspect -f '{{.Id}}' release-board:ci` after the build vs `docker inspect -f '{{.Image}}' $(docker compose ps -q web)` after recreating with prod. |
| Playwright can't reach the container | `docker compose up -d --wait` waits for health checks; `curl -fsS 127.0.0.1:8080/healthz` before `npx playwright test`. |
| One column at 375 px | `grid-template-columns: repeat(auto-fit, minmax(160px, 1fr))` and the table inside `overflow-x: auto`. In the spec: all 8 tiles' `boundingBox().x` equal. |
| Finding a SHA for an action | The action's Releases page → tag → full commit SHA; write `# vX.Y.Z` after it. |

The given server, its tests and the recording were run locally (the recording was produced by a real client against `stream.py`), and every number above was checked against a private reference implementation. The Dockerfile/nginx/Playwright parts have no reference run on a GitHub runner yet; if something given fails there, paste the step log in Agent Hub, which counts.

## Stretch goals (not graded)

- A `?env=prod` filter and a "time since last deploy" column that ticks every second without re-rendering the whole table.
- Lighthouse CI against the container (accessibility ≥ 95).
- Sign the image with cosign keyless in a separate job and verify it before `compose up`.
- Replace the SSE server's `id <= lastId` assumption: what would you need if two bots published to the same stream?

## Resources (official docs)

- Server-Sent Events (format, `Last-Event-ID`, `retry`): https://html.spec.whatwg.org/multipage/server-sent-events.html and https://developer.mozilla.org/en-US/docs/Web/API/EventSource
- React `useReducer`, `useEffect` cleanup, StrictMode: https://react.dev/reference/react/useReducer, https://react.dev/reference/react/useEffect, https://react.dev/reference/react/StrictMode
- Vite (scaffolding, env variables are build-time, proxy): https://vite.dev/guide/, https://vite.dev/guide/env-and-mode, https://vite.dev/config/server-options#server-proxy
- Chart.js (stacked bars, tree-shaking registration): https://www.chartjs.org/docs/latest/charts/bar.html, https://www.chartjs.org/docs/latest/getting-started/integration.html; react-chartjs-2: https://react-chartjs-2.js.org/
- Vitest + Testing Library: https://vitest.dev/guide/, https://testing-library.com/docs/react-testing-library/intro/
- Playwright (config, viewport, assertions): https://playwright.dev/docs/test-configuration, https://playwright.dev/docs/test-assertions
- Dockerfile reference + multi-stage builds: https://docs.docker.com/reference/dockerfile/, https://docs.docker.com/build/building/multi-stage/; `.dockerignore`: https://docs.docker.com/build/concepts/context/#dockerignore-files
- nginx-unprivileged image: https://github.com/nginx/docker-nginx-unprivileged; official nginx image (`/docker-entrypoint.d`): https://hub.docker.com/_/nginx
- nginx: `add_header` (inheritance), proxy module (`proxy_buffering`, `proxy_http_version`, `proxy_read_timeout`): https://nginx.org/en/docs/http/ngx_http_headers_module.html, https://nginx.org/en/docs/http/ngx_http_proxy_module.html
- HTTP caching and `immutable`: https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Caching; CSP: https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/CSP
- Compose file reference (`read_only`, `tmpfs`, `depends_on`, `--wait`): https://docs.docker.com/reference/compose-file/services/, https://docs.docker.com/reference/cli/docker/compose/up/
- DORA metrics: https://dora.dev/guides/dora-metrics-four-keys/
- Workflow syntax, pinning actions, step summary: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax, https://docs.github.com/en/actions/reference/security/secure-use, https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands
- actions/checkout, actions/setup-node, actions/upload-artifact: https://github.com/actions/checkout, https://github.com/actions/setup-node, https://github.com/actions/upload-artifact
- ShellCheck: https://www.shellcheck.net/wiki/
