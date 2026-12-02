#!/usr/bin/env python3
"""visits-api: the service behind the checkout visit counter.

GIVEN CODE, part of the incident scenario. Do not edit (criterion 14 checks it is unchanged).
The app is correct: every fault in this incident is in the deployment config, not here.

Standard library only, so it runs on the plain python:3.12-slim image with no pip install.
It talks to Redis with a few raw RESP commands over a socket.

Configuration (environment variables):
  PORT        port to listen on (default 8000)
  REDIS_HOST  host name of the Redis server (required; the app exits with code 3 if unset)
  REDIS_PORT  Redis port (default 6379)
  APP_NAME    name reported in responses (default "visits-api")

Routes:
  GET /healthz     200 {"status": "ok"}                        liveness, never touches Redis
  GET /readyz      200 {"status": "ready", "redis": "PONG"}   readiness, PINGs Redis
                   503 {"status": "not ready", "error": "redis: <reason>"}
  GET /api/visits  200 {"service": APP_NAME, "visits": <n>}   INCRs the Redis key "visits"
                   503 {"error": "redis: <reason>"}
  anything else    404 {"error": "not found"}
Every request is logged to stdout as one JSON line (time, method, path, status, ms, request_id).
"""
import json
import os
import socket
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = int(os.environ.get("PORT", "8000"))
REDIS_HOST = os.environ.get("REDIS_HOST", "")
REDIS_PORT = int(os.environ.get("REDIS_PORT", "6379"))
APP_NAME = os.environ.get("APP_NAME", "visits-api")


class RedisError(Exception):
    pass


def redis_command(*parts, timeout=2.0):
    """Send one command in RESP format and return the decoded reply (simple string or integer)."""
    payload = f"*{len(parts)}\r\n".encode()
    for part in parts:
        data = str(part).encode()
        payload += b"$" + str(len(data)).encode() + b"\r\n" + data + b"\r\n"
    try:
        with socket.create_connection((REDIS_HOST, REDIS_PORT), timeout=timeout) as sock:
            sock.sendall(payload)
            reply = b""
            while not reply.endswith(b"\r\n"):
                chunk = sock.recv(512)
                if not chunk:
                    break
                reply += chunk
    except OSError as exc:  # DNS failure, connection refused, timeout ...
        raise RedisError(str(exc)) from exc
    line = reply.decode(errors="replace").strip()
    if line.startswith("+"):
        return line[1:]
    if line.startswith(":"):
        return int(line[1:])
    if line.startswith("-"):
        raise RedisError(line[1:])
    raise RedisError(f"unexpected reply {line!r}")


class Handler(BaseHTTPRequestHandler):
    server_version = "visits-api/1.0"

    def _send(self, status, body):
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)
        self._status = status

    def do_GET(self):  # noqa: N802 (http.server naming)
        started = time.monotonic()
        self._status = 500
        try:
            if self.path == "/healthz":
                self._send(200, {"status": "ok"})
            elif self.path == "/readyz":
                try:
                    self._send(200, {"status": "ready", "redis": redis_command("PING")})
                except RedisError as exc:
                    self._send(503, {"status": "not ready", "error": f"redis: {exc}"})
            elif self.path == "/api/visits":
                try:
                    self._send(200, {"service": APP_NAME, "visits": redis_command("INCR", "visits")})
                except RedisError as exc:
                    self._send(503, {"error": f"redis: {exc}"})
            else:
                self._send(404, {"error": "not found"})
        finally:
            print(json.dumps({
                "time": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "method": "GET",
                "path": self.path,
                "status": self._status,
                "ms": round((time.monotonic() - started) * 1000, 1),
                "request_id": self.headers.get("X-Request-ID", "-"),
            }), flush=True)

    def log_message(self, *args):  # silence the default stderr access log; we log JSON above
        pass


def main():
    if not REDIS_HOST:
        print("FATAL: REDIS_HOST is not set", file=sys.stderr, flush=True)
        sys.exit(3)
    print(f"visits-api listening on 0.0.0.0:{PORT}, redis at {REDIS_HOST}:{REDIS_PORT}", flush=True)
    ThreadingHTTPServer(("0.0.0.0", PORT), Handler).serve_forever()


if __name__ == "__main__":
    main()
