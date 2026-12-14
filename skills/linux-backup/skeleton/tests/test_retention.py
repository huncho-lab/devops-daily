"""Tests for scripts/retention.py. Skeleton: TODOs only.

Run from skills/linux-backup/:  python -m pytest -q
"""
# TODO: import plan, parse_name, main from retention (pytest.ini puts scripts/ on the path)

# TODO: a fixture that reads fixtures/backups.txt and fixtures/expected-keep.txt

# TODO (criterion 2 lists what must be covered):
#   - default policy on the fixture: keep == expected-keep.txt exactly (order too), 42 deleted, 7 ignored
#   - --daily 7 only -> 7 kept; --last 1 only -> 1 kept; --monthly 12 only -> 9 kept
#   - invalid names: 20261131, hour 25, wrong case, .sha256 / .partial sidecars, dashes in the date
#   - shuffled input -> same plan; input list not mutated; duplicates and padded lines counted once
#   - every rule 0 -> ValueError; negative -> ValueError
#   - main(): output lines + last line, exit 0; bad flag -> exit 2 (capsys / monkeypatch stdin)
