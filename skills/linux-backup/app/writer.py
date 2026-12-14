#!/usr/bin/env python3
"""GIVEN, don't edit. inventory-writer: a small service that never stops writing.

It stands in for the busy production database you have to back up without
stopping it. Every TICK seconds it records one stock movement in SQLite:

    events(id INTEGER PRIMARY KEY AUTOINCREMENT, ts TEXT, sku TEXT, qty INTEGER)

Facts you need for today (read them, they matter for the drills):
  * The database runs in WAL mode (journal_mode=WAL). New rows land in
    inventory.db-wal first and only reach inventory.db at a checkpoint.
  * Automatic checkpoints are OFF (wal_autocheckpoint=0). The writer checkpoints
    itself every CHECKPOINT_EVERY seconds (default 900 = 15 min) and on clean stop.
    So for the first 15 minutes after a start, inventory.db alone is nearly empty.
  * One log line per event is appended to LOG_FILE. On SIGHUP the log file is
    closed and reopened (so logrotate can use create + postrotate instead of
    copytruncate). On SIGTERM it checkpoints and exits 0.

Settings (environment variables, defaults in brackets):
  INVENTORY_DB       [/var/lib/inventory/inventory.db]
  INVENTORY_LOG      [/var/log/inventory/writer.log]
  INVENTORY_TICK     [0.05]   seconds between events (about 20 rows/s)
  CHECKPOINT_EVERY   [900]    seconds between checkpoints

Standard library only. Python 3.10+.
"""
import os
import random
import signal
import sqlite3
import sys
import time
from datetime import datetime, timezone

DB = os.environ.get("INVENTORY_DB", "/var/lib/inventory/inventory.db")
LOG_FILE = os.environ.get("INVENTORY_LOG", "/var/log/inventory/writer.log")
TICK = float(os.environ.get("INVENTORY_TICK", "0.05"))
CHECKPOINT_EVERY = float(os.environ.get("CHECKPOINT_EVERY", "900"))

SKUS = ["AGC-1001", "AGC-2040", "FT-7720", "MF-3105", "VT-0942", "CH-5518"]

_state = {"stop": False, "reopen": False}


def _on_term(signum, frame):
    _state["stop"] = True


def _on_hup(signum, frame):
    _state["reopen"] = True


def utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.%fZ")


def open_log():
    return open(LOG_FILE, "a", buffering=1, encoding="utf-8")


def open_db():
    conn = sqlite3.connect(DB, isolation_level=None, timeout=10)
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA wal_autocheckpoint=0")
    conn.execute("PRAGMA synchronous=NORMAL")
    conn.execute(
        "CREATE TABLE IF NOT EXISTS events ("
        " id INTEGER PRIMARY KEY AUTOINCREMENT,"
        " ts TEXT NOT NULL,"
        " sku TEXT NOT NULL,"
        " qty INTEGER NOT NULL)"
    )
    return conn


def main():
    signal.signal(signal.SIGTERM, _on_term)
    signal.signal(signal.SIGINT, _on_term)
    signal.signal(signal.SIGHUP, _on_hup)

    log = open_log()
    conn = open_db()
    start_id = conn.execute("SELECT COALESCE(MAX(id), 0) FROM events").fetchone()[0]
    log.write(f"{utc_now()} writer: start pid={os.getpid()} db={DB} last_id={start_id}\n")
    print(f"writer: started, db={DB}, last_id={start_id}", flush=True)

    rng = random.Random()
    last_checkpoint = time.monotonic()
    while not _state["stop"]:
        if _state["reopen"]:
            _state["reopen"] = False
            log.close()
            log = open_log()
            log.write(f"{utc_now()} writer: log reopened (SIGHUP)\n")
        ts = utc_now()
        sku = rng.choice(SKUS)
        qty = rng.randint(-5, 20) or 1
        cur = conn.execute("INSERT INTO events (ts, sku, qty) VALUES (?, ?, ?)", (ts, sku, qty))
        log.write(f"{ts} event id={cur.lastrowid} sku={sku} qty={qty}\n")
        if time.monotonic() - last_checkpoint >= CHECKPOINT_EVERY:
            conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
            log.write(f"{utc_now()} writer: checkpoint\n")
            last_checkpoint = time.monotonic()
        time.sleep(TICK)

    conn.execute("PRAGMA wal_checkpoint(TRUNCATE)")
    conn.close()
    log.write(f"{utc_now()} writer: stopped cleanly\n")
    log.close()
    print("writer: stopped", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
