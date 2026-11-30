#!/usr/bin/env python3
"""check_pipeline.py: a tiny policy linter for Azure Pipelines YAML.

Move to: skills/azure-devops/tools/check_pipeline.py (then delete this skeleton).
You write every line. Only the standard library + PyYAML (yaml.safe_load).

Usage (the exact contract is in days/2026-11-30/TASK.md, "The checker contract"):
    python3 tools/check_pipeline.py [--json] FILE [FILE ...]
"""

# TODO: imports (argparse, json, re, sys, yaml)

# TODO: the 6 rules, one small function each, each returning a list of (rule, message):
#   AZ001  vmImage ending in "-latest"                 -> "vmImage '<v>' is not pinned"
#   AZ002  task without "@<major>"                     -> "task '<v>' has no major version"
#   AZ003  top-level parameter without "type"          -> "parameter '<name>' has no type"
#   AZ004  stage dependsOn an undefined stage          -> "stage '<s>' depends on unknown stage '<d>'"
#   AZ005  deployment job without environment          -> "deployment '<name>' has no environment"
#   AZ006  secret-looking variable with a literal value -> "variable '<name>' looks like a secret"


def walk(node):
    """TODO: yield every dict nested anywhere inside node (dicts and lists)."""
    raise NotImplementedError


def check_document(doc):
    """TODO: run all rules on one parsed YAML document; return sorted (rule, message) tuples."""
    raise NotImplementedError


def main(argv=None):
    """TODO: parse args, load ALL files first (exit 2 on any error, nothing on stdout),
    then print text or JSON and return 0 (no violations) or 1 (violations)."""
    raise NotImplementedError


if __name__ == "__main__":
    raise SystemExit(main())
