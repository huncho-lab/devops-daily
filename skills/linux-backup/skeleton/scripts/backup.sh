#!/usr/bin/env bash
# backup.sh: consistent, verified, pruned backup of the inventory server.
# Skeleton: TODOs only. Contract: TASK.md "backup.sh contract" and criterion 3.
#
#   sudo scripts/backup.sh
#
# Settings from the environment (defaults in brackets):
#   BACKUP_DIR [/var/backups/inventory]  DB [/var/lib/inventory/inventory.db]  CONF_DIR [/etc/inventory]
#   KEEP_LAST [3]  KEEP_DAILY [7]  KEEP_WEEKLY [4]  KEEP_MONTHLY [6]
#   RETENTION [path to retention.py: next to this script, or /usr/local/lib/inventory-backup/retention.py]

# TODO: strict mode
# TODO: root check -> exit 2
# TODO: umask 077, BACKUP_DIR 0700 root:root
# TODO: flock (non-blocking) -> 'backup: another backup is running', exit 3
# TODO: staging dir (mktemp -d) + trap that removes it and any .partial on exit
# TODO: snapshot the live DB with SQLite's online backup (NOT cp) -> integrity_check must be 'ok'
# TODO: rows, max_id, last_ts, db_sha256 from the snapshot -> MANIFEST.json
# TODO: tar the snapshot + CONF_DIR + MANIFEST.json, compress with zstd, write <name>.partial, then mv
# TODO: <name>.sha256 sidecar (sha256sum format), both files 0600
# TODO: prune with retention.py (archive + sidecar), never touch files that don't match the pattern
# TODO: 'backup: <name> <bytes> bytes, <rows> rows in <s>s', exit 0
# TODO: any failure -> 'backup: FAILED: <reason>' on stderr, exit 1
