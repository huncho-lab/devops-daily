#!/usr/bin/env bash
# restore.sh: verify, then restore one archive into an empty directory.
# Skeleton: TODOs only. Contract: TASK.md "restore.sh contract" and criterion 4.
#
#   sudo scripts/restore.sh <archive.tar.zst> <target-dir>

# TODO: strict mode, root check, exactly 2 args -> else exit 2
# TODO: target must not exist or be empty; never the live /var/lib/inventory -> exit 2
# TODO: sidecar missing or checksum mismatch -> 'restore: checksum mismatch', exit 1, target untouched
# TODO: extract, then check: integrity_check ok, rows == MANIFEST rows, sha256(inventory.db) == MANIFEST db_sha256
# TODO: 'restore: <name> ok, <rows> rows in <s>s', exit 0; any check failing -> 'restore: FAILED: <why>', exit 1
