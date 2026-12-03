"""release-demo: a tiny HTTP service for the 2026-12-03 release-pipeline task.

GIVEN FILE, don't edit (criterion 14 checks its sha256). Your job today is the
pipeline that builds, tests, scans and publishes this service, not the service.

Standard library only (Python 3.12+), no pip install needed.

Environment variables
  PORT         port to listen on (default 8080)
  APP_VERSION  version string reported by /version (default "dev")
  GIT_SHA      commit the image was built from, reported by /version (default "unknown")

Routes (all responses are JSON with Content-Type: application/json)
  GET /         200 {"service": "release-demo", "routes": ["/", "/healthz", "/version"]}
  GET /healthz  200 {"status": "ok"}
  GET /version  200 {"version": APP_VERSION, "git_sha": GIT_SHA, "python": "3.12.x", "uid": <process uid>}
  anything else 404 {"error": "not found"}

Run locally:  PORT=8080 APP_VERSION=0.0.1 GIT_SHA=abc123 python3 server.py
Tests:        python3 -m unittest -v test_server.py   (from this folder)
"""

import json
import os
import platform
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SERVICE = "release-demo"
ROUTES = ["/", "/healthz", "/version"]


def version_info():
    return {
        "version": os.environ.get("APP_VERSION", "dev"),
        "git_sha": os.environ.get("GIT_SHA", "unknown"),
        "python": platform.python_version(),
        "uid": os.getuid() if hasattr(os, "getuid") else None,
    }


def route(path):
    """Return (status, body dict) for a GET path. Query strings are ignored."""
    path = path.split("?", 1)[0]
    if path == "/":
        return 200, {"service": SERVICE, "routes": ROUTES}
    if path == "/healthz":
        return 200, {"status": "ok"}
    if path == "/version":
        return 200, version_info()
    return 404, {"error": "not found"}


class Handler(BaseHTTPRequestHandler):
    server_version = SERVICE

    def do_GET(self):
        status, body = route(self.path)
        payload = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, fmt, *args):
        # One line per request on stdout, so `docker logs` shows it.
        print(f"{self.address_string()} {fmt % args}", flush=True)


def main():
    port = int(os.environ.get("PORT", "8080"))
    httpd = ThreadingHTTPServer(("0.0.0.0", port), Handler)
    print(f"{SERVICE} listening on :{port} version={version_info()['version']}", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()


if __name__ == "__main__":
    main()
