"""orders: a tiny order API used for the 2026-12-08 observability task.

GIVEN FILE, DON'T EDIT (criterion 14 checks its sha256).

Stdlib only. The metrics come from instrumentation.py, which YOU write
(skeleton/app/instrumentation.py describes the contract). Until that file
exists, GET /metrics answers 501 and everything else still works.

Endpoints
  GET  /healthz              200 {"status": "ok", "version": ...}
  GET  /api/orders           200 {"orders": [...]}
  POST /api/orders           201 order | 400 {"error": ...}   body {"item": str 1-40, "qty": int 1-100}
  GET  /api/orders/<id>      200 order | 404
  GET  /metrics              Prometheus text format from instrumentation.REGISTRY.render()
  GET  /admin/chaos          current chaos settings              (only when CHAOS_ENABLED=true, else 404)
  POST /admin/chaos          {"error_rate": 0..1, "latency_ms": 0..5000}   (same)

Chaos applies only to /api/* routes: every request sleeps latency_ms, and an
exact share error_rate of them answers 500 {"error": "chaos"} (deterministic:
error_rate 0.25 fails exactly every 4th /api request).

Environment: PORT (8080), APP_VERSION ("dev"), CHAOS_ENABLED ("false").
"""

import json
import os
import re
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

try:
    import instrumentation  # written by you
except ImportError:  # pragma: no cover - only before you've written it
    instrumentation = None

VERSION = os.environ.get("APP_VERSION", "dev")
CHAOS_ENABLED = os.environ.get("CHAOS_ENABLED", "false").lower() == "true"

ORDER_ID = re.compile(r"^/api/orders/(\d+)$")


class State:
    def __init__(self):
        self.lock = threading.Lock()
        self.orders = []
        self.error_rate = 0.0
        self.latency_ms = 0
        self._acc = 0.0

    def chaos_should_fail(self):
        with self.lock:
            if self.error_rate <= 0:
                return False
            self._acc += self.error_rate
            if self._acc >= 1.0 - 1e-9:
                self._acc -= 1.0
                return True
            return False

    def set_chaos(self, error_rate, latency_ms):
        with self.lock:
            self.error_rate = error_rate
            self.latency_ms = latency_ms
            self._acc = 0.0


STATE = State()


def route_of(method, path):
    """Return the route template used as the 'route' label (bounded cardinality)."""
    if path == "/healthz":
        return "/healthz"
    if path == "/api/orders":
        return "/api/orders"
    if ORDER_ID.match(path):
        return "/api/orders/{id}"
    if path == "/admin/chaos":
        return "/admin/chaos"
    if path == "/metrics":
        return "/metrics"
    return "other"


class Handler(BaseHTTPRequestHandler):
    server_version = "orders"
    sys_version = ""

    def log_message(self, fmt, *args):  # keep CI logs readable
        if os.environ.get("ACCESS_LOG", "false").lower() == "true":
            super().log_message(fmt, *args)

    # ---- helpers -------------------------------------------------------
    def _send(self, status, body, content_type="application/json"):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)
        return status

    def _body(self):
        length = int(self.headers.get("Content-Length") or 0)
        raw = self.rfile.read(length) if length else b""
        try:
            return json.loads(raw.decode() or "null")
        except (ValueError, UnicodeDecodeError):
            return None

    # ---- dispatch ------------------------------------------------------
    def _handle(self, method):
        path = self.path.split("?", 1)[0]
        route = route_of(method, path)
        started = time.perf_counter()
        status = 500
        try:
            status = self._dispatch(method, path, route)
        finally:
            if route != "/metrics" and instrumentation is not None:
                instrumentation.REGISTRY.observe_request(
                    method, route, status, time.perf_counter() - started
                )

    def _dispatch(self, method, path, route):
        if route == "/metrics" and method == "GET":
            if instrumentation is None:
                return self._send(501, {"error": "instrumentation.py missing"})
            return self._send(
                200,
                instrumentation.REGISTRY.render().encode(),
                "text/plain; version=0.0.4; charset=utf-8",
            )
        if route == "/healthz" and method == "GET":
            return self._send(200, {"status": "ok", "version": VERSION})
        if route == "/admin/chaos":
            return self._chaos(method)
        if route.startswith("/api/"):
            if STATE.latency_ms:
                time.sleep(STATE.latency_ms / 1000.0)
            if STATE.chaos_should_fail():
                return self._send(500, {"error": "chaos"})
            return self._orders(method, path, route)
        return self._send(404, {"error": "not found"})

    def _orders(self, method, path, route):
        if route == "/api/orders" and method == "GET":
            with STATE.lock:
                return self._send(200, {"orders": list(STATE.orders)})
        if route == "/api/orders" and method == "POST":
            body = self._body()
            if not isinstance(body, dict) or set(body) != {"item", "qty"}:
                return self._send(400, {"error": "body: expected {\"item\", \"qty\"}"})
            item, qty = body["item"], body["qty"]
            if not isinstance(item, str) or not 1 <= len(item) <= 40:
                return self._send(400, {"error": "item: 1-40 characters"})
            if isinstance(qty, bool) or not isinstance(qty, int) or not 1 <= qty <= 100:
                return self._send(400, {"error": "qty: integer 1-100"})
            with STATE.lock:
                order = {"id": len(STATE.orders) + 1, "item": item, "qty": qty}
                STATE.orders.append(order)
            if instrumentation is not None:
                instrumentation.REGISTRY.order_created()
            return self._send(201, order)
        match = ORDER_ID.match(path)
        if match and method == "GET":
            oid = int(match.group(1))
            with STATE.lock:
                found = [o for o in STATE.orders if o["id"] == oid]
            if found:
                return self._send(200, found[0])
            return self._send(404, {"error": "order not found"})
        return self._send(405, {"error": "method not allowed"})

    def _chaos(self, method):
        if not CHAOS_ENABLED:
            return self._send(404, {"error": "not found"})
        if method == "POST":
            body = self._body()
            if not isinstance(body, dict):
                return self._send(400, {"error": "body: expected a JSON object"})
            rate = body.get("error_rate", 0)
            lat = body.get("latency_ms", 0)
            if isinstance(rate, bool) or not isinstance(rate, (int, float)) or not 0 <= rate <= 1:
                return self._send(400, {"error": "error_rate: number 0-1"})
            if isinstance(lat, bool) or not isinstance(lat, int) or not 0 <= lat <= 5000:
                return self._send(400, {"error": "latency_ms: integer 0-5000"})
            STATE.set_chaos(float(rate), lat)
            if instrumentation is not None:
                instrumentation.REGISTRY.set_chaos(float(rate), lat / 1000.0)
        elif method != "GET":
            return self._send(405, {"error": "method not allowed"})
        return self._send(200, {"error_rate": STATE.error_rate, "latency_ms": STATE.latency_ms})

    def do_GET(self):
        self._handle("GET")

    def do_POST(self):
        self._handle("POST")

    def do_DELETE(self):
        self._handle("DELETE")


def make_server(port):
    if instrumentation is not None:
        instrumentation.REGISTRY.set_info(VERSION)
        instrumentation.REGISTRY.set_chaos(0.0, 0.0)
    return ThreadingHTTPServer(("0.0.0.0", port), Handler)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8080"))
    if len(sys.argv) > 1 and sys.argv[1] == "-healthcheck":
        import urllib.request

        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/healthz", timeout=2) as r:
                raise SystemExit(0 if r.status == 200 else 1)
        except OSError:
            raise SystemExit(1)
    server = make_server(port)
    print(f"orders {VERSION} listening on :{port} (chaos {'on' if CHAOS_ENABLED else 'off'})", flush=True)
    server.serve_forever()
