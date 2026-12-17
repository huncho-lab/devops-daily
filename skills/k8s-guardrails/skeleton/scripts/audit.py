#!/usr/bin/env python3
"""MOVE TO: skills/k8s-guardrails/scripts/audit.py   (criteria 1, 2, 3, 7)

Tenant guardrails audit: reads `kubectl get ... -A -o json` output and reports what is unsafe in every
tenant namespace (label guardrails.io/tenant: "true"). Python 3.12 stdlib only. The 14 rules, their
severities, how RBAC bindings are resolved and the exact output are in days/2026-12-17/TASK.md
("Audit contract"). You write all of it; nothing here is a solution.

Usage:
  audit.py <file|->                 text report (stdin with -)
  audit.py --format json <file|->   the same as JSON
Exit: 2 if any crit, 1 if any warn (no crit), 0 otherwise; 3 + 'audit: error: <why>' on stderr for
unreadable input (bad JSON, not a List/array, an item without kind or metadata.name, missing file, no argument).
"""

SEVERITY = {
    # TODO: the 14 finding ids -> "crit" | "warn" | "info" (table in the brief)
}


def load(text):
    """TODO: parse the JSON: a List object ({"kind": "List", "items": [...]}) or a bare array.
    Return the list of items. Raise ValueError('<why>') for anything else (see the contract)."""
    raise NotImplementedError


def tenant_namespaces(items):
    """TODO: sorted names of Namespace items whose label guardrails.io/tenant is exactly "true"."""
    raise NotImplementedError


def namespace_findings(items, namespace):
    """TODO: psa-not-restricted, no-default-deny, no-quota, no-limitrange for one tenant namespace."""
    raise NotImplementedError


def workload_findings(items, workload):
    """TODO: privileged, host-namespace, run-as-root, no-memory-limit, latest-tag, automount-token for one
    Deployment / StatefulSet / DaemonSet. Hints: initContainers count; container securityContext overrides
    the pod's; the ServiceAccount decides automount when the pod doesn't say."""
    raise NotImplementedError


def rbac_findings(items, binding, tenants):
    """TODO: resolve roleRef (Role in the binding's namespace, or ClusterRole), then rbac-cluster-binding,
    rbac-wildcard, rbac-secrets, rbac-exec. Return (namespace, object, id) tuples: which namespace a
    ClusterRoleBinding finding belongs to is in the contract."""
    raise NotImplementedError


def audit(items):
    """TODO: return (tenants, findings) with findings sorted by namespace, severity (crit, warn, info),
    object, id and no duplicates. Must not modify `items`."""
    raise NotImplementedError


def main(argv=None):
    """TODO: argument handling, --format json, exit codes 0/1/2/3."""
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit(main())
