# INC-2026-1127: internal status page down after Friday deploy

**Severity:** SEV-3 (internal tool, no customer impact)
**Reported by:** on-call, Saturday 08:02
**Assigned to:** you

## What users see
`curl http://whoami.statuspage.svc.cluster.local/` (and a port-forward to the Service) returns nothing / connection refused.
It worked before Friday's deploy. Someone "tidied up" the manifests in `skills/k8s-kind/broken/` and applied them.

## What the runbook says the service must look like
- Image: **`traefik/whoami:v1.10.1`** (Docker Hub, public). Docs: https://github.com/traefik/whoami
- The display name comes from the ConfigMap `whoami-config` and is passed to the container as the env var **`WHOAMI_NAME`**.
- `GET /` on the **Service, port 80** returns HTTP 200 and a body containing the line **`Name: devops-daily-status`**.
- `GET /health` returns 200 (whoami's built-in health endpoint) and is used for probes.
- Namespace: `statuspage`. Deployment and Service are both called `whoami`.

## What the reviewer knows
There are **exactly 4 independent faults** in `broken/`. Each one produces a *different* symptom, and they surface one after another: you will only see the second once the first is fixed. Find each with `kubectl` (get / describe / events / logs / endpoints), not by guessing.

## Rules
- Leave `broken/` byte-for-byte unchanged. Copy it to `manifests/` and fix there.
- One commit per fault, commit message names the symptom (e.g. `fix: <STATUS> caused by ...`).
- Write it up in `INCIDENT.md` as a blameless postmortem.
