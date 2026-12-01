"""Integration tests for FirestoreRepo against the Firestore emulator (criterion 9).
Move to: skills/gcp-cloudrun/tests/test_firestore_emulator.py.

TODO:
- mark every test in this module with @pytest.mark.emulator
- skip the module unless FIRESTORE_EMULATOR_HOST is set (so `pytest -m "not emulator"` and plain local runs pass)
- use a unique collection name per test run (e.g. "flags-test-<uuid>") so reruns don't see old data
- 3+ tests: put -> True then False, get round-trip equals the validated flag, get unknown -> None,
  list sorted by key; then the same PUT/GET/evaluate flow through create_app(FirestoreRepo(...))
"""
