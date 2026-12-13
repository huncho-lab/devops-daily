# gha-monorepo: only test what changed

<!-- Criterion 9. Every section in your own words. -->

<!-- TODO: status badge of monorepo.yml on task/2026-12-13 -->

## The repo
<!-- TODO: Mermaid graph of the 5 packages and their deps (arrow from dependent to dependency). -->

## The rules
<!-- TODO: table: kind of change -> what runs (package code, dependency, docs, workflow/action/manifest, outside). -->

## Pipeline
<!-- TODO: Mermaid or list: changes -> test (dynamic matrix) -> gate -> metrics. What each job outputs. -->

## Drills
<!-- TODO: table with run links: drill | changed files | matrix legs | test | gate. 4 rows (cli, common, docs-only, red). -->

## Why a gate job?
<!-- TODO: 3-5 sentences: required status checks vs a skipped or dynamic matrix, and what `if: always()` changes. -->

## Composite action vs reusable workflow
<!-- TODO: small table comparing your composite action with day 11's reusable workflow (where it runs, what it can contain, secrets, when to pick which). -->

## CI health
<!-- TODO: the metrics table from your latest run (link it) + 2-3 sentences on what the numbers say. -->

## What I learned
<!-- TODO: 3 bullets -->
