<!-- SKELETON: move to skills/incident-compose/INCIDENT.md and replace every TODO with your own words. -->
# Postmortem: INC-2026-1202, checkout visit counter down after a Compose "cleanup"

**Status:** TODO draft / final · **Author:** TODO · **Date:** 2026-12-02
**Blameless:** describe what the system and process allowed, never who to blame.

## Summary
TODO 3-4 sentences: what broke, for how long (scenario: Monday ~23:00 to when your fixed run went green), what fixed it.

## Impact
TODO who/what was affected (dashboard data, lost visit counts?), and what was NOT affected.

## Detection
TODO quote the FIRST symptom exactly as Docker printed it (the `up --wait` error line, and the last
health-check output from your evidence-broken/health.txt), plus the link to that CI run.

## Timeline (UTC)
| Time | Event |
|---|---|
| TODO | Deploy of the "cleanup" (scenario: Monday 23:00) |
| TODO | Each of your CI runs that revealed or fixed a symptom (link the runs) |

## Faults found
| # | Symptom (as observed) | Evidence (command or evidence file) | Root cause | Fix commit SHA |
|---|---|---|---|---|
| 1 | TODO | TODO | TODO | TODO |
| 2 | TODO | TODO | TODO | TODO |
| 3 | TODO | TODO | TODO | TODO |
| 4 | TODO | TODO | TODO | TODO |
| 5 | TODO | TODO | TODO | TODO |

## Why it got through (contributing factors)
TODO at least 3, e.g. what no tool checked before the deploy.

## Five whys (pick ONE fault)
TODO 5 numbered "why?" steps ending at a process cause, not a person.

## What went well / what went badly
TODO 2+ bullets each.

## Action items
| Action | Type (prevent / detect / mitigate) | Owner | Done in this branch? |
|---|---|---|---|
| TODO | TODO | TODO | TODO |
