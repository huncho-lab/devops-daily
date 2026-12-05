# React + Chart.js, level 2: an SLO console that survives a flaky API

- **Date:** 2026-12-05 (Saturday)
- **Track:** Skills track, day 13 (topic: **React + Chart.js dashboard against an API**, level 2: day 4 on 20 Nov computed metrics from a static fixture; today the data comes from a real HTTP API that pages, fails and lies about nothing, and you prove the UI in a real browser in CI)
- **Estimated time:** ~5 hours: **10 min first push**, **20 min setup**, **C1 (70 min)**, **C2 (110 min)**, **C3 (~90 min)**
- **Branch:** `task/2026-12-05`
- **Work folder:** `skills/slo-console/` (you scaffold the Vite app into `skills/slo-console/app/`; the workflow goes to `.github/workflows/` at the repo root)

> **Given, don't edit** (criterion 14 checks the sha256): `skills/slo-console/api/server.py` (slo-api, a small Python stdlib API), `api/test_server.py` (its 12 tests) and everything in `fixtures/`. Read the docstring at the top of `server.py`: it is the API contract. Read `fixtures/README.md` for the story in the data.
>
> Skeleton files in `skills/slo-console/skeleton/` contain only TODO comments describing *what* each file must do. You write every line of JavaScript, JSX, CSS, YAML and Markdown yourself.

## What's new

- **Your strongest skill, pointed at the question an on-call engineer asks first:** "are we inside our SLO, and did a deploy just break it?" You turn per-5-minute request/error/latency buckets into availability, error budget, **multi-window burn rate** (the Google SRE alerting method) and a "suspect deploy" flag.
- **The API is not friendly.** Deploys come in pages (`next_cursor`), and with `CHAOS_EVERY=3` every third request fails with `503 Retry-After: 1`. Your Axios client must retry the right errors (and only those), honour `Retry-After`, back off, and stop when the user switches service (AbortController). That's what "production-ready frontend" means in an interview.
- **Proof in a real browser:** Playwright starts the API (with chaos on) and your production build, then checks exact numbers on screen, a 375 px phone viewport, and the "API is down → Retry" path, all inside GitHub Actions.
- **Browser-only route works.** A Codespace has Node 22 and Python 3. No Docker, no cloud account, no token, no card.
- **Independent of every earlier task.** Branches `task/2026-11-16` to `task/2026-12-04` stay parked: push any time and say `review now task/<date>` in Agent Hub.
- **Days not fitting right now?** One line in Agent Hub, thread *tasks*: `lighter tasks`, `pause until <date>`, `weekends only`. The next brief adapts.

## Goal

```
browser ──► vite preview :4173 (your build) ──/api proxy──► slo-api :8787 (CHAOS_EVERY=3) ──► fixtures/*.json
   │
   └─ App: ?service=checkout&window=6h
        ├─ api.js      Axios client: timeout, retry 502/503/504 + network, Retry-After, backoff, abort, cursor paging
        ├─ slo.js      pure functions: summarize, windowBuckets, burnRate, firstPage, latencySummary, errorRateSeries, suspectDeploys
        └─ components  ServicePicker · StatusBanner · KpiTiles · ErrorRateChart · LatencyChart · DeployTable
```

## Why it matters for DevOps jobs

The AGCO IT DevOps intern posting lists monitoring next to CI/CD and cloud. SLOs and error budgets are how teams decide whether to ship or to fix; burn-rate alerts are how they get paged; "which deploy caused it?" is the first question in every incident. Building the console yourself means you can explain all three with real numbers. The client side (retries, backoff, `Retry-After`, cancellation, pagination) is the same resilience you'd put in any service that calls another service, and Playwright in CI is how teams stop shipping dashboards that only work on the developer's laptop. Your React + Chart.js CV line becomes "built and tested an SLO dashboard against a flaky API, verified end-to-end in CI".

## First push (10 min, no code) → criterion 0

Browser route: on https://github.com/huncho-lab/devops-daily switch to `task/2026-12-05`, open `days/2026-12-05/NOTES.md`, click the pencil, fill the 3 top lines, **Commit changes** to `task/2026-12-05`.

Terminal route:

```bash
git fetch origin && git switch task/2026-12-05
# edit days/2026-12-05/NOTES.md (3 lines at the top)
git add days/2026-12-05/NOTES.md && git commit -m "notes: start 2026-12-05" && git push
```

If anything fails, paste the exact error into Agent Hub (thread *tasks* or *review*). That counts as today's result.

## Setup (20 min)

1. **Codespace (recommended):** repo page → **Code** → **Codespaces** → create on branch `task/2026-12-05`. Stop it when you're done (free monthly quota).
2. Check the given API: `cd skills/slo-console && python3 -m unittest discover -s api -v` (12 tests pass), then `python3 api/server.py` and in a second terminal `curl -s 'localhost:8787/api/deploys?service=checkout&limit=5'`. Follow `next_cursor` by hand once. Try `CHAOS_EVERY=3 python3 api/server.py` and curl `/api/services` three times.
3. `node -v` must be **20.19+ or 22.12+**. Scaffold into `app/` and add the libraries:
   ```bash
   cd skills/slo-console
   npm create vite@latest app -- --template react
   cd app && npm install
   npm install chart.js react-chartjs-2 axios
   npm install -D vitest jsdom @testing-library/react @testing-library/jest-dom @playwright/test
   ```
   Add `"test": "vitest run"` and `"e2e": "playwright test"` to `package.json` scripts.
4. Move the skeleton files (each file's header says where): `skeleton/src/**` → `app/src/**`, `skeleton/vite.config.js` → `app/vite.config.js` (replace Vite's), `skeleton/playwright.config.js` → `app/`, `skeleton/e2e/` → `app/e2e/`, `skeleton/README.md` → `README.md`, `skeleton/slo-console.yml` → `.github/workflows/slo-console.yml` (repo root). Replace Vite's demo `App.jsx`/`App.css`/`index.css` content with yours. Delete `skeleton/` once everything is moved (criterion 14).
5. Fill the "predictions" block in NOTES.md. Then commit `package.json` + `package-lock.json` (check `git status`: no `node_modules/`, `dist/`, `test-results/`, `playwright-report/`).

### Unstick table

| Symptom | Official fix |
|---|---|
| `Vite requires Node.js version 20.19+ or 22.12+` | `nvm install 22 && nvm use 22` |
| `/api/...` returns Vite's `index.html` or 404 in the browser | `server.proxy` (dev) and `preview.proxy` (build preview) in `vite.config.js` must send `/api` to `http://127.0.0.1:8787`, and the API must be running |
| `"category" is not a registered scale` / `"line" is not a registered controller` | Chart.js v4 is tree-shaken: `ChartJS.register(...)` every scale, element, controller and plugin you use (Chart.js docs, *Integration → Bundlers*). Don't import `chart.js/auto` (criterion 10) |
| `HTMLCanvasElement.prototype.getContext not implemented` in Vitest | jsdom has no canvas. In component tests mock the chart: `vi.mock('react-chartjs-2', () => ({ Line: (props) => <div data-testid="chart" aria-label={props['aria-label']} /> }))` |
| `ReferenceError: document is not defined` in component tests | Add `// @vitest-environment jsdom` at the top of the test file (or `test.environment` in the Vite config) |
| Every fetch runs twice in dev | React StrictMode runs effects twice in development on purpose; your AbortController cleanup should cancel the first one (react.dev, *Synchronizing with Effects*) |
| Fake timers and `await` deadlock in retry tests | `vi.useFakeTimers()`, start the promise, then `await vi.advanceTimersByTimeAsync(ms)` (or `vi.runAllTimersAsync()`), then `await` the promise |
| `browserType.launch: Executable doesn't exist` | `npx playwright install --with-deps chromium` (in CI too) |
| Playwright `webServer` times out | Its `url` must be one that answers 200 once ready: `http://127.0.0.1:8787/api/health` for the API, `http://127.0.0.1:4173` for `vite preview` (run `npm run build` first) |
| `refusing to allow ... to create or update workflow` on `git push` | Token lacks the `workflow` scope: use the web editor or a Codespace |

## Data, rules and exact numbers (spec)

Buckets are `{ts, requests, errors, p95_ms}`, 5 minutes each, `ts` = bucket **start**. The data ends at **2026-12-01T18:00:00Z** (= last `ts` + 5 min). Rounding is always `round(x, n) = Math.round(x * 10**n) / 10**n`, applied once, at the end.

All exports of `app/src/lib/slo.js` are **pure** (no React, no network, never mutate their input):

| Export | Returns | Rules |
|---|---|---|
| `round(x, n)` | number | as above |
| `windowBuckets(buckets, windowMinutes)` | array | end = last bucket `ts` + 5 min; keep buckets with `ts ≥ end − window`. Empty input → `[]` |
| `summarize(buckets, sloTarget)` | `{requests, errors, availabilityPct, allowedErrors, budgetConsumedPct, budgetRemainingPct, verdict}` | availability = (1 − errors/requests) × 100, 3 decimals; allowedErrors = requests × (100 − slo) / 100, 1 decimal; consumed = errors / allowed × 100, 1 decimal; remaining = 100 − consumed (unrounded consumed), 1 decimal, may be negative; verdict `BREACHED` if consumed > 100, `AT RISK` if ≥ 50, else `OK`. 0 requests → availability/consumed/remaining `null`, allowed 0, verdict `NO DATA` |
| `burnRate(buckets, sloTarget, endIso, windowMinutes)` | number (2 decimals) or `null` | buckets with `end − window ≤ ts < end`; (errors/requests) ÷ ((100 − slo)/100); 0 requests → `null` |
| `firstPage(buckets, sloTarget, opts?)` | ISO string or `null` | defaults `{longMin: 60, shortMin: 5, threshold: 14.4}`. For each bucket in order, end = its `ts` + 5 min; the first end where **both** burnRate(long) and burnRate(short) are ≥ threshold. Format `YYYY-MM-DDTHH:MM:SSZ` |
| `latencySummary(buckets, latencySloMs)` | `{worstP95Ms, bucketsOver, compliancePct}` | ignore buckets with `p95_ms === null`; over = `p95_ms > slo`; compliance = (valid − over)/valid × 100, 1 decimal; no valid buckets → `{null, 0, null}` |
| `errorRateSeries(buckets)` | `[{ts, pct}]` | errors/requests × 100, 2 decimals; 0 requests → `pct: null` (a gap, not a zero) |
| `suspectDeploys(deploys, buckets, sloTarget, opts?)` | `[{...deploy, burn, suspect}]` | defaults `{lookaheadMin: 15, threshold: 10}`. Buckets with `deployed_at ≤ ts < deployed_at + lookahead`; burn = same formula as burnRate, 2 decimals; suspect = burn ≥ threshold. No requests in that span → `burn: null, suspect: null`. Same order as the input |

Expected values on the fixtures (criteria 2–4 and 12 use these):

| Case | Result |
|---|---|
| checkout, 6h, slo 99.5 | requests 86845, errors 1558, availability **98.206**, allowed **434.2**, consumed **358.8**, remaining **−258.8**, **BREACHED** |
| checkout, 1h (`windowBuckets(…, 60)`) | 12 buckets, requests 14743, errors 35, availability **99.763**, allowed **73.7**, consumed **47.5**, **OK** |
| catalog, 6h, slo 99.0 | availability **99.305**, allowed **566.9**, consumed **69.5**, **AT RISK** |
| catalog, 1h | availability **99.442**, allowed **95.1**, consumed **55.8**, **AT RISK** |
| search, 6h, slo 99.9 | availability **99.943**, allowed **144.7**, consumed **56.7**, **AT RISK** |
| burnRate at `2026-12-01T18:00:00Z`, 60 min | checkout **0.47**, catalog **0.56**, search **0.59**; checkout 5 min → **0** |
| burnRate checkout, end `2026-12-01T15:00:00Z` | 60 min **15.41**, 5 min **53.89** |
| firstPage | checkout **`2026-12-01T15:00:00Z`**; catalog and search **`null`** |
| latencySummary 6h | checkout `{905, 6, 91.7}`; catalog `{512, 3, 95.8}` (the gap is ignored: 71 valid buckets); search `{265, 1, 98.6}`; checkout 1h `{206, 0, 100}` |
| errorRateSeries | checkout: 72 points, first three pcts `0.45, 0, 0.24`, max **27.41**; catalog: index 52 (`16:20`) is `null` |
| suspectDeploys, checkout (13 deploys) | only **1.8.0** suspect (burn **43.29**, buckets 14:40/14:45/14:50 — not 14:35: it started *before* the deploy); 1.7.3 → 0.66, 1.8.1 → 0.61, 1.8.2 → 0.54, 1.8.3 → 0.43, all false; the 8 deploys before 1 Dec → `burn: null, suspect: null` |
| suspectDeploys, catalog / search | catalog 2.4.0 → 0.49, 2.4.1 → 0.37; search 0.9.2 → 1.66; none suspect |

`app/src/lib/api.js` contract:

| Export | Behaviour |
|---|---|
| `createClient({baseURL = '/api', timeout = 3000, retries = 3, baseDelayMs = 250, onRetry, adapter})` | one Axios instance (`axios.create`); `adapter` is passed through so tests can fake the network without a server |
| `client.getJson(path, {params, signal})` | returns `response.data`. **Retries** on a network error, a timeout, or HTTP **502/503/504**, at most `retries` times (so ≤ 4 attempts). Wait = `Retry-After` × 1000 ms if the header is present, else `baseDelayMs × 2^(attempt−1)` (250, 500, 1000). Calls `onRetry({attempt, status, delayMs})` before each wait. **No retry** on any other status (400, 404, 500 …) or on a cancelled request. Giving up throws an `Error` whose message is `GET <path> failed after <n> attempts: <status or error code>`; a non-retryable HTTP error throws immediately with the server's `error` field in the message |
| `fetchServices(client)`, `fetchMetrics(client, service, {signal})` | thin wrappers returning `services` / `buckets` |
| `fetchAllDeploys(client, service, {limit = 10, signal})` | follows `next_cursor` until `null`, concatenating pages in order; throws after 20 pages (loop guard) |

UI contract (Playwright checks these `data-testid`s and exact texts):

| testid | Text for `?service=checkout&window=6h` | For `?service=catalog&window=1h` |
|---|---|---|
| `kpi-availability` | `98.206%` | `99.442%` |
| `kpi-budget` | `358.8%` | `55.8%` |
| `kpi-verdict` | `BREACHED` | `AT RISK` |
| `kpi-burn` (1h burn rate at the data end; always 60 min, whatever the window) | `0.47x` | `0.56x` |
| `kpi-p95` (worst bucket p95 in the window) | `905 ms` | `306 ms` |
| `first-page` (over the whole 6 h) | `2026-12-01T15:00:00Z` | `none` |
| `deploy-row` (count) | 13 | 7 |
| `suspect` (count, inside the 1.8.0 row) | 1 | 0 |

Plus `status-banner` (loading / retrying / error text) and a button named **Retry** in the error state.

## Plan (timed)

| Time | Block | What you do | Criteria | Push? |
|---|---|---|---|---|
| 0:00–0:10 | First push | NOTES.md, 3 lines | 0 | yes |
| 0:10–0:30 | Setup | Try the API, scaffold Vite, move skeleton files, predictions | – | yes |
| 0:30–1:40 | C1 | `slo.js` + `slo.test.js` until every number in the spec table matches | 1–4 | **yes: pass line** |
| 1:40–2:30 | C2a | `api.js` + `api.test.js` (fake adapter + fake timers) | 5, 6 | yes |
| 2:30–3:30 | C2b | Components, `App.jsx` (URL state, abort on switch), CSS, component tests; click through with `CHAOS_EVERY=3` | 7, 8, 9 | yes |
| 3:30–4:30 | C3a | `vite.config.js` proxies, Playwright config + 5 specs locally, then the workflow until green | 10, 11, 12, 13 | yes (≥ 2 runs) |
| 4:30–5:00 | C3b | README every section (3 runs in the results table), clean-up | 14 | yes |

**Stop rule:** at 20:45, commit and push whatever you have. The review at 21:12 grades what is on the branch and its Actions runs.

## Acceptance criteria (the evening review grades exactly these)

Paths are relative to `skills/slo-console/` unless they start with `.github/` or `days/`. "In CI" = the latest run of `.github/workflows/slo-console.yml` on `task/2026-12-05`. "The spec" = the tables above.

**First push**
- [ ] **0.** `days/2026-12-05/NOTES.md` has the 3 top lines filled in (or an error pasted in Agent Hub), committed by you and pushed.

**C1, pass line (pure SLO logic)**
- [ ] **1.** `app/` is a Vite React app with `package.json` + `package-lock.json` committed; `chart.js`, `react-chartjs-2`, `axios` in `dependencies`; `vitest`, `jsdom`, `@testing-library/react`, `@playwright/test` in `devDependencies`; scripts `dev`, `build`, `preview`, `lint`, `test` (= `vitest run`), `e2e`. `app/src/lib/slo.js` exports the 8 functions in the spec and imports nothing (no React, no Axios).
- [ ] **2.** `summarize` + `windowBuckets` give exactly the 5 summary rows of the spec table (checkout 6h/1h, catalog 6h/1h, search 6h), including `remaining −258.8` and all three verdicts; 0 requests → `NO DATA`; `[]` → `[]`.
- [ ] **3.** `burnRate` gives the 6 values in the spec (incl. checkout 5 min → 0) and `null` for a window without requests; `firstPage` → `2026-12-01T15:00:00Z` for checkout and `null` for catalog and search; a custom threshold works: `firstPage(checkout, 99.5, {threshold: 20})` → `null` (the 1 h burn peaks below 20).
- [ ] **4.** `latencySummary`, `errorRateSeries` and `suspectDeploys` match the spec rows (catalog gap ignored / `null`; only 1.8.0 suspect with burn 43.29; pre-window deploys `null`). `slo.test.js` loads the real fixtures, has **12+ tests**, and one test proves no function mutates its input (e.g. `structuredClone` before, `toEqual` after). `npm test` passes.

**C2, resilient client + the console**
- [ ] **5.** `api.test.js` (8+ tests, a fake `adapter`, fake timers, no real network): 503 twice then 200 → data, 3 calls, `onRetry` called twice with delays 250 and 500; `Retry-After: 1` → delay 1000; network error retried; 4 × 503 → throws `GET /services failed after 4 attempts: 503`; 404 and 500 → exactly 1 call; an aborted signal → rejects without retrying.
- [ ] **6.** `fetchAllDeploys` test: with a fake adapter serving 2 pages it returns the concatenation in order and sends the cursor from page 1 to page 2; with a page that always returns a `next_cursor` it throws after 20 pages.
- [ ] **7.** The console renders the UI contract table: `ServicePicker` (the 3 services from `/api/services`), window toggle `1h | 6h`, `KpiTiles` (5 testids), `ErrorRateChart` (error % per bucket with gaps as gaps, a dashed line at the allowed error % `100 − slo`, and the in-window deploys marked), `LatencyChart` (p95 + a dashed latency-SLO line), `DeployTable` (version, time, author, commit, burn or `–`, a `suspect` badge). `?service=` and `?window=` are read on load, updated on change (no reload), and invalid values fall back to `checkout` / `6h`.
- [ ] **8.** States: `status-banner` shows loading, `Retrying (n/3)…` while retries happen, and on failure the error message plus a **Retry** button that refetches. Switching service aborts the in-flight requests (AbortController in the effect cleanup) so old data never overwrites new.
- [ ] **9.** Component tests (`@testing-library/react`, 3+ tests, chart mocked): `KpiTiles` shows the exact checkout 6h strings; `DeployTable` renders 1 `suspect` badge in the 1.8.0 row for the checkout data; `StatusBanner` shows the retry text and a working Retry button (`onRetry` called once on click). `npm test` total ≥ 23 tests, all green; `npm run lint` exits 0.

**C3, proven in a real browser, in CI**
- [ ] **10.** Charts: only the Chart.js pieces you use are registered (`ChartJS.register(...)`; no `chart.js/auto` anywhere); each chart has `role="img"` and an `aria-label` that states the key number (e.g. max error rate, worst p95). `app/vite.config.js` proxies `/api` → `http://127.0.0.1:8787` in **both** `server` and `preview`.
- [ ] **11.** `app/playwright.config.js`: chromium only, `webServer` array starting slo-api with **`CHAOS_EVERY=3`** (ready URL `/api/health`) and `vite preview` on 4173, `retries: 0`, trace/screenshot on failure, HTML reporter. `app/e2e/console.spec.js` has **5+ tests**: (a) checkout 6h exact texts + 13 rows + 1 suspect; (b) `?service=catalog&window=1h` exact texts + 7 rows + 0 suspects; (c) at least one `503` response observed (`page.on('response')`) and the UI still shows checkout's exact KPIs; (d) all `/api/**` aborted with `page.route` → error banner + Retry, then unroute, click Retry → KPIs appear; (e) 375×812 viewport: `document.documentElement.scrollWidth ≤ 375` and the KPI tiles stack in one column.
- [ ] **12.** `.github/workflows/slo-console.yml`: `push` to `task/**` with a `paths` filter (`skills/slo-console/**` + the workflow file) and `workflow_dispatch`; `permissions: contents: read`; `concurrency` per ref with cancel-in-progress; exact runner labels (`ubuntu-24.04`), `timeout-minutes` ≤ 15 per job; every `uses:` pinned to a 40-char SHA with a `# vX.Y.Z` comment; `setup-node` 22 with npm cache keyed on `app/package-lock.json`. Job **`unit`**: API unittests, `npm ci`, lint, `npm test`, build, and a bundle budget step that prints the total **gzipped** size of `dist/assets/*.js` and fails if it is over **200 KB**. Job **`e2e`** (`needs: unit`): `npx playwright install --with-deps chromium`, `npm run build`, `npx playwright test`, and an `if: always()` upload of `playwright-report/` as an artifact.
- [ ] **13.** `$GITHUB_STEP_SUMMARY` has a table: API tests, unit tests passed, lint, gzipped JS KB vs budget, e2e passed/total, number of 503s the e2e run survived (print it from the test, e.g. a `console.log` you grep, or a JSON file). The latest run: both jobs green.

**Docs and hygiene**
- [ ] **14.** `README.md` has every section of its skeleton: badge, Mermaid diagram (browser → preview → proxy → API), how to run (API, dev, tests, e2e), screenshot (committed PNG, desktop + 375 px), a "numbers" section explaining availability vs error budget vs burn rate **with the checkout numbers**, the multi-window rule and why 14.4, why p95s can't be averaged, the retry policy table (which statuses, which wait, why not 500 and 4xx), results from 3 CI runs with links (unit count, e2e time, bundle KB, 503s survived), 3 "what I learned" bullets in your own words. `skeleton/` removed; no TODO-only files left; `api/` and `fixtures/` unchanged (sha256 below); no `node_modules/`, `dist/`, `test-results/`, `playwright-report/`, `__pycache__/` committed; at least 3 commits of your own; no secrets or tokens.

```text
369b7c5333ae6cc71cc93d36e89f45425c8247c09e3080009e84447a232c38dc  skills/slo-console/api/server.py
a622a9d5bd7a7b8aa5b342dc057a4a89471fd5f5bfddbd25ac4508a7511a6e82  skills/slo-console/api/test_server.py
acd28599a896aa40b613c2b1e7c1ce732f7661c40523a9446a91d6de5dc43d05  skills/slo-console/fixtures/deploys.json
ef4d36e2bb759960ff64e975eeb337b6781babf49f035d9981872337174ead3d  skills/slo-console/fixtures/metrics.json
3d529b91f4bd9d64141232487173a74c62abf32f1312d3e26ab1b493d151542e  skills/slo-console/fixtures/services.json
88617cba86f31014e95c5df7eaf773aa7b79a6b491bc8d21a0ad559f9bc3f08d  skills/slo-console/fixtures/README.md
```

## Hints (no solutions)

- **Test-first for C1.** Load the fixtures in `slo.test.js` with a JSON import (`import metrics from '../../../fixtures/metrics.json'`; count the `../` from `app/src/lib/`). Write the spec table as `it(...)` cases first, watch them go red, then make them green one by one.
- **Time maths:** `Date.parse(ts)` gives ms; `new Date(ms).toISOString()` gives `…:00.000Z`, so strip the `.000` to match `YYYY-MM-DDTHH:MM:SSZ`. Never use local time (`getHours()`); the console is UTC everywhere.
- **Round once, at the end.** `remaining` uses the unrounded `consumed`; rounding intermediate values is the classic way to be off by 0.1.
- **Why 14.4?** A 30-day SLO burning at 14.4× uses 2 % of the month's budget in one hour. Read the SRE Workbook chapter below; the short window is what makes the alert stop quickly after the fix.
- **Fake network:** Axios accepts `adapter: async (config) => ({ data, status, statusText, headers, config })`. For an HTTP error, reject with `new AxiosError(msg, 'ERR_BAD_RESPONSE', config, null, response)`; for a network error, `new AxiosError('Network Error', 'ERR_NETWORK', config)`. `axios.isCancel(err)` / `err.code === 'ERR_CANCELED'` identify an abort. Read the Axios docs on `validateStatus`.
- **Retry loop shape:** `for (let attempt = 1; ; attempt++) { try { return … } catch (err) { if (!retryable(err) || attempt > retries) throw …; await sleep(delay, signal) } }`. Make `sleep` reject if the signal aborts, or a user who switches service waits out the backoff.
- **Effect + abort:** create `new AbortController()` inside `useEffect`, pass `signal` to every call, `return () => controller.abort()`. Ignore errors where `axios.isCancel(err)` is true.
- **URL state without a router:** `new URLSearchParams(window.location.search)` to read, `window.history.replaceState(null, '', '?' + params)` to write.
- **Deploy markers:** a second dataset of type `scatter` (or `bar` with thin bars) on the same time/category axis is enough; `chartjs-plugin-annotation` is fine too if you register it.
- **Playwright `webServer`:** it accepts an array; each entry has `command`, `url`, `cwd`, `env`, `reuseExistingServer: !process.env.CI`, `timeout`. Run the API with `python3 ../api/server.py` from `app/`.
- **Gzipped size in Bash:** `gzip -c file | wc -c` per file, sum with `awk`, compare with `200*1024`.
- Chart.js `spanGaps: false` (the default) leaves `null` points as gaps; `borderDash: [6, 4]` draws a dashed line.

## Stretch goals (not graded, but noted in the review)

- Auto-refresh every 30 s with a visible "updated hh:mm:ss UTC" and no overlapping requests (abort the previous one).
- `CHAOS_DELAY_MS=2500` + your 3 s timeout: show a "slow API" state before it fails; add a Playwright test.
- Lighthouse CI (`@lhci/cli`) on the preview build with an accessibility score ≥ 0.95 assertion.
- Deploy the static build to GitHub Pages with a fixture-only mode (`?demo=1` reads the JSON files bundled at build time) and link it from the README.
- Add the Google SRE second alert pair (6 h / 30 min at 6×) as a "ticket" level and show both in the UI.

## Resources (official docs only)

- Vite: getting started https://vite.dev/guide/ · server/preview proxy https://vite.dev/config/server-options.html#server-proxy · https://vite.dev/config/preview-options.html#preview-proxy
- React: `useEffect` and cleanup https://react.dev/reference/react/useEffect · fetching with an effect https://react.dev/learn/synchronizing-with-effects#fetching-data
- Chart.js: integration/tree-shaking https://www.chartjs.org/docs/latest/getting-started/integration.html · line chart https://www.chartjs.org/docs/latest/charts/line.html · accessibility https://www.chartjs.org/docs/latest/general/accessibility.html · react-chartjs-2 https://react-chartjs-2.js.org/
- Axios: request config (`timeout`, `signal`, `adapter`, `validateStatus`) https://axios-http.com/docs/req_config · cancellation https://axios-http.com/docs/cancellation · errors https://axios-http.com/docs/handling_errors
- MDN: `AbortController` https://developer.mozilla.org/en-US/docs/Web/API/AbortController · `Retry-After` https://developer.mozilla.org/en-US/docs/Web/HTTP/Headers/Retry-After · `URLSearchParams` https://developer.mozilla.org/en-US/docs/Web/API/URLSearchParams
- Vitest: mocking + fake timers https://vitest.dev/guide/mocking · environments https://vitest.dev/guide/environment
- Testing Library: React https://testing-library.com/docs/react-testing-library/intro/ · queries by role https://testing-library.com/docs/queries/byrole
- Playwright: test config + `webServer` https://playwright.dev/docs/test-webserver · network (`page.route`, events) https://playwright.dev/docs/network · CI https://playwright.dev/docs/ci-intro · emulation (viewport) https://playwright.dev/docs/emulation
- Google SRE Workbook, *Alerting on SLOs* (multi-window, multi-burn-rate) https://sre.google/workbook/alerting-on-slos/ · *Implementing SLOs* https://sre.google/workbook/implementing-slos/
- GitHub Actions: workflow syntax https://docs.github.com/en/actions/writing-workflows/workflow-syntax-for-github-actions · `setup-node` caching https://github.com/actions/setup-node#caching-global-packages-data · job summaries https://docs.github.com/en/actions/writing-workflows/choosing-what-your-workflow-does/workflow-commands-for-github-actions#adding-a-job-summary · pinning to a SHA https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions#using-third-party-actions · artifacts https://docs.github.com/en/actions/writing-workflows/choosing-what-your-workflow-does/storing-and-sharing-data-from-a-workflow
