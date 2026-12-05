<!-- MOVE TO: skills/slo-console/README.md. Criterion 14: fill EVERY section, in your own words. -->
# SLO console

<!-- TODO: status badge of slo-console.yml for branch task/2026-12-05 -->

## What it is
<!-- TODO: 3-4 sentences: who uses it, which question it answers, what's special (flaky API, burn rate, suspect deploys). -->

## Architecture
<!-- TODO: Mermaid diagram: browser -> vite preview (proxy /api) -> slo-api (CHAOS_EVERY) -> fixtures. -->

## How to run
<!-- TODO: API, dev server, unit tests, e2e (exact commands). -->

## Screenshot
<!-- TODO: committed PNGs: desktop and 375 px (Playwright's page.screenshot works). -->

## The numbers, explained
<!-- TODO: availability vs error budget vs burn rate, using checkout's numbers (98.206 %, 434.2 allowed, 358.8 % consumed, 0.47x now).
     The multi-window rule (60 min AND 5 min at 14.4x) and why 14.4. Why p95 values can't be averaged. -->

## Retry policy
<!-- TODO: table: condition | retried? | wait | why. Cover 502/503/504, network/timeout, 500, 4xx, abort. -->

## Results (3 CI runs)
<!-- TODO: table: run link | unit tests | e2e passed + duration | gzipped JS KB | 503s survived. -->

## What I learned
<!-- TODO: 3 bullets. -->
