<!-- MOVE TO: skills/k8s-guardrails/README.md   (criterion 9). Replace every TODO with your own words and numbers. -->
# Tenant guardrails on Kind

TODO: workflow status badge for k8s-guardrails.yml (branch task/2026-12-17)

## The picture
TODO: Mermaid diagram: team-a (web -> api -> db) and team-b (intruder) in one cluster; arrows for the allowed
paths, crossed-out ones for blocked paths; DNS to kube-system

## Layers of guardrails
TODO: table: layer (Pod Security Admission, ResourceQuota, LimitRange, RBAC, NetworkPolicy, audit.py) ->
what it stops -> the drill that proves it -> result from your CI run (link)

## Network matrix
TODO: the 8 rows with your CI output (and the 'before' run if you did the stretch goal); why a NetworkPolicy needs both an
egress rule on the client and an ingress rule on the server once both directions are denied

## RBAC: what deployer can and cannot do
TODO: the 10-row authz table with your CI output; why pods/exec and secrets are the two dangerous ones;
why the running app does not use the deployer ServiceAccount

## Audit
TODO: what audit.py checks, the fixture totals (9/16/6), the live result (0/0/0), and the two regression
drills. One thing the audit cannot see that a real admission policy (Kyverno / ValidatingAdmissionPolicy) could.

## How to run
TODO: local commands (tests, audit on the fixture, kind create cluster, build + load, apply -k, matrices,
kind delete cluster)

## What I learned
TODO: 3 bullets
