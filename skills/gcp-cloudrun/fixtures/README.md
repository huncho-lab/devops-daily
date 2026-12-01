# Fixtures (given, don't edit)

Criterion 14 checks these are byte-for-byte unchanged (sha256 values are in `days/2026-12-01/TASK.md`).

- `flags.json`: 5 valid feature flags (`new-checkout`, `dark-mode`, `beta-search`, `payments-v2`, `canary-api`). Optional fields that are missing take their defaults (`allow`, `deny`, `countries` → `[]`, `description` → `""`).
- `users.json`: 200 user contexts `u-001` … `u-200`. `u-001` … `u-195` have a `country` (cycling `HU`, `KE`, `DE`, `US`, `GB`); `u-196` … `u-200` have **no** `country` key on purpose.
