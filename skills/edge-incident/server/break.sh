#!/usr/bin/env bash
# GIVEN, don't edit. Injects ONE fault into a healthy edge-1 (run provision.sh first).
#   sudo skills/edge-incident/server/break.sh <scenario>
#   sudo skills/edge-incident/server/break.sh --random      (stretch goal: you don't learn which)
#
# Scenarios: none cert_expired port_conflict dns disk_full permissions
#
# SPOILER WARNING: this file tells you what each fault is. Write your predictions in NOTES.md and
# build diagnose.sh from what the *server* shows you. Your diagnose.sh must never read this file,
# its output, or the scenario name (criterion 5).
set -euo pipefail

SCENARIOS=(none cert_expired port_conflict dns disk_full permissions)
usage() { echo "usage: break.sh <none|cert_expired|port_conflict|dns|disk_full|permissions> | --random" >&2; exit 2; }

[[ $EUID -eq 0 ]] || { echo "break: run as root (sudo)" >&2; exit 2; }
[[ $# -eq 1 ]] || usage
s="$1"
if [[ "$s" == "--random" ]]; then
  s="${SCENARIOS[$((RANDOM % ${#SCENARIOS[@]}))]}"
fi
case " ${SCENARIOS[*]} " in *" $s "*) ;; *) usage ;; esac
mountpoint -q /var/lib/inventory || { echo "break: edge-1 is not provisioned" >&2; exit 2; }

case "$s" in
  none)
    ;;

  cert_expired)
    # The certificate was "renewed" from an old CSR with last year's validity window.
    tmp="$(mktemp -d)"
    mkdir -p "$tmp/new"
    : > "$tmp/index.txt"
    echo 4A2F > "$tmp/serial"
    cat > "$tmp/ca.cnf" <<EOF
[ca]
default_ca = d
[d]
database = $tmp/index.txt
new_certs_dir = $tmp/new
serial = $tmp/serial
default_md = sha256
policy = p
copy_extensions = none
[p]
commonName = supplied
EOF
    printf 'subjectAltName=DNS:edge.local,IP:127.0.0.1\nbasicConstraints=CA:FALSE\nextendedKeyUsage=serverAuth\n' > "$tmp/ext.cnf"
    openssl req -new -key /etc/edge/tls/edge.key -subj "/CN=edge.local" -out "$tmp/edge.csr" 2>/dev/null
    openssl ca -batch -notext -config "$tmp/ca.cnf" -cert /etc/edge/ca/ca.crt -keyfile /etc/edge/ca/ca.key \
      -startdate 20251101000000Z -enddate 20261130000000Z -extfile "$tmp/ext.cnf" \
      -in "$tmp/edge.csr" -out /etc/edge/tls/edge.crt >/dev/null 2>&1
    rm -rf "$tmp"
    chmod 0644 /etc/edge/tls/edge.crt
    systemctl reload nginx
    ;;

  port_conflict)
    # An old metrics exporter someone "temporarily" started grabs the app's port during a restart.
    install -d -m 0755 /srv/legacy-exporter
    echo "legacy exporter v0.3" > /srv/legacy-exporter/index.html
    systemctl stop inventory.service
    systemd-run --quiet --unit=legacy-exporter --property=Restart=always \
      /usr/bin/python3 -m http.server 8090 --bind 127.0.0.1 --directory /srv/legacy-exporter
    sleep 1
    systemctl start inventory.service || true
    sleep 6   # let systemd burn through its restart attempts
    ;;

  dns)
    # A hosts-file "cleanup" points pricing.internal at an address that doesn't answer.
    sed -i -E 's/^127\.0\.0\.1[[:space:]]+pricing\.internal$/192.0.2.53 pricing.internal/' /etc/hosts
    ;;

  disk_full)
    # A nightly export job left a huge partial file behind on the data volume.
    dd if=/dev/zero of=/var/lib/inventory/tmp/.export-20261211-0215.part bs=1M status=none 2>/dev/null || true
    chown inventory:inventory /var/lib/inventory/tmp/.export-20261211-0215.part
    sync
    ;;

  permissions)
    # A restore "as root" left the database owned by root.
    chown -R root:root /var/lib/inventory/db
    chmod 0755 /var/lib/inventory/db
    chmod 0644 /var/lib/inventory/db/inventory.db
    ;;
esac

echo "break: done"
