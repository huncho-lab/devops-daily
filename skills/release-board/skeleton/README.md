<!-- MOVE TO: skills/release-board/README.md. Criterion 9: fill EVERY section, in your own words. -->
# Release board

<!-- TODO: status badge of release-board.yml for branch task/2026-12-15 -->

## What it is
<!-- TODO: 3-4 sentences: who looks at it during a release, which questions it answers, what's live about it. -->

## Architecture
<!-- TODO: Mermaid: browser -> nginx (web container: static files, /config.js, proxy /api) -> stream container -> events.jsonl.
     Mark where the runtime config comes from and where buffering would break SSE. -->

## How to run
<!-- TODO: dev (stream + npm run dev), unit tests, container (build once, compose with ENV_NAME), e2e. Exact commands. -->

## Screenshot
<!-- TODO: committed PNGs: desktop and 375 px. -->

## The numbers
<!-- TODO: what 69 received / 6 duplicates / 7 invalid / 56 applied mean; how change failure rate, median deploy
     duration and MTTR are computed, with the fixture's values. Which DORA metrics these are, and which two are missing. -->

## At-least-once delivery
<!-- TODO: why the server replays 2 events after a reconnect, why the browser sends Last-Event-ID by itself,
     and why "id <= lastId -> drop" is enough here (and when it would NOT be: think of 2 producers). -->

## Build once, deploy many
<!-- TODO: why ENV_NAME isn't a Vite build variable (import.meta.env is baked into the bundle), how /config.js is
     written at start-up, the CI proof (same image Id for staging and prod), and what happens with ENV_NAME=qa. -->

## nginx: caching, SSE and security headers
<!-- TODO: table: path | Cache-Control | why. Then: which proxy setting matters for SSE and what you saw without it.
     Then: the add_header inheritance trap and how check-headers.sh catches it. -->

## Results (2+ CI runs)
<!-- TODO: table: run link | unit tests | gzipped KB | image MB | check-headers | e2e passed | reconnects seen. -->

## What I learned
<!-- TODO: 3 bullets. -->
