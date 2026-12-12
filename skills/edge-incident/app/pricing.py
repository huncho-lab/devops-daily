#!/usr/bin/env python3
"""pricing: the internal price service inventory calls. GIVEN, don't edit.

Standard library only. Listens on HOST:PORT (default 127.0.0.1:8091).
  GET /healthz        -> 200 {"status": "ok", "service": "pricing"}
  GET /price/<sku>    -> 200 {"sku": ..., "price_eur": float}  (deterministic per sku)
"""
import json
import os
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HOST = os.environ.get("HOST", "127.0.0.1")
PORT = int(os.environ.get("PORT", "8091"))
PRICE_RE = re.compile(r"^/price/([A-Z]{2}-[0-9]{4})$")


class Handler(BaseHTTPRequestHandler):
    server_version = "pricing/1.0"
    sys_version = ""

    def log_message(self, *args):
        pass

    def reply(self, status, body):
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/healthz":
            return self.reply(200, {"status": "ok", "service": "pricing"})
        m = PRICE_RE.match(self.path)
        if m:
            sku = m.group(1)
            cents = 500 + sum(ord(c) * (i + 1) for i, c in enumerate(sku)) % 9500
            return self.reply(200, {"sku": sku, "price_eur": cents / 100})
        return self.reply(404, {"error": "path: not found"})


if __name__ == "__main__":
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()
