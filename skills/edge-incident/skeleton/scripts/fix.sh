#!/usr/bin/env bash
# fix.sh <id>                          sudo scripts/fix.sh disk_full
# Criterion 7. Restores service for ONE known fault, without data loss.
#
# TODO: not root or unknown id -> exit 2 (ids: none cert_expired port_conflict dns disk_full permissions).
# TODO: one function per id. Generic, like diagnose.sh: find the offending process / file / owner from
#       the system, don't hard-code what break.sh did.
# TODO: forbidden: provision.sh, break.sh, mkfs, deleting anything in /var/lib/inventory/db, reboot, chmod 777.
# TODO: cert_expired: a new cert from the drill CA, same SANs, valid >= 30 days; reload nginx (not restart).
# TODO: permissions: put back the ownership/modes provision.sh uses (read it), nothing world-writable.
# TODO: idempotent: running it a second time exits 0 and changes nothing.
# TODO: last line exactly "fix: <id> done in <s>s" (for none: "fix: none nothing to do"), exit 0.
