# Azure DevOps: a multi-stage YAML pipeline with templates, checked offline by a policy linter you write

- **Date:** 2026-11-30 (Monday)
- **Track:** Skills track, day 8 (topic: **Azure DevOps YAML pipelines**)
- **Estimated time:** ~5 hours: **10 min first push**, **20 min setup/reading**, **C1 (70 min)**, **C2 (100 min)**, **C3 (~100 min)**
- **Branch:** `task/2026-11-30`
- **Work folder:** `skills/azure-devops/` (the GitHub Actions workflow goes to `.github/workflows/azure-devops.yml` at the repo root)

> **Given, don't edit** (criterion 14 checks they are unchanged):
> `skills/azure-devops/app/` is a tiny Python package, `semverkit` (12 passing tests), the *workload* your pipeline builds, tests, packages and deploys. Today you write the pipeline, not the app.
> `skills/azure-devops/fixtures/pipelines/` holds 4 YAML files your checker is graded against.
>
> Skeleton files in `skills/azure-devops/skeleton/` contain only TODO comments and empty stubs describing *what* each file must do. You write every line of Python, YAML and Markdown yourself.

## The scenario

Your team is moving `semverkit` from GitHub Actions to **Azure DevOps** (the AGCO intern posting names it next to GitHub Actions). The platform lead wants:

1. A **multi-stage YAML pipeline**: Build (tests on Python 3.11 and 3.12) → Package (one wheel) → DeployStaging → DeployProd (main only), with the repeated parts in **templates** instead of copy-paste.
2. A **policy linter** that every pipeline in the company must pass before review: no floating images, no unpinned tasks, typed template parameters, no dangling `dependsOn`, every deployment tied to an environment, no secrets in plain text.
3. All of it checked **offline** on every push, because free Azure-hosted agents need a parallelism grant that takes days. GitHub Actions validates your Azure YAML against Microsoft's official schema and runs your linter on it. Running it in a real Azure DevOps org is a stretch goal.

**No Azure account, no credit card, no Docker** is needed for any graded criterion.

### The checker contract (`tools/check_pipeline.py`)

`python3 tools/check_pipeline.py [--json] FILE [FILE ...]` (run from `skills/azure-devops/`). Standard library + PyYAML (`yaml.safe_load`) only.

1. Load **every** file first. If any file is missing, unreadable or not valid YAML, or there are no FILE arguments: print an error to **stderr**, print **nothing** to stdout, exit **2**.
2. Run the 6 rules on each file. A violation is `(rule, message)`. Within a file, sort by rule then message (plain Python string order, so uppercase sorts before lowercase).
3. Text output: one line per violation, `<FILE as given on the command line>:<RULE>: <message>`, files in command-line order; then a last line `files=<N> violations=<M>`.
4. `--json`: instead print exactly one JSON object `{"files": N, "total": M, "violations": [{"file": ..., "rule": ..., "message": ...}, ...]}` (same order as the text output).
5. Exit **0** if M is 0, **1** if M > 0.

| Rule | Fires when | Message |
|---|---|---|
| AZ001 | any mapping, at any depth, has `vmImage` whose string value ends in `-latest` | `vmImage '<value>' is not pinned` |
| AZ002 | any mapping, at any depth, has `task` whose string value does not match `^[A-Za-z0-9_.-]+@\d+$` | `task '<value>' has no major version` |
| AZ003 | the document's **top-level** `parameters` is a list and an item has no `type` key | `parameter '<name>' has no type` |
| AZ004 | a stage in the **top-level** `stages` list has `dependsOn` (a string or a list) naming a stage not defined in that same list | `stage '<stage>' depends on unknown stage '<name>'` |
| AZ005 | any mapping, at any depth, has a `deployment` key but no (or an empty) `environment` | `deployment '<name>' has no environment` |
| AZ006 | a `variables` block at any depth (mapping form `name: value`, or list form `- name: x` / `value: y`; skip `- group:` / `- template:` items) has a variable whose name matches `(?i)password\|secret\|token\|key` and whose value is non-empty and does not contain `$(` | `variable '<name>' looks like a secret` |

## Why it matters for DevOps jobs

Azure DevOps Pipelines is the CI/CD tool in many enterprise and manufacturing IT departments (AGCO lists it next to GitHub Actions). Interviewers ask about exactly what you'll touch today: **stages vs jobs vs steps**, **deployment jobs and environments** (where approvals live), **templates and parameters** (how big companies share pipeline code), and the **three variable syntaxes** (`$(var)`, `$[ ]`, `${{ }}`) that trip up everyone coming from GitHub Actions. Writing a linter for pipeline policy is also real platform-team work ("policy as code"), and the side-by-side mapping doc you write is a ready answer to "have you used Azure DevOps?".

Today is independent of every earlier task. The branches `task/2026-11-16` to `task/2026-11-29` stay parked: push to any of them later and say `review now task/<date>` in Agent Hub.

## First push (10 min, no code) → criterion 0

Browser route: on https://github.com/huncho-lab/devops-daily switch to `task/2026-11-30`, open `days/2026-11-30/NOTES.md`, click the pencil, fill the 3 top lines, **Commit changes** to `task/2026-11-30`.

Terminal route:

```bash
git fetch origin && git switch task/2026-11-30
# edit days/2026-11-30/NOTES.md (3 lines at the top)
git add days/2026-11-30/NOTES.md && git commit -m "notes: start 2026-11-30" && git push
```

If anything fails, paste the exact error into Agent Hub (thread *tasks* or *review*). That counts as today's result.

## Setup (20 min)

1. Read the checker contract above, then open `fixtures/pipelines/messy.yml` and, **by hand** in NOTES.md, list every violation you expect (rule + message). Criterion 3 gives the answer: compare only after you've written yours.
2. Pick a route:
   - **Codespace (recommended):** Code → Codespaces → create on `task/2026-11-30`. `cd skills/azure-devops && python3 -m venv .venv && . .venv/bin/activate && pip install -r app/requirements-dev.txt` (and later `-r tools/requirements.txt`). Check the given app: `cd app && python -m pytest` → 12 passed. Stop the Codespace when done.
   - **Browser only:** press `.` on the repo page (github.dev), push, and read results in the **Actions** tab.
   - **WSL / laptop:** Python 3.11+ and a venv.
3. Move the skeleton files into place (relative to `skills/azure-devops/` unless noted):
   - `skeleton/tools/check_pipeline.py`, `requirements.txt` → `tools/`
   - `skeleton/tests/test_check_pipeline.py` → `tests/`
   - `skeleton/azure-pipelines.yml` → `azure-pipelines.yml`; `skeleton/templates/*.yml` → `templates/`
   - `skeleton/GHA-vs-AZDO.md`, `skeleton/README.md` → next to `azure-pipelines.yml`
   - `skeleton/azure-devops.yml` → `.github/workflows/azure-devops.yml` (repo root)
   - Add `.venv/`, `__pycache__/`, `dist/`, `build/`, `*.egg-info/`, `.coverage`, `coverage.xml`, `junit*.xml` to a `.gitignore`. Delete `skeleton/` when everything is moved (criterion 14).

## Plan

### C1, pass line (70 min): the checker, text mode
1. `tools/requirements.txt`: pin `PyYAML` and `check-jsonschema` with `==`.
2. `tools/check_pipeline.py`: argument parsing, load-all-first, `walk()`, the 6 rules, text output, exit codes.
3. Run it on the 4 fixtures and compare with criteria 2–4 character by character. Commit, push.

### C2, JSON + tests + the Build stage (100 min)
4. `--json` output.
5. `tests/test_check_pipeline.py`: 12+ tests (criterion 6).
6. `templates/steps-python.yml` and `templates/job-test.yml`, then the top of `azure-pipelines.yml` and the **Build** stage (criterion 7).
7. Validate locally: `check-jsonschema --builtin-schema vendor.azure-pipelines azure-pipelines.yml templates/*.yml` and `python3 tools/check_pipeline.py azure-pipelines.yml templates/*.yml` → `violations=0`.

### C3, Package + Deploy + CI + docs (100 min)
8. **Package** stage, `templates/stage-deploy.yml`, **DeployStaging** and **DeployProd** (criterion 9). Re-run both checks.
9. `.github/workflows/azure-devops.yml` (criterion 11). Push until green.
10. `GHA-vs-AZDO.md` (criterion 12) and `README.md` (criterion 13).

## Acceptance criteria (graded by the evening review)

Paths relative to `skills/azure-devops/`. `CP` = `python3 tools/check_pipeline.py`, `FP` = `fixtures/pipelines`. "In CI" = latest run of `azure-devops.yml` on `task/2026-11-30`. "Your 4 YAML files" = `azure-pipelines.yml` + `templates/steps-python.yml`, `templates/job-test.yml`, `templates/stage-deploy.yml`.

**First push**
- [ ] 0. `days/2026-11-30/NOTES.md` has the 3 top lines filled in (or an error pasted in Agent Hub), committed by you and pushed.

**C1, pass line (the checker, text mode)**
- [ ] 1. `tools/requirements.txt` pins `PyYAML` and `check-jsonschema` with `==`. `CP --help` exits 0 and prints a `usage:` line that mentions `--json`. The script imports nothing outside the standard library except `yaml`.
- [ ] 2. `CP FP/clean.yml` prints exactly `files=1 violations=0` and exits 0.
- [ ] 3. `CP FP/messy.yml` prints exactly these 11 lines and exits 1:
  ```
  fixtures/pipelines/messy.yml:AZ001: vmImage 'ubuntu-latest' is not pinned
  fixtures/pipelines/messy.yml:AZ001: vmImage 'windows-latest' is not pinned
  fixtures/pipelines/messy.yml:AZ002: task 'PublishTestResults@latest' has no major version
  fixtures/pipelines/messy.yml:AZ002: task 'UsePythonVersion' has no major version
  fixtures/pipelines/messy.yml:AZ003: parameter 'skipTests' has no type
  fixtures/pipelines/messy.yml:AZ004: stage 'Deploy' depends on unknown stage 'Tests'
  fixtures/pipelines/messy.yml:AZ004: stage 'Package' depends on unknown stage 'Bild'
  fixtures/pipelines/messy.yml:AZ005: deployment 'DeployWeb' has no environment
  fixtures/pipelines/messy.yml:AZ006: variable 'SIGNING_KEY' looks like a secret
  fixtures/pipelines/messy.yml:AZ006: variable 'apiToken' looks like a secret
  files=1 violations=10
  ```
  (Not flagged: `dbPassword: $(DB_PASSWORD)`, `- group: release-secrets`, `DownloadPipelineArtifact@2`.)
- [ ] 4. `CP FP/template-params.yml` prints `fixtures/pipelines/template-params.yml:AZ003: parameter 'requirementsFile' has no type` then `files=1 violations=1`, exit 1. `CP FP/clean.yml FP/template-params.yml` ends with `files=2 violations=1`, exit 1. `CP FP/broken.yml`, `CP no/such.yml`, `CP FP/clean.yml FP/broken.yml` and `CP` with no arguments: exit 2, a message on stderr, **nothing** on stdout.

**C2, JSON + tests + the Build stage**
- [ ] 5. `CP --json FP/messy.yml`: stdout is one JSON object with `.files == 1`, `.total == 10`, `.violations` a list of 10 objects with exactly the keys `file`, `rule`, `message`, in the criterion-3 order (`.violations[0].rule == "AZ001"`, `.violations[9].message == "variable 'apiToken' looks like a secret"`); exit 1. `CP --json FP/clean.yml` → `{"files": 1, "total": 0, "violations": []}`, exit 0.
- [ ] 6. `python3 -m unittest discover -s tests -v` **or** `python3 -m pytest tests -v` passes with **12+ tests**: one positive **and** one negative case for each rule AZ001–AZ006 (built from small inline YAML snippets), the exact text output of criteria 2 and 3, exit codes 0/1/2, and the `--json` shape.
- [ ] 7. `azure-pipelines.yml` top + Build stage: `trigger` with `branches.include` containing `main` and `task/*` and `paths.include` containing `skills/azure-devops/*`; `pr: none`; top-level `parameters` with `pythonVersions` (`type: object`, default `['3.11', '3.12']`); `pool.vmImage: ubuntu-24.04`; `variables` with `appDir: skills/azure-devops/app` and `PIP_CACHE_DIR: $(Pipeline.Workspace)/.pip`; a `Build` stage whose jobs come from `- ${{ each v in parameters.pythonVersions }}:` + `- template: templates/job-test.yml` with `pythonVersion: ${{ v }}`. `templates/job-test.yml` makes one job named `Test_py<version without the dot>` (`Test_py311`, `Test_py312`) that uses `templates/steps-python.yml`, runs pytest with `--junitxml` and coverage XML, then `PublishTestResults@2` (`testResultsFormat: JUnit`, `condition: succeededOrFailed()`, a `testRunTitle` containing the Python version) and `PublishCodeCoverageResults@2`. `templates/steps-python.yml` has typed `pythonVersion` and `requirementsFile` parameters and runs `UsePythonVersion@0`, `Cache@2` (key built from `"$(Agent.OS)"`, the Python version and the requirements file; `path: $(PIP_CACHE_DIR)`) and `pip install -r`.
- [ ] 8. Locally and in CI: `check-jsonschema --builtin-schema vendor.azure-pipelines` passes on your 4 YAML files, and `CP` on them prints `files=4 violations=0`.

**C3, Package + Deploy + CI + docs**
- [ ] 9. Stages in this order, each `dependsOn` the previous: `Build` → `Package` → `DeployStaging` → `DeployProd`. `Package` builds the wheel once on Python 3.12 (`python -m build --wheel` in `$(appDir)`), fails unless `dist/` holds exactly `semverkit-0.3.1-py3-none-any.whl`, and publishes it with `PublishPipelineArtifact@1` as artifact `wheel`. Both deploy stages come from `templates/stage-deploy.yml` (typed parameters `envName`, `dependsOn`, `condition`): a `deployment: Deploy` job with `environment: semverkit-<envName>` (`semverkit-staging`, `semverkit-prod`), `strategy: runOnce`, which downloads the `wheel` artifact, installs it into a fresh venv and fails unless `semverkit --version` prints exactly `semverkit 0.3.1` and `semverkit bump 1.4.2 minor` prints `1.5.0`. `DeployProd` has `condition: and(succeeded(), eq(variables['Build.SourceBranch'], 'refs/heads/main'))`. No task or step is copy-pasted between the two deploy stages.
- [ ] 10. No secrets anywhere; every `task:` in your 4 YAML files is pinned to a major version; no `-latest` image (your checker proves it, criterion 8).
- [ ] 11. `.github/workflows/azure-devops.yml`: `push` on `task/**` with a paths filter (`skills/azure-devops/**` + the workflow file) and `workflow_dispatch`; exact runner label; `timeout-minutes` ≤ 10; `permissions: contents: read`; every `uses:` pinned to a 40-char SHA with a version comment; pip cache with `cache-dependency-path` listing both requirements files; runs the app's 12 tests, your checker tests, `check-jsonschema` (pinned version) on your 4 YAML files, `CP` on them (must exit 0), `CP --json FP/messy.yml` asserting the exit code is **exactly 1** (the job must fail on 0 or 2, and must not fail on 1), `python -m build --wheel` with a file-name check; writes a Markdown table to `$GITHUB_STEP_SUMMARY` (app tests passed, checker tests passed, your pipeline's violations = 0, messy.yml violations per rule, wheel file name). No secrets. Latest run green.
- [ ] 12. `GHA-vs-AZDO.md`: a table of **12+ rows** (concept | GitHub Actions | Azure Pipelines | official doc link) covering at least triggers, jobs/needs vs dependsOn, runners vs pools/agents, matrix vs `each`/`strategy.matrix`, setup-python vs `UsePythonVersion@0`, cache, artifacts, environments + approvals, secrets vs variable groups/Key Vault, reusable workflows/composite actions vs templates, `if:` vs `condition:`; a section explaining `$(var)`, `$[ ]` and `${{ }}` (when each is evaluated) with one example of each **from your own pipeline**; 3–5 sentences "which would I pick and when", in your own words.
- [ ] 13. `README.md` has every TODO section filled: badge; stage diagram; what each template does and its parameters; exact local commands; rules table with why each rule matters; link to a green run, messy.yml counts per rule and the wheel file name; stretch result or "not attempted"; 3 "what I learned" bullets.
- [ ] 14. `skeleton/` removed; no TODO-only files left; `git diff <the Task Creator's "task: 2026-11-30 ..." commit> -- skills/azure-devops/app skills/azure-devops/fixtures` shows **no changes** (given code and fixtures unchanged); `.venv/`, `dist/`, `build/`, `*.egg-info/`, `__pycache__/`, coverage and JUnit files not committed; 3+ commits of your own; no secrets.

## Unstick table

| Symptom | Where to look (official docs) |
|---|---|
| Stages vs jobs vs steps, `dependsOn` | Azure Pipelines docs "Add stages, dependencies, & conditions" and the YAML schema reference (`stages.stage`, `jobs.job`) |
| How do I loop over Python versions? | "Template expressions" → *Each keyword*: `- ${{ each v in parameters.pythonVersions }}:` with the template call indented under it |
| Job name from `3.12` → `Test_py312` | "Template expressions" → functions: `${{ replace(parameters.pythonVersion, '.', '') }}` |
| Steps vs jobs vs stages templates | "Templates" → *Insert a template*: a steps template has top-level `steps:`, a jobs template `jobs:`, a stages template `stages:`; each declares its own typed `parameters:` |
| `$(var)` vs `$[ ]` vs `${{ }}` | "Define variables" → *Understand variable syntax*: compile time (`${{ }}`), runtime expression (`$[ ]`), macro at task run (`$(var)`) |
| Deployment job, environment, `runOnce` | "Deployment jobs" + "Create and target an environment"; in `runOnce.deploy` add `- download: current` with `artifact: wheel` |
| Prod only on main | "Conditions": `and(succeeded(), eq(variables['Build.SourceBranch'], 'refs/heads/main'))`; predefined variables page for `Build.SourceBranch` |
| Pip cache | "Pipeline caching" → *Python/pip* example (`Cache@2`, `key`, `restoreKeys`, `path: $(PIP_CACHE_DIR)`) |
| Test results / coverage tabs | Task reference `PublishTestResults@2`, `PublishCodeCoverageResults@2` (`summaryFileLocation` = your coverage.xml) |
| `check-jsonschema` options | check-jsonschema docs → *Builtin schemas* (`vendor.azure-pipelines`). If it rejects a `${{ each }}`/`${{ if }}` block that the Azure docs show as valid, keep the check on the other files, paste the exact error in README and explain |
| YAML error messages | PyYAML docs: catch `yaml.YAMLError`; `OSError` for missing files |
| Exit code must be exactly 1 in CI | Bash: `set +e; python3 tools/check_pipeline.py --json ... > messy.json; rc=$?; set -e; test "$rc" -eq 1` (GitHub docs "Workflow syntax" → `defaults.run.shell`, bash runs with `-e`) |
| Pinning actions | GitHub docs "Security hardening for GitHub Actions" → "Using third-party actions"; find the SHA on each action's Releases page |
| Job summary | GitHub docs "Workflow commands" → *Adding a job summary* |

## Stretch goals (optional, not graded)

- **Run it in Azure DevOps for real** (free): create an organization at dev.azure.com, a project, then Pipelines → New pipeline → GitHub → this repo → *Existing Azure Pipelines YAML file* → `skills/azure-devops/azure-pipelines.yml`. Free Microsoft-hosted parallelism needs a request form (see "Configure and pay for parallel jobs"); without it, register a **self-hosted Linux agent** in a Codespace ("Self-hosted Linux agents") and add a `useSelfHosted` boolean parameter that switches the pool. Screenshot the stage graph and the Tests tab.
- Add an **approval check** on the `semverkit-prod` environment ("Define approvals and checks") and show the waiting stage.
- A `--fix` mode in the checker that rewrites `-latest` images to a version you pass in.
- AZ007: a stage template parameter used but never declared (needs a regex over `${{ parameters.x }}`).
- Port your linter to run as an Azure Pipelines step in the Build stage, failing the run on violations.

## Resources (official docs only)

- Azure Pipelines YAML schema: https://learn.microsoft.com/en-us/azure/devops/pipelines/yaml-schema/
- Stages, dependencies & conditions: https://learn.microsoft.com/en-us/azure/devops/pipelines/process/stages
- Templates: https://learn.microsoft.com/en-us/azure/devops/pipelines/process/templates
- Template expressions (`each`, functions): https://learn.microsoft.com/en-us/azure/devops/pipelines/process/template-expressions
- Runtime parameters: https://learn.microsoft.com/en-us/azure/devops/pipelines/process/runtime-parameters
- Variables and the 3 syntaxes: https://learn.microsoft.com/en-us/azure/devops/pipelines/process/variables
- Expressions: https://learn.microsoft.com/en-us/azure/devops/pipelines/process/expressions
- Conditions: https://learn.microsoft.com/en-us/azure/devops/pipelines/process/conditions
- Predefined variables: https://learn.microsoft.com/en-us/azure/devops/pipelines/build/variables
- Deployment jobs: https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs
- Environments: https://learn.microsoft.com/en-us/azure/devops/pipelines/process/environments
- Approvals and checks: https://learn.microsoft.com/en-us/azure/devops/pipelines/process/approvals
- Python in Azure Pipelines: https://learn.microsoft.com/en-us/azure/devops/pipelines/ecosystems/python
- Pipeline caching: https://learn.microsoft.com/en-us/azure/devops/pipelines/release/caching
- `UsePythonVersion@0`: https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/use-python-version-v0
- `PublishTestResults@2`: https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/publish-test-results-v2
- `PublishCodeCoverageResults@2`: https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/publish-code-coverage-results-v2
- `PublishPipelineArtifact@1`: https://learn.microsoft.com/en-us/azure/devops/pipelines/tasks/reference/publish-pipeline-artifact-v1
- Parallel jobs (free grant): https://learn.microsoft.com/en-us/azure/devops/pipelines/licensing/concurrent-jobs
- Self-hosted Linux agent: https://learn.microsoft.com/en-us/azure/devops/pipelines/agents/linux-agent
- GitHub: Migrating from Azure Pipelines to GitHub Actions: https://docs.github.com/en/actions/migrating-to-github-actions/manually-migrating-to-github-actions/migrating-from-azure-pipelines-to-github-actions
- check-jsonschema: https://check-jsonschema.readthedocs.io/en/stable/
- PyYAML: https://pyyaml.org/wiki/PyYAMLDocumentation
- Python `argparse`: https://docs.python.org/3/library/argparse.html · `unittest`: https://docs.python.org/3/library/unittest.html
- Python packaging (`python -m build`): https://packaging.python.org/en/latest/tutorials/packaging-projects/
