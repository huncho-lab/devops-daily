#!/usr/bin/env bash
# GIVEN, don't edit. Builds a healthy "inv-1" server on this machine (an ubuntu-24.04 GitHub runner).
#   sudo skills/linux-backup/server/provision.sh
#
# Layout it creates (the "what good looks like" picture, also in TASK.md):
#   user/group inventory                          system user, no login shell
#   /opt/inventory/writer.py                      root:root 0644
#   /etc/inventory/inventory.conf                 root:inventory 0640   (config + a pretend secret)
#   /var/lib/inventory/inventory.db (+ -wal -shm) inventory:inventory, dir 0750
#   /var/log/inventory/writer.log                 inventory:inventory, dir 0750
#   /etc/systemd/system/inventory-writer.service  enabled + started
# Installs sqlite3 and zstd if missing. Idempotent: running it twice is fine.
# Ends with "provision: ok rows=<n>" once the writer has written at least 20 rows.
set -euo pipefail

[[ $EUID -eq 0 ]] || { echo "provision: run as root (sudo)" >&2; exit 2; }
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP="$HERE/../app"

# 1. packages
missing=()
command -v sqlite3 >/dev/null || missing+=(sqlite3)
command -v zstd >/dev/null || missing+=(zstd)
if ((${#missing[@]})); then
  apt-get update -qq
  DEBIAN_FRONTEND=noninteractive apt-get install -y -qq "${missing[@]}" >/dev/null
fi

# 2. user, code, config
id inventory >/dev/null 2>&1 || useradd --system --no-create-home --shell /usr/sbin/nologin inventory
install -d -o root -g root -m 0755 /opt/inventory
install -o root -g root -m 0644 "$APP/writer.py" /opt/inventory/writer.py
install -d -o root -g root -m 0755 /etc/inventory
install -o root -g inventory -m 0640 "$HERE/inventory.conf" /etc/inventory/inventory.conf

# 3. data + log directories
install -d -o inventory -g inventory -m 0750 /var/lib/inventory /var/log/inventory

# 4. service
install -o root -g root -m 0644 "$HERE/inventory-writer.service" /etc/systemd/system/inventory-writer.service
systemctl daemon-reload
systemctl enable inventory-writer.service >/dev/null 2>&1
systemctl restart inventory-writer.service

# 5. wait until it is really writing
rows=0
for _ in $(seq 1 40); do
  rows="$(sqlite3 /var/lib/inventory/inventory.db 'SELECT COUNT(*) FROM events;' 2>/dev/null || echo 0)"
  if [[ "$rows" =~ ^[0-9]+$ ]] && ((rows >= 20)); then
    echo "provision: ok rows=$rows"
    exit 0
  fi
  sleep 0.5
done
echo "provision: FAILED, writer not writing (rows=$rows)" >&2
systemctl status inventory-writer.service --no-pager >&2 || true
journalctl -u inventory-writer.service -n 30 --no-pager >&2 || true
exit 1
