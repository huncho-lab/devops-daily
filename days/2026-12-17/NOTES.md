# Day log, 2026-12-17 (fill in yourself)

## First push (criterion 0: fill in these 3 lines, commit, push)
- Working from (browser / Codespaces / WSL / laptop): ______
- Time I have today: ______
- What I want from the daily tasks (keep as is / lighter tasks / pause until <date> / weekends only): ______

Errors (if any):

## Predictions (5 min, before you try anything)

| Question | My guess |
|---|---|
| With no NetworkPolicy at all, can team-b's pod reach team-a's api? | |
| You add a default-deny for Ingress + Egress and nothing else. What does `probe.py check api 8080` print from web: `blocked` or `dns-fail`? | |
| You allow ingress web → api on api only. Does web reach api now? | |
| A namespace has `pod-security.kubernetes.io/warn: restricted` but no `enforce` label. Is a privileged pod rejected? | |
| A quota of `requests.cpu: 1` and 4 pods asking for 400m each: how many run, and where do you see why? | |
| `kubectl auth can-i create pods --subresource=exec`: why is exec more dangerous than `get pods`? | |

## Measured (CI)

| Check | Result |
|---|---|
| fixture audit (lines, exit) | |
| live audit (totals, exit) | |
| authz matrix | /10 |
| network matrix | /8 |
| greedy: ready replicas | |

## Checkpoints
- [ ] C1: audit.py exact on the fixture, 12+ tests, lint job green
- [ ] C2: tenant base + overlays on Kind, live audit 0/0/0, authz 10/10, admission drills asserted
- [ ] C3: allow policies, netmatrix 8/8, audit regression drills, summary + README

## Time log
| Block | Start | End | Notes |
|---|---|---|---|
| C1 | | | |
| C2 | | | |
| C3 | | | |
