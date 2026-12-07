# Day log, 2026-12-07 (fill in yourself)

## First push (criterion 0: fill in these 3 lines, commit, push)
<!-- TODO: replace each ______ ; if something failed, paste its exact output under "Errors" -->
- Working from (browser / Codespaces / WSL / laptop): ______
- Time I have today: ______
- What I want from the daily tasks (keep as is / lighter tasks / pause until <date> / weekends only): ______

Errors (if any):

## Before you build: predictions
- During a naive rolling update (no readiness gate, no preStop), how many of ~600 probe requests will fail? ______
- What does `kubectl rollout status` do when the new pods never become Ready? ______
- If you change only a ConfigMap value, do the pods restart? With kustomize's hash suffix? Without it? ______

## Afterwards: how close were you?
- Naive rollout: ______ / ______ non-200. Hardened: ______ / ______. Bad release rolled back in ______ s.

## Checkpoints
- [ ] C1: static job green, Kind cluster up, dev overlay deployed, smoke 6/6
- [ ] C2: prod overlay (3 replicas, PDB, HPA, spread), deploy.sh with automatic undo, bad release drill
- [ ] C3: probe 0 non-200 during 1.0.0 -> 1.1.0, ConfigMap hash drill, summary table, README

## Time log

| Block | Files | Start | End | Pushed? | Notes |
|---|---|---|---|---|---|
| First push | days/2026-12-07/NOTES.md | | | | |
| Setup | skeleton moved | | | | |
| C1 | k8s/base, overlays/dev, kind-config.yaml, k8s-rollout.yml, smoke.sh | | | | |
| C2 | overlays/prod (+ pdb, hpa, patch), deploy.sh, drill steps | | | | |
| C3 | probe.sh, deployment hardening, config drill, summary, README.md | | | | |
