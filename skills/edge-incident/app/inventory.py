#!/usr/bin/env python3
"""inventory: the service behind edge-1's nginx. GIVEN, don't edit (criterion 9 checks its sha256).

Standard library only. Listens on HOST:PORT (default 127.0.0.1:8090) behind nginx.

Environment
  HOST          bind address           (default 127.0.0.1)
  PORT          bind port              (default 8090)
  DB_PATH       SQLite file            (default /var/lib/inventory/db/inventory.db)
  PRICING_URL   base URL of pricing    (default http://pricing.internal:8091)

Routes
  GET  /healthz                -> 200 {"status": "ok", "service": "inventory", "version": ...}
                                  (shallow: never touches the database or pricing)
  GET  /items                  -> 200 {"count": n, "items": [{"sku", "name", "qty"}, ...]}
  POST /items                  -> 201 {"sku": ...}         body {"sku": "AB-1234", "name": str, "qty": int >= 0}
                                  400 {"error": "body: ..."} invalid body
                                  409 {"error": "sku: exists"}
                                  500 {"error": "db: <sqlite message>"}
  GET  /items/<sku>/price      -> 200 {"sku": ..., "price_eur": float}
                                  404 {"error": "sku: not found"}
                                  502 {"error": "pricing: <reason>"}  (2 s timeout)

Every request writes ONE JSON line to stdout (journald keeps it):
  {"ts", "level", "msg": "request", "method", "path", "status", "ms"} plus "error" when status >= 500.
Startup problems are logged with msg "startup" and level "ERROR".

On first start it creates the table and seeds 5 items.
"""
import json
import os
import re
import sqlite3
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

VERSION = "2.3.1"
HOST = os.environ.get("HOST", "127.0.0.1")
PORT = int(os.environ.get("PORT", "8090"))
DB_PATH = os.environ.get("DB_PATH", "/var/lib/inventory/db/inventory.db")
PRICING_URL = os.environ.get("PRICING_URL", "http://pricing.internal:8091").rstrip("/")
SKU_RE = re.compile(r"^[A-Z]{2}-[0-9]{4}$")
PRICE_RE = re.compile(r"^/items/([A-Z]{2}-[0-9]{4})/price$")
SEED = [
    ("FT-0942", "Fendt 942 hydraulic filter", 14),
    ("MF-7720", "Massey Ferguson 7720 fuel pump", 3),
    ("VT-3105", "Valtra T-series cab light", 22),
    ("CH-5518", "Challenger track roller", 6),
    ("GS-0100", "Precision Planting sensor", 9),
]


def log(level, msg, **fields):
    line = {"ts": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "level": level, "msg": msg}
    line.update(fields)
    print(json.dumps(line), flush=True)


def connect():
    return sqlite3.connect(DB_PATH, timeout=2)


def init_db():
    try:
        with connect() as con:
            con.execute("CREATE TABLE IF NOT EXISTS items (sku TEXT PRIMARY KEY, name TEXT NOT NULL, qty INTEGER NOT NULL)")
            if con.execute("SELECT COUNT(*) FROM items").fetchone()[0] == 0:
                con.executemany("INSERT INTO items VALUES (?, ?, ?)", SEED)
    except sqlite3.Error as exc:
        log("ERROR", "startup", error=f"db: {exc}", db_path=DB_PATH)


class Handler(BaseHTTPRequestHandler):
    server_version = "inventory/" + VERSION
    sys_version = ""

    def log_message(self, *args):  # silence the default stderr access log
        pass

    def reply(self, status, body, started, error=None):
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)
        fields = {"method": self.command, "path": self.path, "status": status,
                  "ms": round((time.monotonic() - started) * 1000, 1)}
        if error:
            fields["error"] = error
        log("ERROR" if status >= 500 else "INFO", "request", **fields)

    def do_GET(self):
        t = time.monotonic()
        if self.path == "/healthz":
            return self.reply(200, {"status": "ok", "service": "inventory", "version": VERSION}, t)
        if self.path == "/items":
            try:
                with connect() as con:
                    rows = con.execute("SELECT sku, name, qty FROM items ORDER BY sku").fetchall()
            except sqlite3.Error as exc:
                return self.reply(500, {"error": f"db: {exc}"}, t, f"db: {exc}")
            items = [{"sku": s, "name": n, "qty": q} for s, n, q in rows]
            return self.reply(200, {"count": len(items), "items": items}, t)
        m = PRICE_RE.match(self.path)
        if m:
            sku = m.group(1)
            try:
                with connect() as con:
                    found = con.execute("SELECT 1 FROM items WHERE sku = ?", (sku,)).fetchone()
            except sqlite3.Error as exc:
                return self.reply(500, {"error": f"db: {exc}"}, t, f"db: {exc}")
            if not found:
                return self.reply(404, {"error": "sku: not found"}, t)
            try:
                with urllib.request.urlopen(f"{PRICING_URL}/price/{sku}", timeout=2) as resp:
                    price = json.load(resp)["price_eur"]
            except (urllib.error.URLError, OSError, ValueError, KeyError) as exc:
                reason = getattr(exc, "reason", exc)
                return self.reply(502, {"error": f"pricing: {reason}"}, t, f"pricing: {reason}")
            return self.reply(200, {"sku": sku, "price_eur": price}, t)
        return self.reply(404, {"error": "path: not found"}, t)

    def do_POST(self):
        t = time.monotonic()
        if self.path != "/items":
            return self.reply(404, {"error": "path: not found"}, t)
        try:
            length = int(self.headers.get("Content-Length") or 0)
            body = json.loads(self.rfile.read(length) or b"null")
            if not isinstance(body, dict) or set(body) != {"sku", "name", "qty"}:
                raise ValueError("expected exactly sku, name, qty")
            if not isinstance(body["sku"], str) or not SKU_RE.match(body["sku"]):
                raise ValueError("sku must look like AB-1234")
            if not isinstance(body["name"], str) or not body["name"].strip():
                raise ValueError("name must be a non-empty string")
            if type(body["qty"]) is not int or body["qty"] < 0:
                raise ValueError("qty must be an int >= 0")
        except ValueError as exc:
            return self.reply(400, {"error": f"body: {exc}"}, t)
        try:
            with connect() as con:
                con.execute("INSERT INTO items VALUES (?, ?, ?)", (body["sku"], body["name"], body["qty"]))
        except sqlite3.IntegrityError:
            return self.reply(409, {"error": "sku: exists"}, t)
        except sqlite3.Error as exc:
            return self.reply(500, {"error": f"db: {exc}"}, t, f"db: {exc}")
        return self.reply(201, {"sku": body["sku"]}, t)


def main():
    init_db()
    try:
        server = ThreadingHTTPServer((HOST, PORT), Handler)
    except OSError as exc:
        log("ERROR", "startup", error=f"bind {HOST}:{PORT}: {exc.strerror}")
        sys.exit(1)
    log("INFO", "startup", version=VERSION, listen=f"{HOST}:{PORT}", db_path=DB_PATH, pricing_url=PRICING_URL)
    server.serve_forever()


if __name__ == "__main__":
    main()
