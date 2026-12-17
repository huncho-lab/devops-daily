# fixtures/cluster.json (given, don't edit)

What `kubectl get namespaces,serviceaccounts,deployments,statefulsets,daemonsets,roles,rolebindings,clusterroles,clusterrolebindings,networkpolicies,resourcequotas,limitranges -A -o json` might print for a small shared cluster (59 objects, trimmed to the fields the audit reads, plus a Service and a ConfigMap the audit must ignore).

- `team-a`, `team-b`, `team-c` carry the label `guardrails.io/tenant: "true"`: these are the tenants.
- `legacy` (`"false"`) and `sandbox` (`"True"`, capital T) are **not** tenants: everything bad in them must be ignored.
- `default` and `kube-system` have no tenant label.
- Cluster-scoped objects (ClusterRoles, ClusterRoleBindings) have no `metadata.namespace`.

Read it with `python3 -m json.tool fixtures/cluster.json | less` or `jq '.items[] | [.kind, .metadata.namespace, .metadata.name]' -c fixtures/cluster.json`.
