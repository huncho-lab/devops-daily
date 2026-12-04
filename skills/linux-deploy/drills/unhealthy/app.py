#!/usr/bin/env python3
"""Drill release (GIVEN, don't edit): starts fine, but never becomes healthy.

Deploy it with your deploy.sh as version 1.3.0. systemd says "active (running)",
yet /healthz answers 503. Your health gate must notice, fail and roll back.
Lesson: "the process is running" is not the same as "the service works".
"""
import json
import os
import signal
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

VERSION = (Path(__file__).resolve().parent / "VERSION").read_text().strip() if (Path(__file__).resolve().parent / "VERSION").exists() else "unknown"


class Handler(BaseHTTPRequestHandler):
    server_version = "statusd"
    sys_version = ""

    def do_GET(self):  # noqa: N802
        if self.path == "/version":
            code, body = 200, {"version": VERSION, "uid": os.getuid(), "pid": os.getpid()}
        else:
            code, body = 503, {"status": "degraded", "reason": "cache warm-up never finishes"}
        payload = (json.dumps(body) + "\n").encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)
        print(f"GET {self.path} {code}", flush=True)

    def log_message(self, format, *args):
        return


server = HTTPServer((os.environ.get("STATUSD_BIND", "127.0.0.1"), int(os.environ.get("STATUSD_PORT", "8081"))), Handler)
signal.signal(signal.SIGTERM, lambda *_: sys.exit(0))
print(f"statusd {VERSION} listening (warming cache...)", flush=True)
server.serve_forever()
