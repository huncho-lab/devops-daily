#!/usr/bin/env bash
# GIVEN, don't edit. Builds a HEALTHY edge-1 on this machine (an ubuntu-24.04 GitHub runner).
#   sudo skills/edge-incident/server/provision.sh
#
# Layout it creates (the "what good looks like" picture, also in TASK.md):
#   /opt/edge/{inventory,pricing}.py          app code, root:root 0644
#   /var/lib/inventory                         its own 64 MB ext4 filesystem (loop image /var/lib/inventory.img)
#     db/inventory.db                          SQLite, inventory:inventory
#     tmp/                                     scratch space for exports, inventory:inventory
#   /etc/edge/ca/{ca.crt,ca.key}               drill CA (on a real box the CA key would live elsewhere)
#   /etc/edge/tls/{edge.crt,edge.key}          server cert for edge.local + 127.0.0.1, valid 30 days
#   /etc/hosts                                 127.0.0.1 edge.local / 127.0.0.1 pricing.internal
#   systemd: pricing.service (:8091), inventory.service (:8090); nginx site "edge" on 127.0.0.1:8443
# Ends with "provision: ok" once https://edge.local:8443/healthz answers 200 with the CA verified.
set -euo pipefail

[[ $EUID -eq 0 ]] || { echo "provision: run as root (sudo)" >&2; exit 2; }
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
APP="$HERE/../app"

# 1. packages (nginx is preinstalled on GitHub's ubuntu-24.04 image; install only if missing)
if ! command -v nginx >/dev/null; then
  apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq nginx >/dev/null
fi

# 2. service user + code
id inventory >/dev/null 2>&1 || useradd --system --no-create-home --shell /usr/sbin/nologin inventory
install -d -o root -g root -m 0755 /opt/edge
install -o root -g root -m 0644 "$APP/inventory.py" "$APP/pricing.py" /opt/edge/

# 3. data filesystem: a small dedicated volume, like a separate disk on a real server
if ! mountpoint -q /var/lib/inventory; then
  if [[ ! -f /var/lib/inventory.img ]]; then
    fallocate -l 64M /var/lib/inventory.img
    mkfs.ext4 -q -F -L invdata /var/lib/inventory.img
  fi
  install -d -m 0755 /var/lib/inventory
  mount -o loop /var/lib/inventory.img /var/lib/inventory
fi
install -d -o inventory -g inventory -m 0750 /var/lib/inventory/db /var/lib/inventory/tmp

# 4. names
grep -qE '^127\.0\.0\.1[[:space:]]+edge\.local$' /etc/hosts || echo "127.0.0.1 edge.local" >> /etc/hosts
grep -qE '^127\.0\.0\.1[[:space:]]+pricing\.internal$' /etc/hosts || echo "127.0.0.1 pricing.internal" >> /etc/hosts

# 5. TLS: drill CA + server certificate
install -d -m 0755 /etc/edge /etc/edge/tls
install -d -m 0700 /etc/edge/ca
if [[ ! -f /etc/edge/ca/ca.crt ]]; then
  openssl req -x509 -newkey rsa:2048 -nodes -days 365 -subj "/CN=edge-1 drill CA" \
    -keyout /etc/edge/ca/ca.key -out /etc/edge/ca/ca.crt 2>/dev/null
  chmod 0644 /etc/edge/ca/ca.crt
fi
if [[ ! -f /etc/edge/tls/edge.crt ]]; then
  tmp="$(mktemp -d)"
  printf 'subjectAltName=DNS:edge.local,IP:127.0.0.1\nbasicConstraints=CA:FALSE\nextendedKeyUsage=serverAuth\n' > "$tmp/ext.cnf"
  openssl req -newkey rsa:2048 -nodes -subj "/CN=edge.local" \
    -keyout /etc/edge/tls/edge.key -out "$tmp/edge.csr" 2>/dev/null
  openssl x509 -req -in "$tmp/edge.csr" -CA /etc/edge/ca/ca.crt -CAkey /etc/edge/ca/ca.key \
    -CAcreateserial -days 30 -extfile "$tmp/ext.cnf" -out /etc/edge/tls/edge.crt 2>/dev/null
  rm -rf "$tmp"
  chmod 0600 /etc/edge/tls/edge.key
  chmod 0644 /etc/edge/tls/edge.crt
fi

# 6. units + nginx site
install -m 0644 "$HERE/systemd/inventory.service" "$HERE/systemd/pricing.service" /etc/systemd/system/
install -m 0644 "$HERE/nginx/edge.conf" /etc/nginx/sites-available/edge
ln -sfn /etc/nginx/sites-available/edge /etc/nginx/sites-enabled/edge
rm -f /etc/nginx/sites-enabled/default
nginx -t -q
systemctl daemon-reload
systemctl enable --now pricing.service inventory.service >/dev/null 2>&1
systemctl restart pricing.service inventory.service
systemctl enable nginx >/dev/null 2>&1
systemctl restart nginx

# 7. wait until healthy through the front door
for _ in $(seq 1 30); do
  if curl -fsS --max-time 2 --cacert /etc/edge/ca/ca.crt https://edge.local:8443/healthz >/dev/null 2>&1; then
    echo "provision: ok"
    exit 0
  fi
  sleep 1
done
echo "provision: edge-1 did not become healthy in 30 s" >&2
systemctl --no-pager status pricing inventory nginx >&2 || true
journalctl --no-pager -n 30 -u inventory -u pricing -u nginx >&2 || true
exit 1
