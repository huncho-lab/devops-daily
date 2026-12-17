"""MOVE TO: skills/k8s-guardrails/tests/test_audit.py   (criterion 2)

TODO: 12+ tests (stdlib unittest, or pytest pinned with ==). All of these groups are required:
  - the full fixture report == the 31 lines + summary in the brief, exactly (compare lists of strings)
  - --format json: totals 9/16/6, namespaces [team-a, team-b, team-c], 31 findings
  - tenant label: "true" counts; "false", "True", missing do not
  - PSA: enforce restricted ok; baseline / missing / only warn=restricted -> psa-not-restricted
  - default deny: podSelector {} and {matchLabels: {}} both count; Ingress-only does not; a policy that
    selects some pods does not; a policy with ingress rules does not; egress rules (DNS) are fine
  - LimitRange: Container type with default + defaultRequest ok; Pod-only or missing defaultRequest -> finding
  - run-as-root: pod true + container false; container runAsUser 0 with runAsNonRoot true; nothing set
  - images: "probe:1.0.0", "a/b@sha256:..", "localhost:5001/x:2" ok; "nginx", "x:latest", "localhost:5001/x" not
  - automount: pod false wins; pod unset + SA false -> ok; pod unset + no SA object -> finding
  - RBAC: Role vs ClusterRole lookup; missing roleRef -> no rule findings; Group-only subjects ignored;
    ClusterRoleBinding with subjects in two tenant namespaces -> findings in both; non-tenant SA ignored
  - load(): bare array, {"items": []}, bad JSON, a number, an item without kind -> ValueError
  - main(): exit codes 2 (fixture), 1 (only warn), 0 (clean team-a only), 3 (bad input / no argument)
  - audit() does not mutate its input (deepcopy before, compare after)
"""
