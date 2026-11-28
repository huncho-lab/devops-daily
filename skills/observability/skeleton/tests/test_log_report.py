# SKELETON: move to skills/observability/tests/test_log_report.py and replace every TODO with your own tests.
# Run from skills/observability/:   python3 -m unittest discover -s tests -v
# Criterion 10 needs 10+ passing tests. Stdlib only.
#
# TODO make scripts/ importable (e.g. add its path to sys.path) OR test the CLI with subprocess.run
#
# TODO class ParseLineTests(unittest.TestCase):
#   - a valid line -> dict with the right status, path, minute and ms
#   - a line ending in "-" instead of a request_time -> None
#   - a random string -> None
#
# TODO class PercentileTests:
#   - nearest-rank on [1, 2, 5, 10, 20, 40, 60, 80, 300, 1250]: p50 == 20, p90 == 300, p95 == 1250
#
# TODO class ReportTests (fixtures/access-small.log and fixtures/access.log):
#   - criterion 2 numbers (small file)
#   - criterion 5 latency (small file)
#   - criterion 6 top lists, incl. the tie in the small file
#   - criterion 7 incident window (big file) and "none" (small file)
#   - criterion 8 SLO: 99.5 -> BREACHED / exit 1, 98 -> OK / exit 0
#   - empty input -> parsed 0, error_rate 0.00, no exception
#
# TODO class CliTests:
#   - missing file -> exit 2, stderr not empty, stdout empty
#   - --json output parses with json.loads and .slo is None without --slo
