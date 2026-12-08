# MOVE TO: skills/obs-stack/tests/test_instrumentation.py  (criterion 2)
# Run from skills/obs-stack:  python3 -m unittest discover -s tests -v   (add app/ to sys.path yourself)
# TODO: 8+ tests, stdlib unittest only:
#   - the worked example from the brief renders EXACTLY fixtures/expected-metrics.txt (read the file, compare strings)
#   - a fresh Registry: no app_info line, chaos gauges 0.0, orders_created_total 0, HELP/TYPE lines still present
#   - bucket edges: 0.05 lands in le="0.05"; 0.0500001 does not; 99 only in le="+Inf"; buckets never decrease
#   - _count == the +Inf bucket; _sum adds up (round to 6 decimals)
#   - label values with " and \ and a newline are escaped (\" \\ \n)
#   - status given as int 200 and str "200" end up in the same series
#   - output ends with exactly one "\n"; families sorted by name; series sorted by labels
#   - thread safety: 8 threads x 1000 observe_request calls -> count exactly 8000
