#!/usr/bin/env bash
# SKELETON: move to skills/linux-deploy/scripts/rollback.sh (mode 100755) and write it yourself.
# Must be shellcheck clean.
#
# Usage: sudo scripts/rollback.sh
#   Manual "undo the last good deploy": switch current to the release that was live
#   before it (find it from deploy.log or from the release dirs; explain your choice in RUNBOOK.md).
#
# TODO set -euo pipefail; root only (else exit 2)
# TODO find FROM (current) and TO (the previous good release); none → message on stderr, exit 1
# TODO atomic switch (same technique as deploy.sh: consider a shared function file you `source`)
# TODO restart + the same health gate as deploy.sh, expecting TO's version
# TODO print "rollback: <from version> -> <to version>" and append a ROLLBACK line to deploy.log
# TODO exit 0 on success, 1 if TO is not healthy either (say so loudly: that is a page-someone moment)
