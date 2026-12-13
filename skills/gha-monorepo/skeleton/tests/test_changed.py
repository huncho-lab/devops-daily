# Move to tests/test_changed.py. Criterion 2: 10+ tests.
# TODO: one test per case in fixtures/changes.json against the expected lists in the brief
#       (pytest.mark.parametrize keeps that short).
# TODO: bad-cycle.json and bad-unknown.json -> ValueError with the right message prefix.
# TODO: inputs not mutated; to_matrix slug + path; main(): exit 2 without args,
#       one-line JSON on stdout (capsys + monkeypatch for stdin).
