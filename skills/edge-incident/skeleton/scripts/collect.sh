#!/usr/bin/env bash
# collect.sh <out-dir>                 e.g. sudo scripts/collect.sh evidence-dns
# Criterion 3. The first two minutes of every page, automated. Read-only: it must not change anything.
#
# TODO: not root -> exit 2; missing argument -> usage, exit 2.
# TODO: write one file per question into <out-dir> (8+ files). Suggested set:
#   services.txt  state of pricing, inventory, nginx (+ any failed units on the box)
#   journal.txt   recent journal lines of those units
#   listen.txt    who listens on which TCP port, with process names
#   disk.txt      space AND inodes of the filesystems that matter, biggest things on the data volume
#   tls.txt       the certificate nginx actually SERVES (subject, SAN, dates) + the one on disk
#   names.txt     how edge.local and pricing.internal resolve on this box
#   perms.txt     owner/mode of every directory on the path to the database, and who the service runs as
#   nginx.txt     tail of the edge error log and access log
#   frontdoor.txt a verbose request to /healthz through nginx
# TODO: a failing command must not stop collection (record its error instead).
# TODO: the whole script finishes in under 60 s.
# TODO: last line exactly "collect: <n> files in <out-dir>", exit 0.
