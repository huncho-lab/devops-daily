#!/usr/bin/env bash
# SKELETON: move to skills/linux-deploy/scripts/install.sh (mode 100755) and write it yourself.
# Must be shellcheck clean. It turns a fresh Ubuntu box (in CI: the GitHub runner) into a
# server ready for deploys. It does NOT deploy the app: deploy.sh does that.
# Docs: https://manpages.ubuntu.com/manpages/noble/man8/useradd.8.html
#       https://manpages.ubuntu.com/manpages/noble/man1/install.1.html
#       https://www.freedesktop.org/software/systemd/man/latest/systemctl.html
#       https://nginx.org/en/docs/beginners_guide.html
#
# Usage: sudo scripts/install.sh            (run from skills/linux-deploy/)
#
# TODO set -euo pipefail
# TODO not root (id -u != 0) → message on stderr, exit 2
# TODO keep a counter CHANGES=0 and add 1 every time you actually change something;
#      every step below must CHECK first and only act when needed (that is what "idempotent" means)
# TODO system user + group "statusd": a system account, shell /usr/sbin/nologin, no login home
#      (check with: getent passwd statusd)
# TODO directories (exact owners and modes, see the brief's layout tree):
#        /opt/statusd               root:root     0755
#        /opt/statusd/releases      root:root     0755   (code is owned by root, the service can't modify it)
#        /opt/statusd/shared        statusd:statusd 0750 (the only place the service may write)
#        /etc/statusd               root:root     0755
# TODO /etc/statusd/statusd.env from config/statusd.env.example, mode 0640 root:statusd,
#      ONLY if it does not exist yet (never overwrite an admin's edits)
# TODO install systemd/statusd.service to /etc/systemd/system/ (0644) only when the content differs
#      (cmp -s is your friend); if it changed: systemctl daemon-reload
# TODO nginx: install it if missing (apt-get), install nginx/statusd.conf to /etc/nginx/sites-available/,
#      symlink it into sites-enabled/, remove the default site's symlink, run `nginx -t`,
#      then enable + start (or reload) nginx
# TODO systemctl enable statusd (do NOT start it here: there is no release yet)
# TODO last line exactly: "install: <CHANGES> changes"   (second run in a row must print "install: 0 changes")
