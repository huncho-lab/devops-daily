# Azure DevOps level 2: deploy to a Windows server with PowerShell, with a health gate and automatic rollback

- **Date:** 2026-12-10 (Thursday)
- **Track:** Skills track, day 18 (topic: **Azure DevOps + Windows Server**)
- **Estimated time:** ~5 hours: first push 10 min, setup 20 min, C1 90 min, C2 100 min, C3 80 min
- **Branch:** `task/2026-12-10`
- **Work folder:** `skills/azdo-windows/` (the GitHub Actions workflow goes to `.github/workflows/azdo-windows.yml`)

**This brief is shorter than the recent ones:** 10 criteria instead of 15, and 5 code files plus a README to write. If you only have 2 hours, do the first push and C1. That is a complete, reviewable result.

## Goal

Write `Deploy-Release.ps1`, a PowerShell script that puts a new version of a small web service on a Windows server, checks it is really healthy, and goes back to the old version by itself if it isn't. Test it with Pester on a real Windows Server 2022 runner in GitHub Actions. Then write the Azure DevOps pipeline that would run the same script on a company's own Windows VMs, one machine at a time.

Day 8 (30 Nov) was a Linux pipeline with templates and a linter. Today adds Windows, PowerShell, VM environments, rolling deployment and passing values between stages. You don't need to have done day 8.

You need no Azure account, card or token. The browser is enough, because GitHub Actions supplies the Windows machine.

## Why it matters for DevOps jobs

The AGCO posting asks for Azure DevOps and for Linux **and Windows** servers. None of your tasks so far touched Windows. Many manufacturing companies run internal apps on Windows VMs and deploy them from Azure Pipelines with PowerShell. After today you can answer:

- "How would you deploy to ten Windows servers without taking all of them down?"
- "The service is running. How do you know the deploy worked?"
- "How does the deploy stage know it got the same file the build stage made?"

## What you are given (don't edit)

`skills/azdo-windows/app/`:

- `app.py`: the service, fleetweb. Standard-library Python with `/healthz` and `/version`. It writes its own log file.
- `make_packages.py`: `python app/make_packages.py out` builds five packages and prints their SHA-256:

| Package | What happens when you deploy it | SHA-256 starts with |
|---|---|---|
| `fleetweb-1.0.0.zip` | works | `23c65811` |
| `fleetweb-1.1.0.zip` | works | `ddacce46` |
| `fleetweb-1.2.0.zip` | starts, but `/healthz` answers 503 | `a3ad9468` |
| `fleetweb-1.3.0.zip` | exits at startup with code 3 | `b117fcd9` |
| `fleetweb-1.4.0.zip` | healthy, but someone packed 1.1.0 again, so `/version` says 1.1.0 | `ddacce46` |

Each zip holds `app.py` and `release.json`. Start it with `python <dir>/app.py --port 8090 --log <file>`.

The files in `skeleton/` hold only TODO comments. You write all the PowerShell, YAML and docs.

## The script contract

```
./scripts/Deploy-Release.ps1 -Version 1.1.0 -PackagePath out/fleetweb-1.1.0.zip -Sha256 <64 hex> -TargetRoot <dir> [-Port 8090] [-TimeoutSec 15]
```

| Situation | Last output line | Exit code |
|---|---|---|
| New version passes the gate | `deploy: 1.1.0 OK` | 0 |
| This version is already active and healthy | `deploy: 1.1.0 already active` | 0 |
| Gate fails, a previous version exists | `deploy: 1.2.0 FAILED, rolled back to 1.1.0` | 1 |
| Gate fails on the first ever deploy | `deploy: 1.2.0 FAILED, no previous release` | 1 |
| Version is not `x.y.z`, package missing, or SHA-256 wrong | `deploy: invalid input: <reason>` | 2 |

- **Layout:** each version is unpacked to `<TargetRoot>/releases/<version>/`. `<TargetRoot>/state.json` holds `version`, `previous` (or null) and `pid` of the active release.
- **Gate:** within `TimeoutSec`, `/healthz` must answer 200 **and** `/version` must report the version you asked for.
- **Exit 2 changes nothing:** the running process and `state.json` stay as they were.
- **After a rollback:** the old version is running and healthy, and `state.json` has its version and its **new** pid.
- **After a failed first deploy:** nothing listens on the port and there is no `state.json`.
- **Log:** every attempt that gets past validation adds one line to `<TargetRoot>/deploy.log`: `<UTC ISO time> <version> <OK|SKIPPED|FAILED>`.

## First push (10 min, no code): criterion 0

On GitHub, switch to `task/2026-12-10`, open `days/2026-12-10/NOTES.md`, click the pencil, fill in the 3 top lines and commit to that branch. If something fails, paste the error in Agent Hub; that counts.

## Setup (20 min)

1. Read `app/app.py`. It is short, and everything you check comes from it.
2. Choose where to work:
   - **Windows laptop:** install PowerShell 7 and Python 3.12. This gives the fastest feedback.
   - **Codespace or WSL:** run `pwsh --version`. If it's missing, use the install page in Resources. The script can run on Linux too.
   - **Browser only:** press `.` on the repo page, push, and read the Actions log.
3. Move the files out of `skeleton/` to the same paths in `skills/azdo-windows/`, and `skeleton/azdo-windows.yml` to `.github/workflows/`. Delete `skeleton/`. Add `out/` to a `.gitignore`.

## Plan

### C1, pass line (90 min): a good deploy on Windows
1. (15 min) Validation: version, package, hash. Exit 2.
2. (40 min) Unpack, stop the old process, start the new one, gate, `state.json`, exit 0.
3. (10 min) The "already active" case.
4. (25 min) The workflow: on `windows-2022`, build the packages, then deploy 1.0.0, 1.0.0 again and 1.1.0. Push until green.

### C2 (100 min): bad releases and tests
5. (45 min) Rollback, and the first-deploy failure.
6. (55 min) Pester tests for every row of the contract table. Replace the workflow's manual deploys with the Pester run if you like.

### C3 (80 min): the Azure pipeline and the README
7. (50 min) `templates/windows-release.yml` and `azure-pipelines.yml`, then the schema check in CI.
8. (30 min) README.

## Acceptance criteria (graded by the evening review)

Paths are relative to `skills/azdo-windows/`. "In CI" means the latest run of `azdo-windows.yml` on `task/2026-12-10`.

**First push**
- [ ] 0. `days/2026-12-10/NOTES.md` has the 3 top lines filled in (or an error pasted in Agent Hub), committed by you and pushed.

**C1, pass line**
- [ ] 1. Validation: version `1.4`, a missing package and a wrong SHA-256 each give `deploy: invalid input: <reason>` and exit 2. A running release keeps the same pid, and `state.json` is unchanged.
- [ ] 2. Into an empty `TargetRoot`, deploying 1.0.0 and then 1.1.0 gives `deploy: <version> OK` and exit 0 each time. Afterwards `/version` reports 1.1.0, `state.json` has version 1.1.0, previous 1.0.0 and the live pid, and the 1.0.0 process is gone.
- [ ] 3. Deploying the active version again gives `deploy: <version> already active`, exit 0, and the pid does not change.
- [ ] 4. `.github/workflows/azdo-windows.yml` runs on push to `task/**` (with a paths filter) and on `workflow_dispatch`, with `permissions: contents: read`, a `windows-2022` job, `timeout-minutes` of 15 or less, and every `uses:` pinned to a full commit SHA with a version comment. The deploys of criterion 2 pass in it.

**C2, bad releases and tests**
- [ ] 5. With 1.1.0 active, deploying 1.2.0, 1.3.0 and 1.4.0 each gives `deploy: <version> FAILED, rolled back to 1.1.0` and exit 1. After each one `/healthz` is 200, `/version` reports 1.1.0, and `state.json` has version 1.1.0 with the live pid.
- [ ] 6. Deploying 1.2.0 into an empty `TargetRoot` gives `deploy: 1.2.0 FAILED, no previous release` and exit 1, with nothing listening on the port and no `state.json`. `deploy.log` matches the contract.
- [ ] 7. `tests/Deploy-Release.Tests.ps1` has 10 or more Pester 5 tests covering every row of the contract table and all three bad packages. They pass in CI on `windows-2022` with a pinned Pester version, and a failing test makes the job fail. PSScriptAnalyzer reports no Error or Warning on `scripts/`, or each suppressed rule has a written reason.

**C3, Azure pipeline and docs**
- [ ] 8. `azure-pipelines.yml` contains only its trigger settings and an `extends:` of `templates/windows-release.yml` with parameters. The template has typed parameters and three stages:
  - `Package` (hosted `windows-2022`) builds one zip, publishes it as a pipeline artifact, and sets its SHA-256 as an **output variable**.
  - `DeployStaging` and `DeployProd` are deployment jobs on `resourceType: VirtualMachine` environments, using the `rolling` strategy with `maxParallel: 1`. They run your `Deploy-Release.ps1` with the SHA-256 **read from the Package stage**, not recalculated from the downloaded file.
  - `DeployProd` runs only after staging succeeded and only on `main`.
  - Both files pass a pinned `check-jsonschema --builtin-schema vendor.azure-pipelines` in CI.
- [ ] 9. `README.md` has every section from the skeleton filled in, in your own words. `skeleton/` is gone, `app/` is unchanged, `out/` is not committed, no secrets are committed, and the branch has 3 or more commits of your own.

## Hints

| Problem | Where to look |
|---|---|
| Reading the exit code in a Pester test | Call the script in the same session: `$out = & $script @params`, then check `$LASTEXITCODE`. `exit 1` inside a script called with `&` returns to the caller. |
| A test or CI step hangs at the end | The service you started may still hold the output open. Don't launch the script through a second captured `pwsh` process, and stop every started process in `AfterEach`. |
| Port still in use after stopping the old version | `Stop-Process` returns before the process is gone. See `Wait-Process`. |
| The pid in `state.json` belongs to some other program | Windows reuses pids. Before you stop a process, compare its pid with the one `/version` reports. |
| `Invoke-RestMethod` throws on 503 or a refused connection | That is normal while waiting. Use `try`/`catch` inside the retry loop, with a short `-TimeoutSec`. |
| The gate waits the full timeout although the app crashed | Check `HasExited` on the process object from `Start-Process -PassThru`. |
| Paths that work on Windows and Linux | `Join-Path`; avoid hard-coded backslashes. |
| Passing the hash between stages | "Define variables", the part on output variables. Set it with `isOutput=true` in a named step, read it through `stageDependencies`. |
| Your script isn't on the VM | Deployment jobs don't check out the repo by default. Either add a checkout step or put the script in the artifact. Explain your choice in the README. |
| The schema check rejects YAML that the Azure docs show as valid | Paste the exact error in the README with the docs link. The reviewer will accept that. |

The packages and the service were tested on Linux before this was pushed. The PowerShell part has no reference solution, so if the contract seems impossible somewhere, say so in Agent Hub.

## Stretch goals (not graded)

- Support `-WhatIf` with `SupportsShouldProcess`.
- Keep only the 3 newest release folders, and never delete the active or previous one.
- Run the same Pester tests on `ubuntu-24.04` with a matrix.
- Run it for real: a free Azure DevOps organization and your own Windows PC registered as a VM resource in an environment.

## Resources (official docs)

- Deployment jobs and the rolling strategy: https://learn.microsoft.com/en-us/azure/devops/pipelines/process/deployment-jobs?view=azure-devops
- VM resources in environments: https://learn.microsoft.com/en-us/azure/devops/pipelines/process/environments-virtual-machines?view=azure-devops
- Templates and `extends`: https://learn.microsoft.com/en-us/azure/devops/pipelines/process/templates?view=azure-devops
- Why companies require `extends`: https://learn.microsoft.com/en-us/azure/devops/pipelines/security/templates?view=azure-devops
- Variables and output variables: https://learn.microsoft.com/en-us/azure/devops/pipelines/process/variables?view=azure-devops
- Expressions and stage dependencies: https://learn.microsoft.com/en-us/azure/devops/pipelines/process/expressions?view=azure-devops
- PowerShell docs (search a command name, e.g. `Get-FileHash`, `Expand-Archive`, `Start-Process`): https://learn.microsoft.com/en-us/powershell/
- Install PowerShell: https://learn.microsoft.com/en-us/powershell/scripting/install/installing-powershell
- Pester configuration (v5): https://pester.dev/docs/v5/usage/Configuration
- Pester, failing the build from a test script: https://pester.dev/tutorial/ci/test-script
- What is installed on `windows-2022`: https://github.com/actions/runner-images/blob/main/images/windows/Windows2022-Readme.md
- GitHub Actions workflow syntax: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax
- check-jsonschema: https://check-jsonschema.readthedocs.io/en/stable/
