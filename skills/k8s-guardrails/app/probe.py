#!/usr/bin/env python3
"""probe: a tiny HTTP service for network-policy drills (given, don't edit).

Python 3.12 stdlib only. One image, many roles: web, api, db and intruder are all this program with a
different APP_NAME. It answers HTTP and it can test a TCP connection from inside its own pod, which is
how you find out what a NetworkPolicy really allows.

Modes
  probe.py serve                         HTTP server on 0.0.0.0:$PORT (default 8080)
  probe.py check <host> <port> [timeout] one TCP connect from here; prints exactly one word:
                                         open | refused | blocked | dns-fail | error   (exit 0)
                                         bad arguments -> usage on stderr, exit 2

HTTP endpoints (serve mode)
  GET /healthz                       200 text "ok"
  GET /whoami                        200 JSON {"app", "namespace", "uid", "token_mounted"}
  GET /probe?host=H&port=P[&timeout=T]
                                     200 JSON {"target": "H:P", "result": <word above>, "ms": <int>}
                                     400 JSON {"error": "..."} if host is missing, port not 1..65535,
                                     or timeout not 0.1..10 (default 2)
  anything else                      404 JSON {"error": "not found"}

Result words
  open      the TCP handshake completed
  refused   something answered with RST (nothing listening on that port)
  blocked   no answer before the timeout (what a dropping NetworkPolicy looks like)
  dns-fail  the name did not resolve (is DNS egress allowed?)
  error     any other OS error (e.g. network unreachable)

Settings (environment)
  PORT            listen port (default 8080)
  APP_NAME        reported by /whoami (default "probe")
  POD_NAMESPACE   reported by /whoami (set it with the downward API; default "")

Logs: one JSON line per request on stderr: {"path", "status", "ms"}.
"""

import json
import os
import socket
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

TOKEN_PATH = "/var/run/secrets/kubernetes.io/serviceaccount/token"


def check(host, port, timeout=2.0):
    """Try one TCP connection. Return one of: open, refused, blocked, dns-fail, error."""
    try:
        sock = socket.create_connection((host, port), timeout=timeout)
    except socket.gaierror:
        return "dns-fail"
    except ConnectionRefusedError:
        return "refused"
    except (TimeoutError, socket.timeout):
        return "blocked"
    except OSError:
        return "error"
    sock.close()
    return "open"


def parse_probe_query(query):
    """Validate /probe parameters. Return (host, port, timeout) or raise ValueError(<why>)."""
    params = parse_qs(query)
    host = params.get("host", [""])[0].strip()
    if not host:
        raise ValueError("host is required")
    try:
        port = int(params.get("port", [""])[0])
    except ValueError:
        raise ValueError("port must be an integer") from None
    if not 1 <= port <= 65535:
        raise ValueError("port must be 1..65535")
    try:
        timeout = float(params.get("timeout", ["2"])[0])
    except ValueError:
        raise ValueError("timeout must be a number") from None
    if not 0.1 <= timeout <= 10:
        raise ValueError("timeout must be 0.1..10")
    return host, port, timeout


class Handler(BaseHTTPRequestHandler):
    server_version = "probe/1.0"

    def _send(self, status, body, content_type="application/json"):
        data = body.encode() if isinstance(body, str) else json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)
        self._status = status

    def do_GET(self):  # noqa: N802 (http.server naming)
        start = time.monotonic()
        url = urlparse(self.path)
        if url.path == "/healthz":
            self._send(200, "ok", "text/plain")
        elif url.path == "/whoami":
            self._send(200, {
                "app": os.environ.get("APP_NAME", "probe"),
                "namespace": os.environ.get("POD_NAMESPACE", ""),
                "uid": os.getuid(),
                "token_mounted": os.path.exists(TOKEN_PATH),
            })
        elif url.path == "/probe":
            try:
                host, port, timeout = parse_probe_query(url.query)
            except ValueError as exc:
                self._send(400, {"error": str(exc)})
            else:
                t0 = time.monotonic()
                result = check(host, port, timeout)
                self._send(200, {"target": f"{host}:{port}", "result": result,
                                 "ms": int((time.monotonic() - t0) * 1000)})
        else:
            self._send(404, {"error": "not found"})
        line = {"path": url.path, "status": getattr(self, "_status", 0),
                "ms": int((time.monotonic() - start) * 1000)}
        print(json.dumps(line), file=sys.stderr, flush=True)

    def log_message(self, *args):  # silence the default access log; we print JSON above
        pass


def make_server(port):
    return ThreadingHTTPServer(("0.0.0.0", port), Handler)


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if argv[:1] == ["serve"] and len(argv) == 1:
        server = make_server(int(os.environ.get("PORT", "8080")))
        print(json.dumps({"msg": "listening", "port": server.server_address[1]}), file=sys.stderr, flush=True)
        try:
            server.serve_forever()
        except KeyboardInterrupt:
            pass
        return 0
    if argv[:1] == ["check"] and len(argv) in (3, 4):
        try:
            port = int(argv[2])
            timeout = float(argv[3]) if len(argv) == 4 else 2.0
            if not 1 <= port <= 65535 or not 0.1 <= timeout <= 10:
                raise ValueError
        except ValueError:
            print("probe: port must be 1..65535 and timeout 0.1..10", file=sys.stderr)
            return 2
        print(check(argv[1], port, timeout))
        return 0
    print("usage: probe.py serve | probe.py check <host> <port> [timeout]", file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
