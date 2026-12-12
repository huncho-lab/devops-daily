# On-call handover: edge-1 keeps breaking, and nobody can say why fast enough

**Service:** edge-1 (one Linux VM): nginx with TLS on `https://edge.local:8443` → **inventory** API (systemd, port 8090, SQLite on its own 64 MB data volume) → **pricing** API (systemd, `pricing.internal:8091`).
**Users:** dealer workshop tablets that look up spare parts, add stock and check prices.
**Assigned to:** you, as next week's on-call.

## What the last month looked like

Five pages in four weeks, each one a different fault, each found after 40–90 minutes of someone
typing random commands over SSH. The postmortems all end with the same action item:
*"on-call needs a faster, repeatable way to tell what is wrong."*

The team's ask for you:

1. **A smoke test** that tells, in seconds, whether edge-1 works *for a user* (TLS verified, read, write, price).
2. **An evidence collector**, so the first two minutes of every page are automatic and the evidence is kept.
3. **A diagnoser** that names the fault from what the server shows, without being told.
4. **A fixer** for each known fault that restores service without rebuilding the box and without losing data.
5. **A runbook and one postmortem**, written so the next on-call doesn't need you.

## What "healthy" means (provision.sh builds exactly this)

- `curl --cacert /etc/edge/ca/ca.crt https://edge.local:8443/healthz` → 200 `{"status": "ok", "service": "inventory", ...}` with the certificate **verified** (no `-k`, ever).
- `GET /items` → 200 with `count` ≥ 5 (5 seeded items).
- `POST /items` with a new SKU → 201, and `count` goes up by exactly 1.
- `GET /items/FT-0942/price` → 200 `{"sku": "FT-0942", "price_eur": <number>}` within a couple of seconds.
- `systemctl is-active pricing inventory nginx` → three times `active`.
- The data in `/var/lib/inventory/db/inventory.db` is **business data**: never delete it, never re-provision to "fix" it.

Note that `/healthz` is **shallow**: it never touches the database or pricing. Some faults leave it green
while users are broken. That's on purpose, and a common real-world trap.

## The five known faults (names only)

The fault IDs the team uses are `cert_expired`, `port_conflict`, `dns`, `disk_full`, `permissions`,
plus `none` when nothing is wrong. What each one looks like is for you to find out from the server.
`server/break.sh` reproduces them, but **it's a spoiler**: predict first (NOTES.md), read it later.

## Rules

- Don't edit `app/`, `server/` or this file (checked with `server/SHA256SUMS`).
- Your scripts may use only what's on a stock ubuntu-24.04 runner (bash, coreutils, systemctl,
  journalctl, ss, df, du, findmnt, getent, openssl, curl, jq, python3).
- `fix.sh` must never run `provision.sh`, re-create the filesystem, delete the database, reboot,
  or use `chmod 777`.
