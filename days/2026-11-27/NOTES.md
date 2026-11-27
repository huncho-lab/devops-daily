# Day log, 2026-11-27 (fill in yourself)

## First push (criterion 0: fill in these 3 lines, commit, push)
<!-- TODO: replace each ______ ; if something failed, paste its exact output under "Errors" -->
- Working from (browser / Codespaces / WSL / laptop) and whether you have kubectl + kind locally: ______
- Time I have today: ______
- What I want from the daily tasks (keep as is / lighter tasks / pause until <date> / weekends only): ______

Errors (if any):

## Checkpoints
- [ ] C1: Kind cluster in Actions, broken/ applied, diagnostics in the log, first symptom in INCIDENT.md
- [ ] C2: manifests/ fixed (4 commits), rollout green, smoke test green, endpoints ready
- [ ] C3: hardened (2 replicas, resources, securityContext, port 8080, probes), validation, ConfigMap drill, docs

## Time log

| Block | Files | Start | End | Pushed? | Notes |
|---|---|---|---|---|---|
| First push | days/2026-11-27/NOTES.md | | | | |
| C1a | .github/workflows/k8s-kind.yml | | | | |
| C1b | INCIDENT.md (Detection) | | | | |
| C2a | manifests/* (4 fix commits) | | | | |
| C2b | scripts/smoke-test.sh, workflow | | | | |
| C3a | manifests/deployment.yaml, configmap.yaml | | | | |
| C3b | workflow (validate, drill, summary) | | | | |
| C3c | INCIDENT.md, README.md | | | | |
