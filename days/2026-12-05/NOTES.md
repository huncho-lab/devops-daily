# Day log, 2026-12-05 (fill in yourself)

## First push (criterion 0: fill in these 3 lines, commit, push)
<!-- TODO: replace each ______ ; if something failed, paste its exact output under "Errors" -->
- Working from (browser / Codespaces / WSL / laptop): ______
- Time I have today: ______
- What I want from the daily tasks (keep as is / lighter tasks / pause until <date> / weekends only): ______

Errors (if any):

## Before you build: predictions
- Checkout's availability over the 6 h is 98.2 %. Is that "fine"? What % of its error budget do you think it used? ______
- With `CHAOS_EVERY=3`, how many 503s will one page load of the console hit? ______
- Gzipped JS size of the production build (React + Chart.js + Axios): ______ KB

## Afterwards: how close were you?
- Budget consumed (checkout 6 h): ______  503s survived per load: ______  Gzipped JS: ______ KB

## Checkpoints
- [ ] C1: slo.js matches every number in the spec table, 12+ tests green
- [ ] C2: api.js retries/backoff/abort/paging tested; console renders the UI contract; component tests; lint clean
- [ ] C3: Playwright 5+ specs against the chaos API; workflow green (unit + e2e); README

## Time log

| Block | Files | Start | End | Pushed? | Notes |
|---|---|---|---|---|---|
| First push | days/2026-12-05/NOTES.md | | | | |
| Setup | app/ scaffold, skeleton moved | | | | |
| C1 | src/lib/slo.js, slo.test.js | | | | |
| C2a | src/lib/api.js, api.test.js | | | | |
| C2b | components, App.jsx, dashboard.css, components.test.jsx | | | | |
| C3a | vite.config.js, playwright.config.js, e2e/, slo-console.yml | | | | |
| C3b | README.md | | | | |
