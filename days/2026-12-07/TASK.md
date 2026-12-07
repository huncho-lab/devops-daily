# Kubernetes level 2: Kustomize dev/prod overlays, a zero-downtime rolling update you measure, and automatic rollback of a bad release, on Kind in GitHub Actions

- **Date:** 2026-12-07 (Monday)
- **Track:** Skills track, day 15 (topic: **Kubernetes (Kind)**, level 2)
- **Estimated time:** ~5 hours: **10 min first push**, **20 min setup/reading**, **C1 (70 min)**, **C2 (100 min)**, **C3 (~100 min)**
- **Branch:** `task/2026-12-07`
- **Work folder:** `skills/k8s-rollout/` (the workflow goes to `.github/workflows/k8s-rollout.yml` at the repo root)

> **Given, don't edit:** `skills/k8s-rollout/app/` (`app.py`, its 10 tests in `test_app.py`, and the `Dockerfile`). Skeleton files in `skills/k8s-rollout/skeleton/` contain only TODO comments saying *what* each file must do. You write every line of YAML, bash and Markdown yourself.

## Where this fits

Day 5 (27 Nov) was **debugging** someone else's broken manifests. Today you **own** the manifests and the release process: one base, two environments, and releases that users don't notice, including one that is broken on purpose. Every Kubernetes topic in the last 14 days has been used once, so Kubernetes is the least recently practised topic and comes back at level 2.

- **Browser is enough.** Kind runs inside the GitHub Actions runner, so you need no Docker, cloud account or local kubectl. A Codespace with kind is optional for a faster loop.
- **No registry, no token.** Images are built on the runner and loaded into Kind with `kind load docker-image`.
- **The pass line is C1.** A Kind cluster with your own image, deployed from a Kustomize overlay and checked by your smoke test, is already a good interview story.
- **Days not fitting?** One line in Agent Hub, thread *tasks*: `lighter tasks`, `pause until <date>`, `weekends only`. The next brief adapts. Earlier branches stay parked: push any time and say `review now task/<date>`.

## Goal

Write a Kustomize **base** for the given `quotes` service plus **dev** and **prod** overlays. In GitHub Actions, build three versions of the image (1.0.0, 1.1.0 and a broken 1.2.0 whose readiness never passes), load them into a 3-node Kind cluster, and deploy with your own `deploy.sh`, which waits for the rollout and **undoes it automatically** when it fails. Then prove with an in-cluster probe that rolling prod from 1.0.0 to 1.1.0 drops **zero** requests, and record the numbers from a naive run for comparison.

## Why it matters for DevOps jobs

"How do you deploy without downtime?" and "What happens when a deploy goes bad?" are two of the most common Kubernetes interview questions. The honest answer touches readiness vs liveness, `maxUnavailable`/`maxSurge`, `preStop` and the endpoint-removal race, `progressDeadlineSeconds`, `rollout undo`, PodDisruptionBudgets and per-environment config. Kustomize is built into `kubectl` and widely used (Argo CD and Flux render it natively), and testing manifests on Kind in CI is how teams catch these problems before production. The AGCO posting names Kubernetes, GitHub Actions and monitoring together; this task touches all three.

## The given service (`app/app.py`)

| Endpoint | Behaviour |
|---|---|
| `GET /healthz` | always `200 {"status":"ok"}` (use for **liveness**) |
| `GET /readyz` | `503` for `STARTUP_DELAY_SECONDS` (default 3) after start, `503` forever if `FAIL_READINESS=true`, else `200` (use for **readiness**) |
| `GET /version` | `{"version", "env", "pod", "uid"}`: `version` from the image build arg, `env` from `APP_ENV` |
| `GET /` | `{"greeting", "quote", "version", "pod"}`: `greeting` from `GREETING` |

It listens on `PORT` (8080), runs as uid 10001, and, like many real apps, **does not drain on SIGTERM**: it stops at once. Losing no requests is the platform's job today.

Build commands (from `skills/k8s-rollout/app`):

```bash
docker build -t quotes:1.0.0 --build-arg APP_VERSION=1.0.0 .
docker build -t quotes:1.1.0 --build-arg APP_VERSION=1.1.0 .
docker build -t quotes:1.2.0 --build-arg APP_VERSION=1.2.0 --build-arg FAIL_READINESS=true .   # bad release
```

Given files' sha256 (criterion 14 checks they're unchanged):

```
5e96b93ad5cd4d11cf4ca0dcb5acd46532e55cedf81b24d9e26b56f6b13034cb  app/Dockerfile
ac86d4540fc934e0ab8bdb62819139760dddd26d4047ae15fbe33972670dd698  app/app.py
80b3eea4efb95801cc4d5d5df3b476e0641968382172a174b691191e0b476f34  app/test_app.py
```

## First push (10 min, no code) → criterion 0

Browser route: on https://github.com/huncho-lab/devops-daily switch to `task/2026-12-07`, open `days/2026-12-07/NOTES.md`, click the pencil, fill the 3 top lines, **Commit changes** to `task/2026-12-07`.

Terminal route:

```bash
git fetch origin && git switch task/2026-12-07
# edit days/2026-12-07/NOTES.md (3 lines at the top)
git add days/2026-12-07/NOTES.md && git commit -m "notes: start 2026-12-07" && git push
```

If anything fails, paste the exact error into Agent Hub (thread *tasks* or *review*). That counts as today's result.

## Setup (20 min)

1. Read `app/app.py` (about 130 lines) and this brief. Fill the **predictions** in NOTES.md before you build.
2. Move the skeleton files to the paths written on their first line (`MOVE TO:`): `k8s/base/*`, `k8s/overlays/dev/*`, `k8s/overlays/prod/*`, `kind-config.yaml`, `scripts/*.sh` (keep mode 100755), `README.md`, and `k8s-rollout.yml` → `.github/workflows/k8s-rollout.yml`. Delete `skeleton/` once everything is moved.
3. Pick a route: **browser** (press `.` on the repo page for github.dev, read results in the Actions tab) or **Codespace** (install kind + kubectl from the official pages below, `kind create cluster --config kind-config.yaml`, stop the Codespace when done).

### Target layout

```
skills/k8s-rollout/
├── app/                      (given)
├── kind-config.yaml
├── k8s/
│   ├── base/                 kustomization.yaml, deployment.yaml, service.yaml
│   └── overlays/
│       ├── dev/              kustomization.yaml, namespace.yaml
│       └── prod/             kustomization.yaml, namespace.yaml, pdb.yaml, hpa.yaml, <your patch file(s)>
├── scripts/                  smoke.sh, deploy.sh, probe.sh
└── README.md
```

### Unstick table

| Symptom | Where to look (official docs) |
|---|---|
| Workflow doesn't run after push | The `paths` filter must cover `skills/k8s-rollout/**` **and** `.github/workflows/k8s-rollout.yml` |
| Pods `ErrImagePull` / `ImagePullBackOff` for `quotes:1.0.0` | The image wasn't loaded into Kind (`kind load docker-image`), or `imagePullPolicy` is `Always`. kind docs "Loading an Image Into Your Cluster" |
| `kubectl kustomize` error `no matches for Id ConfigMap...` with `behavior: merge` | The overlay's generator `name` must match the base's exactly. Kustomize docs "configMapGenerator" |
| ConfigMap is called `quotes-config` without a suffix | You disabled the hash suffix; criterion 9 needs it. Kustomize docs "generatorOptions" |
| Labels only on metadata, Service selects nothing | Use the Kustomize `labels` field with `includeSelectors: true` (or `commonLabels`); check `kubectl get endpointslices` |
| `kubeconform` fails on `Kustomization` | Validate the **rendered** output (`kubectl kustomize ... \| kubeconform ...`), not the kustomization.yaml files |
| `rollout status` succeeds but users still saw errors | Readiness gates *new* pods; *old* pods still get traffic for a moment after SIGTERM. Kubernetes docs "Pod Lifecycle → Termination of Pods" and "Container Lifecycle Hooks" |
| `preStop: sleep:` rejected | The native sleep action needs Kubernetes ≥ 1.30 (pin a kind release whose default node is ≥ 1.30), or use `exec: command: ["sleep","5"]` (the image has `sleep`) |
| Bad release: `rollout status` hangs until the job times out | Give it `--timeout`, and set `progressDeadlineSeconds` on the Deployment. Kubernetes docs "Deployments → Failed Deployment" |
| `deploy.sh 1.2.0` exit code makes the job fail | You want to *assert* exit 1, e.g. `rc=0; ./deploy.sh prod 1.2.0 \|\| rc=$?; test "$rc" -eq 1` |
| probe pod `ImagePullBackOff` | Pin a real tag of `curlimages/curl`, or `docker pull` it on the runner and `kind load` it |
| Probe counts are always 0 even for the naive run | You may be reusing one connection, or the rollout finished before the probe started: start the probe first, sleep 5 s, then deploy |
| HPA shows `<unknown>/70%` | Expected: Kind has no metrics-server. Graded is that the HPA object exists and is valid (stretch goal installs metrics-server) |

## Plan

### C1, pass line (70 min): your image, your manifests, a smoke test
1. `kind-config.yaml`: 1 control-plane + 2 workers, pinned node image.
2. `k8s/base`: Deployment (probes, resources, securityContext), Service, kustomization with a `configMapGenerator` and an `images:` entry.
3. `k8s/overlays/dev`: namespace `quotes-dev`, merged ConfigMap values.
4. Workflow job `static`: unit tests, shellcheck, render + kubeconform both overlays.
5. Workflow job `kind`: build the 3 images, create the cluster, load images, `kubectl apply -k` the dev overlay (or `deploy.sh dev 1.0.0` once C2 is done), `rollout status`, `smoke.sh quotes-dev 1.0.0 1`.

### C2, environments + safe deploys (100 min)
6. `k8s/overlays/prod`: 3 replicas, bigger resources, topology spread, PDB, HPA.
7. `scripts/deploy.sh`: renders with the requested tag without editing committed files, applies, waits, and undoes on failure.
8. CI: prod 1.0.0 → smoke; prod 1.1.0 → smoke; **bad release** 1.2.0 → assert exit 1 → smoke still says 1.1.0.

### C3, measure it (100 min)
9. `scripts/probe.sh`: an in-cluster curl loop against the Service; count non-200.
10. **Naive run first**: push once *without* `preStop`/`maxUnavailable: 0`/`minReadySeconds` (or with readiness removed) and run the probe during 1.0.0 → 1.1.0; write the number down with the run link.
11. Harden the Deployment (strategy, `minReadySeconds`, `preStop`, `terminationGracePeriodSeconds`, `progressDeadlineSeconds`) until the probe shows 0 non-200. Explain in the README which setting fixed what.
12. ConfigMap hash drill, step summary, README.

## Acceptance criteria (graded at 21:12)

Paths are relative to `skills/k8s-rollout/` unless they start with `.github/` or `days/`. "In CI" means visible in the log of the **latest** run of `k8s-rollout.yml` on `task/2026-12-07`, unless stated otherwise.

**First push**
- [ ] **0.** `days/2026-12-07/NOTES.md` has the 3 top lines filled in (or an error pasted in Agent Hub), committed by you and pushed.

**C1, pass line**
- [ ] **1.** `.github/workflows/k8s-rollout.yml`: `push` on `task/**` with a `paths` filter covering `skills/k8s-rollout/**` and the workflow file, plus `workflow_dispatch`; top-level `permissions: contents: read`; `concurrency` per workflow + ref; jobs `static` (`ubuntu-24.04`, `timeout-minutes` ≤ 10) and `kind` (`needs: static`, `ubuntu-24.04`, `timeout-minutes` ≤ 20); every `uses:` pinned to a 40-char SHA with a version comment; kind version and node image pinned (`kind-config.yaml` has 1 control-plane + 2 workers).
- [ ] **2.** `k8s/base`: Deployment `quotes` with `imagePullPolicy: IfNotPresent`, port 8080 named `http`, `envFrom` the generated ConfigMap, readinessProbe on `/readyz`, livenessProbe on `/healthz`, CPU + memory requests **and** limits, `runAsNonRoot`, `runAsUser: 10001`, `allowPrivilegeEscalation: false`, `readOnlyRootFilesystem: true`, `capabilities.drop: ["ALL"]`, `seccompProfile: RuntimeDefault`; Service `quotes` port 80 → `http`; kustomization with `labels` (incl. selectors), `configMapGenerator` `quotes-config` (APP_ENV, GREETING, STARTUP_DELAY_SECONDS) with the hash suffix kept, and `images:` for `quotes`.
- [ ] **3.** `k8s/overlays/dev` renders to namespace `quotes-dev`, 1 replica, `APP_ENV=dev`, `GREETING=servus` (`behavior: merge`); job `static` runs the 10 given unit tests, `shellcheck scripts/*.sh` clean, and a pinned `kubeconform -strict -summary` on the rendered dev **and** prod overlays with 0 errors.
- [ ] **4.** In CI: the 3 images are built and loaded into Kind; the dev overlay is deployed with tag 1.0.0 and `smoke.sh quotes-dev 1.0.0 1` prints `smoke: 6/6 passed`.

**C2, environments + safe deploys**
- [ ] **5.** `scripts/smoke.sh <namespace> <version> <replicas>` (100755, shellcheck clean): fewer than 3 args → exit 2 + usage on stderr; port-forward to `svc/quotes` with retry and a `trap` cleanup; 6 checks `ready_replicas`, `version`, `env`, `readyz`, `non_root`, `config_hashed`, one `PASS`/`FAIL` line each, all always run; last line `smoke: <n>/6 passed`; exit 0 only at 6/6, else 1.
- [ ] **6.** `k8s/overlays/prod` renders to namespace `quotes-prod`, 3 replicas, `APP_ENV=prod`, `GREETING=jo napot`, larger requests/limits than base via a patch, a `topologySpreadConstraints` entry on `kubernetes.io/hostname`, PodDisruptionBudget `minAvailable: 2` and an `autoscaling/v2` HPA (min 3, max 6, CPU 70 %); in CI after the 1.0.0 deploy, `kubectl get pods -o wide` shows the 3 pods on **both** worker nodes and smoke prints 6/6.
- [ ] **7.** `scripts/deploy.sh <dev|prod> <x.y.z>` (100755, `set -euo pipefail`, shellcheck clean): bad args → exit 2, nothing applied; sets the image tag **without modifying committed files** (`git status --porcelain` empty after the kind job's deploys, printed in CI); `rollout status` with a `--timeout`; success → `deploy: <tag> to <overlay> OK in <s>s`, exit 0; failure → `rollout undo`, waits for it, prints `deploy: <tag> to <overlay> FAILED, rolled back to <prev>` and the failing pod's events on stderr, exit 1.
- [ ] **8.** In CI, in this order on prod: 1.0.0 → exit 0; 1.1.0 → exit 0 + smoke `1.1.0 3` 6/6; 1.2.0 → exit code asserted **exactly 1**, log shows `rolled back to 1.1.0`, then smoke `1.1.0 3` 6/6; `kubectl rollout history deployment/quotes -n quotes-prod` printed.

**C3, measure it**
- [ ] **9.** ConfigMap drill in CI: renders prod as committed and from a temp copy with a different `GREETING`, prints both ConfigMap names (`quotes-config-<hash>`), asserts they differ; README explains in 3-5 sentences why the suffix makes a config change roll the pods (and compares it with the manual restart on day 5).
- [ ] **10.** Base Deployment hardened for rollouts: `strategy: RollingUpdate` with `maxUnavailable: 0` and `maxSurge: 1`, `minReadySeconds` ≥ 3, `progressDeadlineSeconds` ≤ 120, `revisionHistoryLimit` set, a `preStop` hook (native `sleep` or `exec sleep`) shorter than `terminationGracePeriodSeconds`.
- [ ] **11.** `scripts/probe.sh <namespace> <seconds>` (100755, shellcheck clean, exit 2 without args): runs a pinned curl image as a pod **inside** the cluster against `http://quotes.<namespace>.svc.cluster.local/version`, about 10 requests/s, a new connection per request, deletes the pod afterwards; last line `probe: <bad>/<total> non-200 during <s>s`; exit 0 only when bad = 0. In CI it runs in the background **during** `deploy.sh prod 1.1.0` and reports **0 non-200 with total ≥ 200**.
- [ ] **12.** README zero-downtime table with ≥ 2 run links: one naive run (its probe number, whatever it was) and the hardened run (0), plus 4-6 sentences explaining the endpoint-removal race and which setting fixed what.
- [ ] **13.** `if: always()` diagnostics (`get all -o wide` in both namespaces, events sorted by `.lastTimestamp` or `.metadata.creationTimestamp`, `describe deployment quotes -n quotes-prod`, logs of one prod pod); a table in `$GITHUB_STEP_SUMMARY` with: unit tests, kubeconform, dev smoke, prod 1.0.0/1.1.0/1.2.0 exit codes + seconds, probe result, ConfigMap names, final version served; latest run both jobs green.
- [ ] **14.** README every section (badge, layout, Mermaid diagram, dev-vs-prod table, zero-downtime table, bad-release drill output, hash-suffix explanation, how to run, 3 "what I learned"); `skeleton/` removed; no TODO-only files left; `app/` unchanged (sha256 above); scripts mode 100755; no kubeconfig, `__pycache__` or secrets committed; 3+ own commits.

## Hints (no solutions)

- `kubectl kustomize <dir>` renders; `kubectl apply -k <dir>` applies. `kustomize edit set image` exists only in the standalone `kustomize` binary; `kubectl` doesn't have `edit`. Either install a pinned kustomize release in CI or find another way to change only the tag in a **temp copy**.
- The endpoint-removal race: when a pod is deleted, the kubelet sends SIGTERM and, in parallel, the control plane removes the pod from EndpointSlices; kube-proxy on every node updates a moment later. Anything that arrives in that gap hits a process that's already gone. Think about which side you can delay.
- `maxUnavailable: 0` keeps all old pods until a new one is Ready; `minReadySeconds` makes "Ready" mean "Ready and stayed Ready for N seconds".
- `rollout undo` goes back to the previous ReplicaSet, which still references the *previous* hashed ConfigMap. That's why `kubectl apply` without `--prune` leaving old ConfigMaps behind is useful here.
- PDBs protect against **voluntary** disruptions (drain), not against rolling updates. Say that in the README; interviewers like the distinction.
- Read `kubectl` JSON with `-o jsonpath='{...}'`; no jq needed.

## Stretch goals

- Install metrics-server in Kind (it needs `--kubelet-insecure-tls` there), generate load with a pod, and show the HPA scaling from 3 upwards; put the `kubectl get hpa -w` output in the README.
- `kubectl drain` one worker and show the PDB keeping 2 pods available (print the eviction errors).
- A NetworkPolicy allowing only port 8080 from pods labelled `role=client`; check in the kind docs whether the default CNI of your pinned kind version enforces it, and test it.
- Add a `staging` overlay that reuses prod via `resources: [../prod]` with 2 replicas, and explain overlay-on-overlay in the README.

## Resources (official docs only)

- kind quick start (configs, multi-node, loading images): https://kind.sigs.k8s.io/docs/user/quick-start/
- kind releases (versions + node images): https://github.com/kubernetes-sigs/kind/releases
- Kustomize in kubectl: https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/
- Kustomize reference (configMapGenerator, images, labels, patches, replicas): https://kubectl.docs.kubernetes.io/references/kustomize/kustomization/
- Deployments (rolling update, maxUnavailable/maxSurge, progressDeadlineSeconds, rollback): https://kubernetes.io/docs/concepts/workloads/controllers/deployment/
- Pod lifecycle, termination: https://kubernetes.io/docs/concepts/workloads/pods/pod-lifecycle/#pod-termination
- Container lifecycle hooks (preStop, sleep action): https://kubernetes.io/docs/concepts/containers/container-lifecycle-hooks/
- Liveness, readiness and startup probes: https://kubernetes.io/docs/tasks/configure-pod-container/configure-liveness-readiness-startup-probes/
- Security context: https://kubernetes.io/docs/tasks/configure-pod-container/security-context/
- Topology spread constraints: https://kubernetes.io/docs/concepts/scheduling-eviction/topology-spread-constraints/
- PodDisruptionBudget: https://kubernetes.io/docs/tasks/run-application/configure-pdb/
- HorizontalPodAutoscaler: https://kubernetes.io/docs/tasks/run-application/horizontal-pod-autoscale/
- kubectl rollout: https://kubernetes.io/docs/reference/kubectl/generated/kubectl_rollout/
- kubectl port-forward: https://kubernetes.io/docs/tasks/access-application-cluster/port-forward-access-application-cluster/
- kubeconform: https://github.com/yannh/kubeconform
- curl image: https://hub.docker.com/r/curlimages/curl
- GitHub Actions workflow syntax: https://docs.github.com/en/actions/writing-workflows/workflow-syntax-for-github-actions
- Security hardening (pin actions to SHAs): https://docs.github.com/en/actions/security-for-github-actions/security-guides/security-hardening-for-github-actions
- Job summaries: https://docs.github.com/en/actions/writing-workflows/choosing-what-your-workflow-does/workflow-commands-for-github-actions#adding-a-job-summary
