"""Flask test-client tests against InMemoryRepo (criteria 5-7). Move to: skills/gcp-cloudrun/tests/test_app.py.

TODO (8+ tests): healthz, PUT 201 then 200, GET 200/404, GET /flags sorted, POST /evaluate (allowed, rollout, 404, 400),
bad bodies (not JSON, a list, key mismatch, invalid field) -> 400 and nothing stored, report endpoint numbers.
"""
