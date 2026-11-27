# Kubernetes incident drill on Kind: debug 4 broken manifests in GitHub Actions, smoke test, harden, postmortem

- **Date:** 2026-11-27 (Friday)
- **Track:** Skills track, day 5 (topic: **Kubernetes (Kind)** + **incident troubleshooting**)
- **Estimated time:** ~5 hours: **10 min first push**, **20 min setup/reading**, **C1 (60 min)**, **C2 (100 min)**, **C3 (~110 min)**
- **Branch:** `task/2026-11-27`
- **Work folder:** `skills/k8s-kind/` (the workflow goes to `.github/workflows/k8s-kind.yml` at the repo root)

> `skills/k8s-kind/broken/` is the **incident scenario**: manifests that were deployed and broke the service. You don't edit them. Skeleton files in `skills/k8s-kind/skeleton/` contain only TODO comments describing *what* each file must do. You write every line of YAML, bash and Markdown yourself.

## Welcome back

The pause is over. Nothing has been pushed to the earlier branches yet, and that's fine. Today is a fresh start that **doesn't build on any earlier task**. The branches `task/2026-11-16` to `task/2026-11-20` stay parked: push to any of them later and say `review now task/<date>` in Agent Hub.

- **It all runs in the browser.** Kind runs *inside* the GitHub Actions runner, so you need no Docker, no cloud account and no local kubectl. The Actions log is your terminal. (A Codespace with kind works too if you like faster feedback; see Setup.)
- **It's a puzzle with a known answer.** The ticket says there are exactly 4 faults, each with a different symptom. You find them one at a time, and `kubectl` tells you when you're right.
- **The pass line is C1.** Getting a Kind cluster up in CI and reading the first error from it is already a real result.
- **Days not fitting?** One line in Agent Hub, thread *tasks*: `lighter tasks`, `pause until <date>`, `weekends only`. The next brief adapts.

## Goal

Read the ticket (`skills/k8s-kind/TICKET.md`). Stand up a throwaway Kubernetes cluster with Kind in GitHub Actions, apply the broken manifests, and use `kubectl get / describe / events / endpoints` to diagnose 4 faults one by one. Fix them in a copy (`manifests/`), prove the fix with a scripted smoke test in CI, then harden the Deployment (2 replicas, resources, non-root, read-only filesystem, probes) and write a blameless postmortem.

## Why it matters for DevOps jobs

The AGCO IT DevOps intern posting asks for "basic Kubernetes", GitHub Actions and monitoring. In interviews, "a pod is stuck in X, what do you do?" is the classic Kubernetes question, and `ImagePullBackOff`, `CreateContainerConfigError`, `0/1 Ready` and "Service has no endpoints" are the four you'll meet most often in real work. Running Kind inside CI is also how teams test manifests before they reach a real cluster. And a blameless postmortem with action items is how DevOps teams turn an outage into a fix that sticks.

## First push (10 min, no code) → criterion 0

Browser route: on https://github.com/huncho-lab/devops-daily switch to `task/2026-11-27`, open `days/2026-11-27/NOTES.md`, click the pencil, fill the 3 top lines, **Commit changes** to `task/2026-11-27`.

Terminal route:

```bash
git fetch origin && git switch task/2026-11-27
# edit days/2026-11-27/NOTES.md (3 lines at the top)
git add days/2026-11-27/NOTES.md && git commit -m "notes: start 2026-11-27" && git push
```

If anything fails, paste the exact error into Agent Hub (thread *tasks* or *review*). That counts as today's result.

## Setup (20 min)

1. Read `skills/k8s-kind/TICKET.md` and the 4 files in `broken/`. **Don't fix anything yet.** Write down in NOTES.md what you *expect* to go wrong; you'll compare later.
2. Pick a route:
   - **Browser only (recommended):** press `.` on the repo page (github.dev editor), or edit files on github.com. Every push runs your workflow; read results in the **Actions** tab.
   - **Codespace (optional, faster loop):** Code → Codespaces → create on `task/2026-11-27`. The default image has Docker. Install kind and kubectl following the official pages linked under Resources, then `kind create cluster`. Stop the Codespace when done.
3. Move `skeleton/k8s-kind.yml` → `.github/workflows/k8s-kind.yml` (repo root), `skeleton/scripts/smoke-test.sh` → `scripts/smoke-test.sh`, `skeleton/INCIDENT.md` and `skeleton/README.md` → `skills/k8s-kind/`. Delete `skeleton/` once everything is moved (criterion 14).

### Unstick table

| Symptom | Where to look (official docs) |
|---|---|
| Workflow doesn't run after push | Check the `paths` filter covers both `skills/k8s-kind/**` and `.github/workflows/k8s-kind.yml`; GitHub docs "Workflow syntax → on.push.paths" |
| `Invalid workflow file` | The Actions tab shows the line. Common: tabs instead of spaces, or a TODO left in the YAML |
| Not sure how to pin an action to a SHA | Open the action's repo → Releases → the tag → copy the full commit SHA; GitHub docs "Security hardening for GitHub Actions → Using third-party actions" |
| `kubectl rollout status` times out and the job stops before diagnostics | Give the diagnostics step `if: always()`; GitHub docs "Expressions → Status check functions" |
| `The connection to the server localhost:8080 was refused` | The cluster isn't created, or kubeconfig isn't set. Kind's quick start, "Interacting with your cluster" |
| Pod status `ImagePullBackOff` / `ErrImagePull` | `kubectl describe pod` → Events. Kubernetes docs "Images" and "Debug Pods" |
| `CreateContainerConfigError` | `kubectl describe pod` → the event message names the problem. Kubernetes docs "ConfigMaps → Using ConfigMaps as environment variables" |
| Pod `Running` but `0/1` READY | `kubectl describe pod` → probe events. Kubernetes docs "Configure Liveness, Readiness and Startup Probes" |
| Service exists but curl gets nothing | `kubectl get endpointslices -n statuspage` empty? Kubernetes docs "Debug Services" |
| Port-forward works locally but not in CI | It takes a second to start: retry curl in a loop; kill it with `trap` on exit |
| After securityContext changes the pod crashes | Read `kubectl logs`. Ports below 1024 need root; that's why C3 moves whoami to 8080 (`WHOAMI_PORT_NUMBER`, see the traefik/whoami README) |

## Plan

### C1, pass line (60 min): get the cluster up and see the first symptom
1. Write `.github/workflows/k8s-kind.yml` from the skeleton: triggers, exact runner label, timeout, `contents: read`, SHA-pinned actions.
2. Create a Kind cluster, `kubectl apply -f skills/k8s-kind/broken/`, wait briefly for the rollout (allowed to fail), then an `if: always()` diagnostics step.
3. Push. Open the run, find the pod status and the matching event line. Copy them into `INCIDENT.md` → Detection, with the run link.

### C2, fix and prove (100 min): 4 faults, 4 commits
4. `cp -r broken manifests` and point the workflow at `manifests/`.
5. Fix **one** fault, commit (`fix: <symptom> ...`), push, read the next symptom in the run. Repeat 4 times. Fill one row of the INCIDENT.md table per fault.
6. Write `scripts/smoke-test.sh` (port-forward, retrying curl, assertions, trap). Add it to the workflow after `kubectl rollout status`.
7. Print the endpointslices in CI to show ready addresses.

### C3, harden and prove again (110 min)
8. In `manifests/`: 2 replicas, CPU/memory requests and limits, RollingUpdate with `maxUnavailable: 0`.
9. securityContext (non-root user 65534, no privilege escalation, read-only root filesystem, drop all capabilities). Move whoami to port 8080 with `WHOAMI_PORT_NUMBER` from the ConfigMap; keep the Service on port 80. Liveness + readiness on `/health`.
10. Validate `manifests/` before applying (kubeconform `-strict`, or a server-side dry run).
11. ConfigMap drill in CI: change the name, show running pods still serve the old one, roll the Deployment, smoke test with the new name. Explain why in the README.
12. Step summary, finish INCIDENT.md and README.md (3 runs measured).

## Acceptance criteria (graded at 21:12)

Paths are relative to `skills/k8s-kind/` unless they start with `.github/` or `days/`. "In CI" means visible in the log of the **latest** run of `k8s-kind.yml` on `task/2026-11-27`, unless stated otherwise.

**First push**
- [ ] **0.** `days/2026-11-27/NOTES.md` has the 3 top lines filled in (or an error pasted in Agent Hub), committed by you and pushed.

**C1, pass line**
- [ ] **1.** `.github/workflows/k8s-kind.yml` exists: `push` on `task/**` with a `paths` filter covering `skills/k8s-kind/**` and the workflow file, plus `workflow_dispatch`; exact runner label (not `ubuntu-latest`); `timeout-minutes` ≤ 15; top-level `permissions: contents: read`; every `uses:` pinned to a full 40-character SHA with a version comment.
- [ ] **2.** The workflow creates a Kind cluster, applies manifests, and has an `if: always()` diagnostics step printing pods (`-o wide`), pod descriptions, events sorted by time and endpoints/endpointslices for namespace `statuspage`.
- [ ] **3.** At least one run on this branch applied `broken/` and its log shows `ImagePullBackOff` or `ErrImagePull`; its link is in `INCIDENT.md`.
- [ ] **4.** `INCIDENT.md` → Detection quotes the first symptom exactly as kubectl printed it (status value + event message).

**C2, fix and prove**
- [ ] **5.** `manifests/` contains the fixed copy; `broken/` is byte-for-byte unchanged from the Task Creator's commit.
- [ ] **6.** All 4 faults are fixed, each in its own commit whose message names the symptom; the INCIDENT.md table has 4 rows (symptom, kubectl command, root cause, fix commit SHA) and they match the real faults.
- [ ] **7.** In CI: `kubectl rollout status deployment/whoami -n statuspage` succeeds on `manifests/`.
- [ ] **8.** `scripts/smoke-test.sh <name>` (executable, mode 100755): port-forwards `svc/whoami` port 80, retries, asserts HTTP 200 + `Name: <name>` on `/` and 200 on `/health`, cleans up the port-forward with `trap`, exits 2 without an argument and 1 on failure; `shellcheck` prints nothing; it runs in CI and passes.
- [ ] **9.** In CI: the endpoints/endpointslices output shows at least one ready address for `whoami`.

**C3, harden and prove again**
- [ ] **10.** `manifests/deployment.yaml`: `replicas: 2`; CPU and memory requests **and** limits; `strategy: RollingUpdate` with `maxUnavailable: 0`.
- [ ] **11.** Container securityContext: `runAsNonRoot: true`, `runAsUser: 65534`, `allowPrivilegeEscalation: false`, `readOnlyRootFilesystem: true`, `capabilities.drop: ["ALL"]`; whoami listens on 8080 via `WHOAMI_PORT_NUMBER` from the ConfigMap; the Service still exposes port 80; both pods Ready and the smoke test green in CI.
- [ ] **12.** Both a liveness and a readiness probe on `/health`.
- [ ] **13.** CI validates `manifests/` (kubeconform `-strict` or `kubectl apply --dry-run=server`) before applying, and runs the ConfigMap drill: after changing the name, it shows the old name is still served, rolls the Deployment, and the smoke test passes with the new name. A short Markdown summary is written to `$GITHUB_STEP_SUMMARY`.
- [ ] **14.** `INCIDENT.md` has every section filled (incl. 3+ action items) and `README.md` every TODO section (badge, how to run, hardening reasons, measurements from 3 green runs, drill result, 3 "what I learned" bullets); `skeleton/` removed; no TODO-only files left; no secrets committed.

## Stretch goals

- Add a `PodDisruptionBudget` (`minAvailable: 1`) and show `kubectl drain` on the Kind node respects it (multi-node Kind config needed).
- Turn the ConfigMap drill into an automatic rollout: put a checksum of the ConfigMap in a pod annotation (the pattern Helm uses), and explain it in the README.
- Add a NetworkPolicy that only allows traffic to port 8080. Note in the README whether Kind's default CNI enforces it (check the kind docs).
- Make the workflow fail on purpose if anyone edits `broken/` (compare with `git diff` against the Task Creator's commit).

## Resources (official docs only)

- Kind quick start: https://kind.sigs.k8s.io/docs/user/quick-start/
- kind-action (GitHub Marketplace): https://github.com/marketplace/actions/kind-kubernetes-in-docker-action
- Install kubectl on Linux: https://kubernetes.io/docs/tasks/tools/install-kubectl-linux/
- Debug Pods: https://kubernetes.io/docs/tasks/debug/debug-application/debug-pods/
- Debug Services: https://kubernetes.io/docs/tasks/debug/debug-application/debug-service/
- Images and image pull errors: https://kubernetes.io/docs/concepts/containers/images/
- ConfigMaps: https://kubernetes.io/docs/concepts/configuration/configmap/
- Liveness, readiness and startup probes: https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/
- Security context: https://kubernetes.io/docs/tasks/configure-pod-container/security-context/
- Resource requests and limits: https://kubernetes.io/docs/concepts/configuration/manage-resources-containers/
- Deployments, rolling updates: https://kubernetes.io/docs/concepts/workloads/controllers/deployment/
- kubectl port-forward: https://kubernetes.io/docs/tasks/access-application-cluster/port-forward-access-application-cluster/
- kubeconform: https://github.com/yannh/kubeconform
- traefik/whoami (env vars, /health): https://github.com/traefik/whoami
- GitHub Actions workflow syntax: https://docs.github.com/en/actions/writing-workflows/workflow-syntax-for-github-actions
- GitHub Actions security hardening (pinning to SHAs): https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions
- Job summaries: https://docs.github.com/en/actions/writing-workflows/choosing-what-your-workflow-does/workflow-commands-for-github-actions#adding-a-job-summary
- Postmortem culture (Google SRE book): https://sre.google/sre-book/postmortem-culture/
