"""Tests for tools/check_pipeline.py.

Move to: skills/azure-devops/tests/test_check_pipeline.py. Use unittest (stdlib) or pytest.
Run from skills/azure-devops/:  python3 -m unittest discover -s tests -v   (or python3 -m pytest tests -v)
"""

# TODO: import check_document / main from tools/check_pipeline.py
#       (hint: sys.path.insert(0, <path to tools>) or run with PYTHONPATH=tools)

# TODO (criterion 6, 12+ tests in total):
#   - one positive AND one negative case per rule AZ001..AZ006
#     (e.g. "ubuntu-24.04" not flagged, "Cache@2" accepted, dependsOn as a plain string,
#      a "$(...)" value not flagged, a list-form variable flagged, "- group:" entries ignored)
#   - the exact text output for clean.yml and messy.yml (criteria 2 and 3)
#   - exit codes 0 / 1 / 2 (broken.yml, a missing file, no arguments)
#   - --json shape (criterion 5)
#   Build small YAML snippets inline with yaml.safe_load(textwrap.dedent("""...""")).
