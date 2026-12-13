# GitHub Actions level 3: monorepo CI that only tests what changed (change detection, dynamic matrix, composite action, gate job, CI health metrics)

- **Date:** 2026-12-13 (Sunday)
- **Track:** Skills track, day 21 (topic: **GitHub Actions**, level 3. Day 2 on 18 Nov was CI for one tool, day 11 on 3 Dec was a container release with a reusable workflow. Today: one repo, five packages, and a pipeline that decides at runtime what to test)
- **Estimated time:** ~5 hours: first push 10 min, setup 20 min, C1 75 min, C2 100 min, C3 95 min
- **Branch:** `task/2026-12-13`
- **Work folder:** `skills/gha-monorepo/` (plus `.github/workflows/monorepo.yml` and `.github/actions/setup-monorepo-py/action.yml` at the repo root)

Same short format as the last days: 10 criteria. **If you only have 2 hours, do the first push and C1** (one stdlib Python script, its tests and a one-job workflow). That is a complete, reviewable result. No account, card or token: the browser is enough (a Codespace makes running pytest easier).

## Goal

`skills/gha-monorepo/` is a small monorepo with five Python packages (given, with 19 passing tests):

```
libs/common        <- libs/money <- services/api
libs/common        <- services/worker            (services/api also uses libs/common directly)
tools/cli          (no dependencies)
```

Testing all five on every push wastes runner minutes; testing only the folder that changed misses breakage (a change in `libs/common` can break `services/api`). You build the pipeline that gets this right:

1. `scripts/changed.py`: from the list of changed files and `packages.json`, works out which packages are affected, **including everything that depends on them**, and prints a GitHub Actions matrix.
2. `monorepo.yml`: job `changes` → job `test` with a **dynamic matrix** (`fromJSON`) → job `gate` → job `metrics`.
3. A **composite action** that sets up Python for one package, used by every matrix leg.
4. `scripts/ci_metrics.py`: failure rate, median and p90 duration, queue time and time-to-green from the GitHub REST API, published in the step summary.

## Why it matters for DevOps jobs

The AGCO posting lists GitHub Actions and Azure DevOps pipelines. Real company repos are big, and "our CI takes 40 minutes" is a common complaint. The questions you can answer after today: *How do you avoid running every test on every commit? How do you make a required check work when a matrix is skipped? When do you write a composite action vs a reusable workflow? How do you know whether your pipeline is healthy?* The last one is also the kind of number your thesis evaluation chapter needs (pipeline durations, failure rates), practised here on a separate toy repo.

No earlier day's code is needed.

## What you are given (don't edit; `SHA256SUMS` checks them)

```
skills/gha-monorepo/
  packages.json                 root, global paths, ignored suffixes, packages + deps
  libs/ services/ tools/        5 packages, each: <name>/ code, tests/, requirements.txt (pytest==8.3.4)
  fixtures/changes.json         12 change sets for changed.py
  fixtures/bad-cycle.json       a manifest with a dependency cycle
  fixtures/bad-unknown.json     a manifest with an unknown dependency
  fixtures/runs.json            30 workflow runs shaped like GET /repos/{o}/{r}/actions/workflows/{id}/runs
                                (synthetic: the html_url links don't exist)
  SHA256SUMS                    run from skills/gha-monorepo/: sha256sum -c SHA256SUMS
  skeleton/                     TODO-only files: scripts/changed.py, scripts/ci_metrics.py, tests/*.py,
                                requirements-dev.txt, pytest.ini, action/action.yml, monorepo.yml, README.md
```

SHA256SUMS itself has sha256 `6901284504fa547be333fcd358001ad4336075af77b3180a8d7149901723d24a`.

To run a package's tests locally (from `skills/gha-monorepo/`):
`cd services/api && PYTHONPATH=../../libs/common:../../libs/money:. python -m pytest -q`

## The rules (changed.py)

Paths come in repo-relative, one per line, exactly as `git diff --name-only` prints them.

1. Normalise: strip surrounding spaces, skip empty lines, remove a leading `./`. Duplicates are harmless.
2. A path ending in an `ignore_suffixes` entry (case-insensitive) is ignored, wherever it is.
3. A path equal to a `global` entry, or starting with a `global` entry that ends in `/`, affects **every** package.
4. Otherwise a path starting with `<root>/<package>/` directly affects that package (directory boundary: `libs/common2/x.py` is **not** `libs/common`).
5. Anything else is ignored.
6. Affected = directly affected + every package that depends on one of them, transitively. Output sorted by name.
7. `load_graph` rejects `unknown dependency: <pkg> -> <dep>` and `dependency cycle: <a> -> <b> -> <a>` (`ValueError`, message starts with those words).

Matrix format (one line of JSON on stdout), slug = package with `/` replaced by `-`:
`{"include":[{"package":"libs/money","path":"skills/gha-monorepo/libs/money","slug":"libs-money"}, ...],"count":2}`

**Expected answers for `fixtures/changes.json`:**

| Case | Affected packages |
|---|---|
| cli-only | tools/cli |
| common-code | libs/common, libs/money, services/api, services/worker |
| money-test | libs/money, services/api |
| docs-only | (none) |
| uppercase-md | (none) |
| workflow | all 5 |
| composite-action | all 5 |
| manifest | all 5 |
| boundary | (none) |
| outside | (none) |
| messy-input | services/worker, tools/cli |
| api-requirements | services/api |

`bad-cycle.json` → `dependency cycle: libs/common -> services/worker -> libs/common` (any rotation of that cycle is fine). `bad-unknown.json` → `unknown dependency: services/api -> libs/nope`.

## The metrics (ci_metrics.py)

Input: the API object `{"total_count": n, "workflow_runs": [...]}` or a plain list. Times are UTC `YYYY-MM-DDTHH:MM:SSZ`.

| Key | Definition |
|---|---|
| total / completed / in_progress | all runs / `status == "completed"` / the rest |
| success / failure / cancelled / other | completed runs by conclusion: `success`; `failure` **or** `timed_out`; `cancelled`; anything else (e.g. `skipped`) |
| failure_rate_pct | 100 × failure / (success + failure), 1 decimal; `None` if 0 / 0 |
| duration_median_s / duration_p90_s | over success + failure runs: `updated_at − run_started_at` in whole seconds; median 1 decimal (`statistics.median`); p90 nearest-rank (sort, take index `ceil(0.9 × n) − 1`) |
| queue_median_s | over all completed runs: `run_started_at − created_at`, median, 1 decimal |
| reruns | runs with `run_attempt > 1` |
| recovered_streaks / mean_time_to_green_min | per branch, success + failure runs ordered by `created_at`: a red streak starts at a failure whose predecessor isn't a failure and ends at the next success; time to green = success `updated_at` − first failure `updated_at`; mean in minutes, 1 decimal, `None` if no streak recovered |
| red_branches | sorted branches whose last success/failure run is a failure |
| by_branch | per branch of completed runs: `{"completed": n, "failure_rate_pct": x}` |

**Expected for `fixtures/runs.json`:** total 30, completed 28, in_progress 2, success 16, failure 8, cancelled 3, other 1, failure_rate_pct 33.3, duration_median_s 255.0, duration_p90_s 381, queue_median_s 24.0, reruns 2, recovered_streaks 5, mean_time_to_green_min 330.7, red_branches ["task/2026-12-03"], by_branch main {7, 14.3}, task/2026-12-03 {10, 44.4}, task/2026-12-05 {11, 37.5}.

**Expected for `[]`:** every count 0, every rate/median/p90/mean `None`, red_branches `[]`, by_branch `{}`.

## First push (10 min, no code): criterion 0

On GitHub, switch to `task/2026-12-13`, open `days/2026-12-13/NOTES.md`, click the pencil, fill in the 3 top lines and commit to that branch. If something fails, paste the error in Agent Hub; that counts.

## Setup (20 min)

1. Read `packages.json` and run one package's tests (command above). Fill the **Predictions** table in NOTES.md.
2. Move the skeleton: `scripts/`, `tests/`, `requirements-dev.txt`, `pytest.ini`, `README.md` into `skills/gha-monorepo/`; `action/action.yml` to `.github/actions/setup-monorepo-py/action.yml`; `monorepo.yml` to `.github/workflows/monorepo.yml`. Delete `skeleton/`. Add a `.gitignore` with `__pycache__/`, `.pytest_cache/`, `*.xml`, `runs.json` outside fixtures (your choice how).

## Plan

### C1, pass line (75 min): the brain, then the first job
1. (40 min) `changed.py`: `load_graph`, `affected`, `to_matrix`, `main`. Test as you go: `printf 'skills/gha-monorepo/libs/money/x.py\n' | python3 scripts/changed.py packages.json`.
2. (15 min) `tests/test_changed.py`: parametrize over `fixtures/changes.json` with the table above.
3. (20 min) Workflow with job `changes` only. Push. The first push runs all 5 (why? see the unstick table), and the log prints the files and the matrix.

### C2 (100 min): matrix, composite action, gate, drills
4. (25 min) The composite action, then job `test` using `fromJSON`. Get one leg green before the others.
5. (20 min) Job `gate` and its step summary.
6. (55 min) The 4 drills (criterion 6). Each one is a small commit; note the run link right away.

### C3 (95 min): measure the pipeline
7. (45 min) `ci_metrics.py` + `tests/test_ci_metrics.py` against the expected numbers.
8. (20 min) Job `metrics`: `gh api`, step summary, artifact.
9. (30 min) README.

## Acceptance criteria (paths relative to `skills/gha-monorepo/`; "in CI" = runs of `monorepo.yml` on `task/2026-12-13`)

**First push**
- [ ] 0. `days/2026-12-13/NOTES.md` has the 3 top lines filled in (or an error pasted in Agent Hub), committed by you and pushed.

**C1, pass line**
- [ ] 1. `scripts/changed.py` stdlib only with `load_graph`, `affected`, `to_matrix`, `main`. Reading stdin with `packages.json` as the argument prints the one-line matrix JSON and `changed: <n> of 5 packages affected` on stderr, exit 0. No argument, a missing/invalid file, or a bad manifest → `changed: error: …` on stderr and exit 2. Inputs are never mutated.
- [ ] 2. `tests/test_changed.py` has 10+ tests covering all 12 fixture cases (exact lists above), both bad manifests (message prefix), slug/path in `to_matrix`, and `main` exit codes. `requirements-dev.txt` pins pytest with `==`, `pytest.ini` sets testpaths + pythonpath, `pytest` is green.
- [ ] 3. `.github/workflows/monorepo.yml`: push to `task/**` with a paths filter (package folder, the workflow, the action) + `workflow_dispatch` with boolean input `all`; `permissions: contents: read` at the top; concurrency per workflow + ref; `ubuntu-24.04` and `timeout-minutes` ≤ 10 on every job; every `uses:` pinned to a full SHA with a version comment. Job `changes`: checkout `fetch-depth: 0`, `sha256sum -c SHA256SUMS`, your pytest, changed files from `before..sha` (all packages when `all` is true, `before` is all zeros, or `before` isn't in the history), prints files + matrix, outputs `matrix` and `has_packages`.

**C2, dynamic matrix, composite action, gate**
- [ ] 4. `.github/actions/setup-monorepo-py/action.yml` is a composite action: inputs `package-path` (required) and `python-version` (default `3.12`), output `python-version`, SHA-pinned `actions/setup-python` with `cache: pip` keyed on that package's `requirements.txt`, installs it, `shell: bash` on every run step. Job `test` uses it via `./.github/actions/setup-monorepo-py`.
- [ ] 5. Job `test`: `needs: changes`, runs only when `has_packages == 'true'`, matrix from `fromJSON(needs.changes.outputs.matrix)`, `fail-fast: false`, job name shows the package, pytest in the package folder with a `PYTHONPATH` that covers `libs/common` and `libs/money`, `--junitxml`, artifact `junit-<slug>` per leg.
- [ ] 6. Job `gate` (`needs: [changes, test]`, `if: always()`) fails when any needed job failed or was cancelled and passes when `test` was skipped; step summary shows changed-file count, legs and each job's result. **Drills**, each a run linked in the README: (a) only a file under `tools/cli/` → exactly 1 leg; (b) a non-`.md` file added under `libs/common/` (e.g. `drill.txt`, removed later) → exactly 4 legs; (c) only `README.md` → 0 legs, `test` skipped, gate green; (d) a new failing test file in `tools/cli/tests/` → that leg red and gate red, then deleted → green. Given files stay unchanged.

**C3, measure it, write it up**
- [ ] 7. `scripts/ci_metrics.py` stdlib only: `metrics()` returns exactly the 16 keys with the expected values for `fixtures/runs.json` and for `[]`; same result for shuffled runs and for a plain list; input not mutated. CLI: Markdown table + last line `ci-metrics: <completed> completed, failure rate <x>%` (`n/a` for None), `--format json`, exit 2 on bad usage/unreadable file. `tests/test_ci_metrics.py` has 8+ tests, all green in CI.
- [ ] 8. Job `metrics` (`needs: gate`, `if: always()`) has job-level `permissions: actions: read, contents: read` (nothing broader), fetches the last 50 runs of `monorepo.yml` on this branch with `gh api` + `GH_TOKEN: ${{ github.token }}`, appends the Markdown table to `$GITHUB_STEP_SUMMARY` and uploads the JSON as artifact `ci-metrics`. Latest run: every job that ran is green.
- [ ] 9. README has every skeleton section in your own words (badge, Mermaid package graph, rules table, pipeline, drill table with 4 run links, why a gate job, composite action vs reusable workflow, CI health table from a linked run, 3 "what I learned"); `skeleton/` is gone; `sha256sum -c SHA256SUMS` passes; no `__pycache__`/`.pytest_cache`/junit XML committed; 3+ commits of your own.

## Hints and unstick table

| Stuck on | Look at |
|---|---|
| Why did my first push run all 5 legs? | A new branch's first push has `github.event.before` = `0000000000000000000000000000000000000000`, and your push also changed the workflow file, which is a global path. Both mean "everything". |
| `git diff` says "bad object" for `before` | Force pushes and shallow clones. `fetch-depth: 0`, then `git cat-file -e "$BEFORE^{commit}"` tells you if it exists; if not, test everything. |
| Getting the matrix out of a step | `echo "matrix=$JSON" >> "$GITHUB_OUTPUT"` (the JSON must be one line), then `outputs: matrix: ${{ steps.<id>.outputs.matrix }}` on the job. |
| "Matrix must define at least one vector" | An empty `include` fails the job. That's why `has_packages` exists: skip `test` with `if:` when the count is 0. |
| Job-level `if:` with outputs | Outputs are strings: compare with `== 'true'`, not `== true`. |
| Gate stays skipped instead of running | A job whose `needs` was skipped is skipped too, unless it has `if: always()` (or `!cancelled()`). |
| Checking results in the gate | `${{ needs.test.result }}` is `success`, `failure`, `cancelled` or `skipped`. `contains(needs.*.result, 'failure')` checks all at once. |
| Composite action can't find its files | `uses: ./.github/actions/...` needs the repo checked out first, in that job. |
| "Required property is missing: shell" | Every `run:` step in a composite action needs `shell: bash`. |
| `ModuleNotFoundError: common` | `PYTHONPATH` must hold absolute paths or paths relative to the folder pytest runs in. `${{ github.workspace }}/skills/gha-monorepo/libs/common` is safe. |
| Artifact name rejected | Names can't contain `/`. That's what `slug` is for. |
| `gh api` returns 403 | The job needs `actions: read`. With job-level `permissions:`, everything not listed becomes `none`, so add `contents: read` too if you check out. |
| Only this branch's runs | `repos/${{ github.repository }}/actions/workflows/monorepo.yml/runs?branch=task/2026-12-13&per_page=50`. Your own run shows up as `in_progress`: that's expected. |
| p90 off by one | Nearest-rank uses `ceil`, then `- 1` because Python lists start at 0. |
| Time maths | `datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ")`, subtract, `.total_seconds()`. |
| Finding a SHA for an action | Open the action's Releases page, click the tag, copy the full commit SHA; write `# vX.Y.Z` after it. |

Given code was run locally: 19 package tests pass with pytest, and the expected numbers above were checked against a private reference implementation. The workflow has no reference run on a GitHub runner; if something in the given files fails there, paste the log in Agent Hub, which counts.

## Stretch goals (not graded)

- `changed.py --explain`: print *why* each package is in the matrix (direct, via `libs/money`, global).
- Run `metrics` on a weekly `schedule` too, and compare two weeks.
- A second workflow trigger on `pull_request` that diffs against the merge base instead of `before`.
- Add `services/api` → `tools/cli` as a dependency in a copy of the manifest and show the leg count change in a test.

## Resources (official docs)

- Workflow syntax (`on.push.paths`, `jobs.<id>.if`, `needs`, `strategy.matrix`): https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
- Running variations of jobs (matrix, `include`, `fail-fast`): https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/run-job-variations
- Expressions (`fromJSON`, `contains`, `always()`): https://docs.github.com/en/actions/reference/workflows-and-actions/expressions
- Contexts (`github.event.before`, `needs.<job>.result`): https://docs.github.com/en/actions/reference/workflows-and-actions/contexts
- Passing information between jobs (outputs): https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/pass-job-outputs
- Workflow commands (`GITHUB_OUTPUT`, `GITHUB_STEP_SUMMARY`): https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands
- Creating a composite action: https://docs.github.com/en/actions/tutorials/create-actions/create-a-composite-action
- Metadata syntax for actions: https://docs.github.com/en/actions/reference/workflows-and-actions/metadata-syntax
- Reusing workflows (for the comparison): https://docs.github.com/en/actions/how-tos/reuse-automations/reuse-workflows
- Controlling permissions for GITHUB_TOKEN: https://docs.github.com/en/actions/how-tos/write-workflows/choose-what-workflows-do/control-workflow-permissions
- REST API, list workflow runs for a workflow: https://docs.github.com/en/rest/actions/workflow-runs#list-workflow-runs-for-a-workflow
- `gh api`: https://cli.github.com/manual/gh_api
- actions/checkout, actions/setup-python, actions/upload-artifact: https://github.com/actions/checkout, https://github.com/actions/setup-python, https://github.com/actions/upload-artifact
- Security hardening (pin actions to a full SHA): https://docs.github.com/en/actions/reference/security/secure-use
- git diff `--name-only`: https://git-scm.com/docs/git-diff
- pytest parametrize and junitxml: https://docs.pytest.org/en/stable/how-to/parametrize.html, https://docs.pytest.org/en/stable/how-to/output.html
- Python `statistics`, `datetime`, `json`: https://docs.python.org/3/library/statistics.html, https://docs.python.org/3/library/datetime.html, https://docs.python.org/3/library/json.html
