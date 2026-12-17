# Kubernetes level 3: tenant guardrails (Pod Security, quotas, least-privilege RBAC, default-deny NetworkPolicy, and an audit that proves it)

- **Date:** 2026-12-17 (Thursday)
- **Track:** Skills track, day 25 (topic: **Kubernetes / Kind**, level 3. Day 5 on 27 Nov debugged someone else's broken manifests, day 15 on 7 Dec owned one app's manifests and its rollouts. Today you own the **namespace the apps live in**: what a team is allowed to run, use, call and touch on a shared cluster)
- **Estimated time:** ~5 hours: first push 10 min, setup 20 min, C1 70 min, C2 100 min, C3 100 min
- **Branch:** `task/2026-12-17`
- **Work folder:** `skills/k8s-guardrails/` (plus `.github/workflows/k8s-guardrails.yml` at the repo root)

Same short format as the last days: 10 criteria. **If you only have 2 hours, do the first push and C1** (one Python script and its tests, no cluster at all). That is a complete, reviewable result. No account, card or token: a Codespace is enough, and Kind runs inside GitHub Actions for everything graded.

## Goal

Two teams share one cluster. `team-a` runs `web → api → db`; `team-b` runs `intruder`, a neighbour that must not be able to reach team-a. All four are the same given program (`app/probe.py`), which can also test a TCP connection from inside its own pod, so you can **see** what your NetworkPolicies allow.

You build:

1. `audit.py`: reads `kubectl get … -A -o json` and lists every unsafe thing in each tenant namespace (Pod Security level, missing default-deny, quota, LimitRange, privileged or root containers, untagged images, mounted tokens, risky RBAC bindings). Exact output on a given 59-object fixture.
2. A Kustomize `tenant-base` (quota, LimitRange, ServiceAccounts, a least-privilege `deployer` Role, default-deny NetworkPolicy) + overlays `team-a` and `team-b`, deployed to Kind with Pod Security `restricted` enforced. Proven by an RBAC matrix (`kubectl auth can-i`) and admission drills (privileged pod rejected, quota exceeded, LimitRange defaults).
3. Allow exactly two network paths (web → api, api → db), prove an 8-row connectivity matrix from inside the pods, and run your audit against the **live** cluster: 0 findings, then break two guardrails on purpose and watch the audit catch both.

## Why it matters for DevOps jobs

"How do you stop one team's pod from talking to another team's database?", "what does Pod Security Admission do?", "a developer needs to see logs but not secrets: what RBAC do you give them?", "why is my pod stuck: `exceeded quota`?" are standard Kubernetes interview and on-call questions, and multi-tenant namespaces are how most companies (AGCO included) run shared clusters. Writing the audit yourself is the same idea as kube-bench, Polaris or a Kyverno policy report: guardrails you can't check automatically drift.

## What you are given (don't edit; `SHA256SUMS` checks them)

```
skills/k8s-guardrails/
  app/probe.py              the service: read the docstring (serve / check modes, /probe, result words)
  app/test_probe.py         its 7 tests: python3 -m unittest discover -s app -v   (from skills/k8s-guardrails)
  app/Dockerfile            non-root image; build: docker build -f app/Dockerfile -t probe:1.0.0 .
  fixtures/cluster.json     kubectl get … -A -o json of a messy shared cluster (see fixtures/README.md)
  drills/privileged-pod.yaml      must be rejected by Pod Security "restricted"
  drills/greedy-deployment.yaml   4 x 400m CPU: can't all fit in the tenant quota
  drills/no-resources-pod.yaml    no resources: the LimitRange must fill them in
  SHA256SUMS                run from skills/k8s-guardrails: sha256sum -c SHA256SUMS
  skeleton/                 TODO-only files: scripts/audit.py, tests/test_audit.py, scripts/authz-matrix.sh,
                            scripts/netmatrix.sh, kind-config.yaml, k8s/tenant-base/*, k8s/team-a/*,
                            k8s/team-b/*, k8s-guardrails.yml, gitignore, README.md
```

`SHA256SUMS` itself has sha256 `00877d2b003497f3111be8125f8634c0012940dc063f3ffe427eeaf9bb49f3f6`; `fixtures/cluster.json` has `0e1329764db6ef3dc32eb8923d5e6359f22500ca686620d6111d920e9931fedd`.

## Audit contract (`scripts/audit.py`)

**Input:** a JSON `List` object (`{"kind": "List", "items": [...]}`, what `kubectl get -o json` prints for several kinds) or a bare JSON array. Anything else (bad JSON, a number, an item that is not an object or has no string `kind` or `metadata.name`) → `ValueError`; the CLI prints `audit: error: <why>` on stderr and exits 3 (also for a missing file or no argument).

**Tenants:** Namespace items whose label `guardrails.io/tenant` is exactly `"true"`. Only objects in tenant namespaces are checked (plus ClusterRoleBindings that bind a ServiceAccount of a tenant, below). Everything else is ignored.

**Namespace rules** (object `Namespace/<ns>`):

| id | severity | when |
|---|---|---|
| `psa-not-restricted` | crit | label `pod-security.kubernetes.io/enforce` is not exactly `restricted` (a `warn`/`audit` label alone doesn't count) |
| `no-default-deny` | crit | no NetworkPolicy in the namespace that has an **empty** `podSelector` (missing, `{}`, or with empty/missing `matchLabels` and `matchExpressions`), `policyTypes` containing both `Ingress` and `Egress`, and no `ingress` rules (missing or `[]`). Egress rules (e.g. DNS) are allowed |
| `no-quota` | warn | no ResourceQuota in the namespace |
| `no-limitrange` | warn | no LimitRange in the namespace with a `spec.limits` entry of `type: Container` that has a non-empty `default` **and** a non-empty `defaultRequest` |

**Workload rules** (Deployments, StatefulSets, DaemonSets in tenant namespaces; object `<Kind>/<name>`; pod = `spec.template.spec`; containers = `initContainers` + `containers`; each id at most once per workload):

| id | severity | when |
|---|---|---|
| `privileged` | crit | any container has `securityContext.privileged: true` |
| `host-namespace` | crit | pod `hostNetwork`, `hostPID` or `hostIPC` is true |
| `run-as-root` | warn | for any container, the effective `runAsNonRoot` is not `true`, **or** the effective `runAsUser` is `0`. Effective = the container's `securityContext` value if set (not null), else the pod's `securityContext` value |
| `no-memory-limit` | warn | any container without `resources.limits.memory` |
| `latest-tag` | info | any image without `@` whose last path segment (after the last `/`) has no `:` tag, or whose tag is `latest` (`localhost:5001/x` has **no** tag; `localhost:5001/x:2` has one) |
| `automount-token` | info | effective `automountServiceAccountToken` is true: the pod's value if set; else the value on the ServiceAccount `serviceAccountName` (default `default`) **in the same namespace**, if that object is in the input and sets it; else true |

**RBAC rules.** Bindings checked: every RoleBinding in a tenant namespace that has at least one `ServiceAccount` subject (its findings belong to the binding's namespace), and every ClusterRoleBinding with a `ServiceAccount` subject whose `namespace` is a tenant (its findings belong to **each** such tenant namespace, once each). Object: `RoleBinding/<name>` or `ClusterRoleBinding/<name>`. `roleRef` kind `Role` → the Role with that name in the binding's namespace; kind `ClusterRole` → the ClusterRole with that name. Not found → no rule findings (but `rbac-cluster-binding` still applies).

| id | severity | when |
|---|---|---|
| `rbac-cluster-binding` | crit | it is a ClusterRoleBinding (cluster-wide rights for a tenant's ServiceAccount, whatever the role) |
| `rbac-wildcard` | crit | any rule has `*` in `apiGroups`, `resources` or `verbs` |
| `rbac-secrets` | warn | any rule whose `apiGroups` contains `""` or `*`, `resources` contains `secrets` or `*`, and `verbs` contains any of `get`, `list`, `watch`, `*` |
| `rbac-exec` | warn | any rule whose `apiGroups` contains `""` or `*`, `resources` contains `pods/exec`, `pods/attach` or `*`, and `verbs` contains any of `create`, `get`, `*` |

**Text output:** one line per finding, `<severity> <namespace> <object> <id>`, sorted by namespace, then severity (crit, warn, info), then object, then id; no duplicates. Last line: `audit: <t> tenant namespaces, <c> crit, <w> warn, <i> info`. Exit 2 if any crit, 1 if any warn, else 0.
`--format json`: `{"namespaces": [...sorted tenants], "findings": [{"namespace", "object", "id", "severity"}], "totals": {"crit", "warn", "info"}}` (findings in the same order).

**Expected for `fixtures/cluster.json`** (checked against a private reference implementation; exit code 2; `team-a` is clean on purpose):

```
crit team-b ClusterRoleBinding/ci-cluster-admin rbac-cluster-binding
crit team-b ClusterRoleBinding/ci-cluster-admin rbac-wildcard
crit team-b DaemonSet/metrics-agent host-namespace
crit team-b DaemonSet/metrics-agent privileged
crit team-b Namespace/team-b no-default-deny
crit team-b Namespace/team-b psa-not-restricted
crit team-b RoleBinding/admin-shortcut rbac-wildcard
warn team-b ClusterRoleBinding/ci-cluster-admin rbac-exec
warn team-b ClusterRoleBinding/ci-cluster-admin rbac-secrets
warn team-b DaemonSet/metrics-agent no-memory-limit
warn team-b DaemonSet/metrics-agent run-as-root
warn team-b Deployment/legacy-api no-memory-limit
warn team-b Deployment/legacy-api run-as-root
warn team-b Namespace/team-b no-limitrange
warn team-b RoleBinding/admin-shortcut rbac-exec
warn team-b RoleBinding/admin-shortcut rbac-secrets
warn team-b RoleBinding/builder rbac-exec
warn team-b RoleBinding/builder rbac-secrets
info team-b Deployment/legacy-api automount-token
info team-b Deployment/legacy-api latest-tag
info team-b Deployment/worker automount-token
info team-b Deployment/worker latest-tag
crit team-c ClusterRoleBinding/c-viewer rbac-cluster-binding
crit team-c Namespace/team-c psa-not-restricted
warn team-c Namespace/team-c no-quota
warn team-c RoleBinding/exec-for-debug rbac-exec
warn team-c RoleBinding/exec-for-debug rbac-secrets
warn team-c StatefulSet/cache no-memory-limit
warn team-c StatefulSet/cache run-as-root
info team-c Deployment/frontend latest-tag
info team-c StatefulSet/cache automount-token
audit: 3 tenant namespaces, 9 crit, 16 warn, 6 info
```

Worth noticing before you code: why does `sandbox` (privileged, root, `busybox`) produce nothing? Why is `RoleBinding/humans` silent although its role can read secrets, and `RoleBinding/dangling` silent although it binds a ServiceAccount? Why does `team-c`'s `default-deny` count although its selector is `{matchLabels: {}}`? And `ci-cluster-admin` binds three ServiceAccounts: why do its findings appear only under `team-b`?

## The cluster checks (what CI must assert)

**RBAC matrix** (`authz-matrix.sh team-a deployer`, i.e. `--as=system:serviceaccount:team-a:deployer`):

| # | Check | Expected |
|---|---|---|
| 1 | `create deployments.apps -n team-a` | yes |
| 2 | `patch deployments.apps -n team-a` | yes |
| 3 | `list pods -n team-a` | yes |
| 4 | `get pods --subresource=log -n team-a` | yes |
| 5 | `create pods --subresource=exec -n team-a` | no |
| 6 | `get secrets -n team-a` | no |
| 7 | `list secrets -n team-a` | no |
| 8 | `create rolebindings.rbac.authorization.k8s.io -n team-a` | no |
| 9 | `create deployments.apps -n team-b` | no |
| 10 | `list nodes` (cluster-scoped) | no |

**Network matrix** (`netmatrix.sh --expect`; each row is `kubectl -n <src-ns> exec deploy/<src> -- python3 /app/probe.py check <target> <port> 2`):

| # | From | To | Expected |
|---|---|---|---|
| 1 | team-a/web | `api:8080` | `open` |
| 2 | team-a/api | `db:8080` | `open` |
| 3 | team-a/web | `db:8080` | `blocked` |
| 4 | team-a/db | `api:8080` | `blocked` |
| 5 | team-b/intruder | `api.team-a.svc.cluster.local:8080` | `blocked` |
| 6 | team-a/web | `intruder.team-b.svc.cluster.local:8080` | `blocked` |
| 7 | team-a/api | `1.1.1.1:443` | `blocked` |
| 8 | team-b/intruder | `1.1.1.1:443` | `blocked` |

Rows 1 and 2 also prove DNS works (a name resolved, then connected). `dns-fail` anywhere means your DNS egress rule is wrong.

**Admission + audit drills:**

| Drill | Expected |
|---|---|
| `drills/privileged-pod.yaml`, `--dry-run=server -n team-a` | rejected, message contains `violates PodSecurity "restricted:` |
| same into a fresh namespace `sandbox` with no labels | accepted (dry run) |
| `drills/no-resources-pod.yaml`, `--dry-run=server -n team-a -o json` | requests cpu `50m`, memory `64Mi`; limits cpu `500m`, memory `128Mi` |
| `drills/greedy-deployment.yaml` in team-b, wait 30 s | fewer than 4 ready; ReplicaSet event contains `exceeded quota`; then deleted |
| live `audit.py` (kinds from `fixtures/README.md`, `-A -o json`) | `audit: 2 tenant namespaces, 0 crit, 0 warn, 0 info`, exit 0 |
| relabel team-b `enforce=baseline` | exit 2, the only line is `crit team-b Namespace/team-b psa-not-restricted` |
| (restored) delete team-b's `default-deny` | exit 2, the only line is `crit team-b Namespace/team-b no-default-deny` |
| both restored (`kubectl apply -k k8s/team-b` + relabel) | exit 0 again |

## First push (10 min, no code): criterion 0

On GitHub, switch to `task/2026-12-17`, open `days/2026-12-17/NOTES.md`, click the pencil, fill in the 3 top lines and commit to that branch. If something fails, paste the error in Agent Hub; that counts.

## Setup (20 min)

1. **Codespace (recommended):** repo page → **Code** → **Codespaces** → create on `task/2026-12-17`. Stop it when you're done. (Docker is there; install kind + kubectl only if you want to run the cluster locally: CI does it anyway.)
2. Check the given files: `cd skills/k8s-guardrails && sha256sum -c SHA256SUMS && python3 -m unittest discover -s app -v` (7 OK).
3. Read `fixtures/cluster.json` with `jq` (see `fixtures/README.md`) and fill in the **Predictions** table in NOTES.md before reading any hint.
4. Move the skeleton: `scripts/`, `tests/`, `k8s/`, `kind-config.yaml`, `README.md` → `skills/k8s-guardrails/`; `gitignore` → `skills/k8s-guardrails/.gitignore`; `k8s-guardrails.yml` → `.github/workflows/`. Delete `skeleton/`. `chmod 755 scripts/*.sh scripts/audit.py`.

## Plan

### C1, pass line (70 min): the audit
1. (40 min) `load`, `tenant_namespaces`, the three rule groups, `audit`, `main` following the contract. Do the namespace rules first and compare with the `Namespace/…` lines above, then workloads, then RBAC.
2. (20 min) Tests: the fixture report exactly, then the edge-case groups listed in the skeleton.
3. (10 min) Workflow job `lint`; push; get it green.

### C2 (100 min): the tenant base and RBAC
4. (35 min) `tenant-base` + `team-a`/`team-b` overlays. Render with `kubectl kustomize k8s/team-a` and read the output before applying anything.
5. (25 min) Job `cluster`: pinned kind, build + `kind load`, `apply -k` both, rollout status, live audit → 0 findings.
6. (20 min) `authz-matrix.sh` → 10/10.
7. (20 min) Admission drills (privileged, LimitRange defaults, quota).

### C3 (100 min): the network and the audit as a guardrail
8. (40 min) team-a allow policies; `netmatrix.sh --expect` → 8/8.
9. (25 min) Audit regression drills (PSA label, deleted default-deny, restore).
10. (35 min) `if: always()` diagnostics, step summary, README.

## Acceptance criteria (paths relative to `skills/k8s-guardrails/`; "in CI" = the latest run of `k8s-guardrails.yml` on `task/2026-12-17`)

**First push**
- [ ] 0. `days/2026-12-17/NOTES.md` has the 3 top lines filled in (or an error pasted in Agent Hub), committed by you and pushed.

**C1, pass line**
- [ ] 1. `scripts/audit.py` (stdlib only, 100755) exports `load`, `tenant_namespaces`, `audit`, `main` and follows the audit contract: on `fixtures/cluster.json` it prints exactly the 32 lines above and exits 2; `--format json` gives the same findings with totals 9/16/6 and namespaces `[team-a, team-b, team-c]`; a bare array works; `[]` → `audit: 0 tenant namespaces, 0 crit, 0 warn, 0 info`, exit 0; bad JSON, a number, an item without `kind`, a missing file and no argument → `audit: error: ...` on stderr, exit 3; `audit` never mutates its input.
- [ ] 2. `tests/test_audit.py` has 12+ tests covering every group in the skeleton's list, all green. `.github/workflows/k8s-guardrails.yml`: push to `task/**` with a paths filter + `workflow_dispatch`, `permissions: contents: read`, concurrency per workflow + ref, every job on `ubuntu-24.04` with timeout ≤ 20, every `uses:` pinned to a full SHA with a version comment. Job `lint`: `sha256sum -c SHA256SUMS`, the 7 given tests, your tests, the fixture report printed with its exit code asserted exactly 2, `shellcheck scripts/*.sh` clean, both overlays rendered with `kubectl kustomize` and checked by a pinned `kubeconform -strict -summary` (0 errors).

**C2, tenant base and RBAC**
- [ ] 3. `k8s/tenant-base/` (no namespace in it): ResourceQuota `compute` (requests.cpu 1, requests.memory 1Gi, limits.memory 2Gi, pods 10), LimitRange `defaults` (Container: default 500m/128Mi, defaultRequest 50m/64Mi, max memory 512Mi), ServiceAccounts `default` + `deployer` with `automountServiceAccountToken: false`, Role + RoleBinding `deployer`, NetworkPolicy `default-deny` (Ingress + Egress, DNS-only egress to kube-dns). Overlays `team-a` (web, api, db + Services) and `team-b` (intruder + Service): tenant label, PSA `enforce: restricted` with a pinned `enforce-version`, plus `warn` and `audit`. Every pod: image `probe:1.0.0`, `POD_NAMESPACE` from the downward API, non-root 10001, RuntimeDefault seccomp, no privilege escalation, read-only root fs, drop ALL, probes, requests + memory limit. In CI (job `cluster`, needs `lint`): pinned kind version + node image, image built and `kind load`ed, both overlays applied, all 4 Deployments rolled out, and the live audit prints `audit: 2 tenant namespaces, 0 crit, 0 warn, 0 info` with exit 0 (asserted).
- [ ] 4. `scripts/authz-matrix.sh <namespace> <serviceaccount>` (100755, shellcheck clean): fewer than 2 args → exit 2; the 10 rows of the RBAC table, one `PASS|FAIL … got …, want …` line each; last line `authz: n/10 as expected`, exit 0 only at 10/10. In CI: `authz: 10/10 as expected`.
- [ ] 5. Admission drills in CI, each asserted: the privileged pod is rejected in team-a with `violates PodSecurity "restricted:` and accepted (dry run) in the unlabeled `sandbox` namespace; the no-resources pod gets exactly the 4 LimitRange values; the greedy deployment ends with fewer than 4 ready replicas and an `exceeded quota` event (both printed), and is deleted afterwards.

**C3, network and the audit as a guardrail**
- [ ] 6. `k8s/team-a/networkpolicy.yaml` allows exactly web → api and api → db on TCP 8080, selected by pod labels, with matching egress (client) and ingress (server) rules; no policy uses IPs or pod names. `scripts/netmatrix.sh [--expect]` (100755, shellcheck clean): unknown argument → exit 2; the 8 rows, one line each; with `--expect` last line `netmatrix: n/8 as expected`, exit 0 only at 8/8. In CI: `netmatrix: 8/8 as expected` (asserted).
- [ ] 7. Audit regression drills in CI, each asserted: team-b relabeled `enforce=baseline` → exit 2 with exactly one finding `crit team-b Namespace/team-b psa-not-restricted`; after restoring that, team-b's `default-deny` deleted → exit 2 with exactly `crit team-b Namespace/team-b no-default-deny`; both restored → exit 0 again.
- [ ] 8. Job `cluster` has `if: always()` diagnostics (`kubectl get all,networkpolicy,resourcequota,limitrange -A -o wide`, events sorted by time, `describe` of anything not Ready) and `kind delete cluster`; a step summary table with every check of the cluster section (measured vs expected). Latest run: both jobs green.
- [ ] 9. README has every skeleton section in your own words (badge, Mermaid diagram, layers table with run links, network matrix, RBAC table + why secrets and exec are dangerous, audit with fixture and live numbers + one thing an admission policy could catch that the audit can't, how to run, 3 "what I learned"); `skeleton/` is gone; `sha256sum -c SHA256SUMS` passes; scripts are 100755; no `__pycache__`, `.pytest_cache`, kubeconfig or live JSON dumps committed; 3+ commits of your own.

## Hints and unstick table

| Stuck on | Look at |
|---|---|
| Fixture too big to read | `jq -c '.items[] \| [.kind, .metadata.namespace, .metadata.name]' fixtures/cluster.json`, then `jq '.items[] \| select(.metadata.name=="legacy-api")'` for one object. |
| "Effective" securityContext | Container fields win over pod fields **when they are set**. `runAsNonRoot: false` on the container beats `true` on the pod; an unset container field falls back to the pod. |
| Image tag parsing | Split on the **last** `/` first: the `:` in `localhost:5001/frontend` is a registry port, not a tag. A digest (`@sha256:`) pins the image whatever the tag says. |
| Which namespace does a ClusterRoleBinding finding belong to? | The tenant namespaces of its ServiceAccount subjects. Subjects in `legacy` or `kube-system` don't make it a tenant problem. |
| PSA labels | `pod-security.kubernetes.io/enforce: restricted` + `enforce-version: v1.<your node's minor>`. `warn` shows warnings on `kubectl apply`, `audit` writes audit-log annotations; only `enforce` rejects. |
| Restricted rejects your pod | The error lists every missing field. Usual four: `allowPrivilegeEscalation: false`, `capabilities.drop: [ALL]`, `runAsNonRoot: true`, `seccompProfile.type: RuntimeDefault`. |
| `kubectl apply -k` puts the RoleBinding subject in the wrong namespace | Render with `kubectl kustomize k8s/team-a` and read the subject. Fix it in the overlay (a patch) if the namespace transformer didn't. |
| `exceeded quota` but nothing in `kubectl get pods` | Quota rejects pod **creation**, so there is no pod to describe: look at the ReplicaSet's events (`kubectl -n team-b describe rs -l app=greedy`) or `kubectl get events`. |
| Quota rejects pods with "must specify requests.cpu" | A quota on `requests.cpu` makes requests mandatory. The LimitRange's `defaultRequest` fills them in, which is why both ship in the base. |
| Every matrix row says `dns-fail` | Your default-deny blocks DNS. Egress to UDP **and** TCP 53 on pods `k8s-app=kube-dns` in the namespace labeled `kubernetes.io/metadata.name: kube-system` (a namespaceSelector **and** a podSelector in the **same** `to` item). |
| web → api is `blocked` although you allowed ingress on api | With egress denied too, web also needs an **egress** rule to api pods. Two directions, two rules. |
| Everything is `open`, policies seem ignored | kindnet enforces NetworkPolicy only in recent kind releases (check the kind release notes and the kindnet network-policy page below). Pin a kind version whose notes say so. If you can't get it working, install Calico in CI and say so in the README; that counts. |
| `kubectl exec` says "container not found" / probe not found | The command is `python3 /app/probe.py check <host> <port> 2` (the image's ENTRYPOINT is not used by exec). |
| `kubectl auth can-i` exits 1 under `set -e` | `can-i` exits non-zero for "no". Capture the answer: `ans=$(kubectl auth can-i … 2>/dev/null) \|\| true`. |
| `--subresource` | `kubectl auth can-i get pods --subresource=log -n team-a --as=…`. Exec is `create pods --subresource=exec`. |
| Live audit shows `automount-token` | The pod didn't say `false` and its ServiceAccount (often `default`) didn't either. Declaring `default` in the base with `automountServiceAccountToken: false` fixes every pod at once. |
| Live audit shows `latest-tag` | `probe:1.0.0` is fine; `probe` alone is not. Also `imagePullPolicy: IfNotPresent` so Kind uses the loaded image. |
| `kind load` image not found by pods | Same name and tag on both sides (`probe:1.0.0`), and the pod's `imagePullPolicy` must not be `Always`. |
| Finding a SHA for an action | The action's Releases page → tag → full commit SHA; write `# vX.Y.Z` after it. |

The given app and its tests were run locally (Python 3.13), and the audit numbers above were checked against a private reference implementation. The cluster drills (kindnet NetworkPolicy enforcement, PSA messages, quota events) have **no reference run on a GitHub runner yet**; if a given expectation differs there, paste the step log in Agent Hub, which counts.

## Stretch goals (not graded)

- A "before" matrix: run `netmatrix.sh` (without `--expect`) once before any NetworkPolicy exists (e.g. apply the namespaces and apps first, the policies second) and put both matrices side by side in the README.
- Replace one audit rule with a real admission check: a `ValidatingAdmissionPolicy` (CEL, built into Kubernetes) that rejects `:latest` images in tenant namespaces, plus a drill that proves it.
- `audit.py --live`: call the API server yourself with `urllib` and the ServiceAccount token (read-only ClusterRole for the auditor), no `kubectl`.
- Add a third tenant from the same base in one command and time how long the whole tenant takes to come up.

## Resources (official docs)

- Pod Security Admission + standards: https://kubernetes.io/docs/concepts/security/pod-security-admission/, https://kubernetes.io/docs/concepts/security/pod-security-standards/
- Enforce with namespace labels: https://kubernetes.io/docs/tasks/configure-pod-container/enforce-standards-namespace-labels/
- Resource quotas: https://kubernetes.io/docs/concepts/policy/resource-quotas/; LimitRange: https://kubernetes.io/docs/concepts/policy/limit-range/
- RBAC: https://kubernetes.io/docs/reference/access-authn-authz/rbac/; good practices: https://kubernetes.io/docs/concepts/security/rbac-good-practices/
- `kubectl auth can-i`: https://kubernetes.io/docs/reference/kubectl/generated/kubectl_auth/kubectl_auth_can-i/
- Network policies: https://kubernetes.io/docs/concepts/services-networking/network-policies/; declare policies (task): https://kubernetes.io/docs/tasks/administer-cluster/declare-network-policy/
- ServiceAccount token automount: https://kubernetes.io/docs/tasks/configure-pod-container/configure-service-account/
- Downward API: https://kubernetes.io/docs/concepts/workloads/pods/downward-api/
- Multi-tenancy overview: https://kubernetes.io/docs/concepts/security/multi-tenancy/
- Kustomize (`kubectl kustomize`, overlays, namespace transformer): https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/
- Kind: quick start, loading images, releases: https://kind.sigs.k8s.io/docs/user/quick-start/, https://github.com/kubernetes-sigs/kind/releases; kindnet network policies: https://kindnet.sigs.k8s.io/docs/user/network-policies/
- kubeconform: https://github.com/yannh/kubeconform; ShellCheck: https://www.shellcheck.net/wiki/
- Python `json`, `argparse`, `unittest`, `copy`: https://docs.python.org/3/library/json.html, https://docs.python.org/3/library/argparse.html, https://docs.python.org/3/library/unittest.html, https://docs.python.org/3/library/copy.html
- Workflow syntax, pinning actions, step summary: https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-syntax, https://docs.github.com/en/actions/reference/security/secure-use, https://docs.github.com/en/actions/reference/workflows-and-actions/workflow-commands
