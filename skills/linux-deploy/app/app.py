#!/usr/bin/env python3
"""statusd: a tiny status service you deploy to a Linux server (GIVEN, don't edit).

It is the workload for the 2026-12-04 task. Your job is everything around it:
the server provisioning, the systemd unit, the nginx reverse proxy, the deploy
and rollback scripts. Python 3.10+ standard library only, no pip install.

Configuration (environment variables, e.g. from /etc/statusd/statusd.env):
  STATUSD_BIND      address to listen on            (default 127.0.0.1)
  STATUSD_PORT      port to listen on               (default 8081)
  STATUSD_DATA_DIR  writable directory for state    (default ./data)

Version: read from a file named VERSION next to this app.py (one line,
e.g. "1.1.0"). Missing file -> "unknown". Your deploy script writes it.

Routes (all responses are JSON):
  GET  /healthz  200 {"status": "ok"} when STATUSD_DATA_DIR is a writable
                 directory, else 503 {"status": "degraded", "reason": "..."}
  GET  /version  200 {"version", "release_dir", "uid", "pid", "started_at"}
                 release_dir = the resolved directory this app.py runs from
  GET  /hits     200 {"hits": n}   (n stored in STATUSD_DATA_DIR/hits.txt)
  POST /hit      200 {"hits": n+1} (increments and stores the counter)
  anything else  404 {"error": "not found"}

Logs: one line per request on stdout (journald picks it up), startup and
shutdown lines on stdout. SIGTERM shuts down cleanly with exit code 0.

Run locally:  STATUSD_DATA_DIR=/tmp/statusd python3 app.py
"""

from __future__ import annotations

import json
import os
import signal
import sys
import threading
import time
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
STARTED_AT = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
_LOCK = threading.Lock()


def read_version(app_dir: Path = APP_DIR) -> str:
    try:
        text = (app_dir / "VERSION").read_text(encoding="utf-8").strip()
    except OSError:
        return "unknown"
    return text or "unknown"


def data_dir_problem(data_dir: Path) -> str | None:
    """Return None when data_dir is a writable directory, else a reason."""
    if not data_dir.is_dir():
        return f"data dir {data_dir} does not exist"
    if not os.access(data_dir, os.W_OK | os.X_OK):
        return f"data dir {data_dir} is not writable"
    return None


def read_hits(data_dir: Path) -> int:
    try:
        return int((data_dir / "hits.txt").read_text(encoding="utf-8").strip() or 0)
    except (OSError, ValueError):
        return 0


def write_hits(data_dir: Path, value: int) -> None:
    tmp = data_dir / "hits.txt.tmp"
    tmp.write_text(f"{value}\n", encoding="utf-8")
    os.replace(tmp, data_dir / "hits.txt")


def make_handler(data_dir: Path, app_dir: Path):
    class Handler(BaseHTTPRequestHandler):
        server_version = "statusd"
        sys_version = ""

        def _send(self, code: int, body: dict) -> None:
            payload = (json.dumps(body) + "\n").encode("utf-8")
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            self.wfile.write(payload)

        def do_GET(self) -> None:  # noqa: N802 (http.server naming)
            start = time.monotonic()
            if self.path == "/healthz":
                problem = data_dir_problem(data_dir)
                if problem is None:
                    code, body = 200, {"status": "ok"}
                else:
                    code, body = 503, {"status": "degraded", "reason": problem}
            elif self.path == "/version":
                code, body = 200, {
                    "version": read_version(app_dir),
                    "release_dir": str(app_dir),
                    "uid": os.getuid(),
                    "pid": os.getpid(),
                    "started_at": STARTED_AT,
                }
            elif self.path == "/hits":
                code, body = 200, {"hits": read_hits(data_dir)}
            else:
                code, body = 404, {"error": "not found"}
            self._send(code, body)
            self._log(code, start)

        def do_POST(self) -> None:  # noqa: N802
            start = time.monotonic()
            if self.path == "/hit":
                try:
                    with _LOCK:
                        value = read_hits(data_dir) + 1
                        write_hits(data_dir, value)
                    code, body = 200, {"hits": value}
                except OSError as exc:
                    code, body = 503, {"error": f"cannot store hits: {exc.strerror}"}
            else:
                code, body = 404, {"error": "not found"}
            self._send(code, body)
            self._log(code, start)

        def _log(self, code: int, start: float) -> None:
            ms = (time.monotonic() - start) * 1000
            print(f"{self.command} {self.path} {code} {ms:.1f}ms", flush=True)

        def log_message(self, format: str, *args) -> None:  # silence default stderr log
            return

    return Handler


def create_server(bind: str, port: int, data_dir: Path, app_dir: Path = APP_DIR) -> ThreadingHTTPServer:
    server = ThreadingHTTPServer((bind, port), make_handler(data_dir, app_dir))
    server.daemon_threads = True
    return server


def main() -> int:
    bind = os.environ.get("STATUSD_BIND", "127.0.0.1")
    port = int(os.environ.get("STATUSD_PORT", "8081"))
    data_dir = Path(os.environ.get("STATUSD_DATA_DIR", "./data"))
    server = create_server(bind, port, data_dir)

    def stop(signum, _frame):
        print(f"statusd: got signal {signum}, shutting down", flush=True)
        threading.Thread(target=server.shutdown, daemon=True).start()

    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    print(
        f"statusd {read_version()} listening on {bind}:{port} "
        f"(data dir {data_dir}, uid {os.getuid()}, pid {os.getpid()})",
        flush=True,
    )
    server.serve_forever()
    server.server_close()
    print("statusd: stopped", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
