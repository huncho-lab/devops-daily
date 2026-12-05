#!/usr/bin/env python3
"""slo-api: a tiny read-only metrics API for the SLO console (GIVEN, don't edit).

Standard library only. Serves the JSON files in ../fixtures (or $FIXTURES_DIR).

Run:   python3 api/server.py                     # http://127.0.0.1:8787
       CHAOS_EVERY=3 python3 api/server.py       # every 3rd counted request fails with 503
Tests: python3 -m unittest discover -s api -v

Environment
  BIND            address to listen on            (default 127.0.0.1)
  PORT            port                            (default 8787)
  FIXTURES_DIR    folder with services.json, metrics.json, deploys.json
  CHAOS_EVERY     N > 0: every Nth *counted* request returns 503 + "Retry-After: 1"
                  (counted = every GET under /api/ except /api/health; 0 or unset = off)
  CHAOS_DELAY_MS  extra delay in ms before every /api/metrics response (default 0)

Routes (all GET, all JSON, all with "Cache-Control: no-store" and an "X-Request-Id" header)
  /api/health
      200 {"status": "ok", "counted_requests": <int>}
  /api/services
      200 {"services": [{"id", "name", "slo_target", "latency_slo_ms"}, ...]}
  /api/metrics?service=<id>[&from=<ISO>][&to=<ISO>]
      200 {"service": <id>, "step_seconds": 300, "buckets": [{"ts", "requests", "errors", "p95_ms"}, ...]}
      buckets are 5-minute buckets, oldest first; "ts" is the bucket START (UTC).
      from/to (YYYY-MM-DDTHH:MM:SSZ) keep buckets with from <= ts < to.
      p95_ms is null when the bucket had no requests (a scrape gap).
      400 "service: required" | "from: ..." | "to: ..."   404 "service: unknown '<id>'"
  /api/deploys[?service=<id>][&limit=<1..50>][&cursor=<opaque>]
      200 {"deploys": [{"id", "service", "version", "deployed_at", "author", "commit"}, ...],
           "next_cursor": <string or null>}
      newest first (deployed_at desc, then id desc); limit defaults to 10.
      Pass next_cursor back unchanged to get the next page; null means last page.
      400 "limit: ..." | "cursor: ..."   404 "service: unknown '<id>'"
  anything else: 404 {"error": "path: ..."}; other methods: 405.

Error bodies are always {"error": "<field>: <reason>"}.
"""
import base64
import binascii
import datetime as dt
import json
import os
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

HERE = os.path.dirname(os.path.abspath(__file__))
STEP_SECONDS = 300
MAX_LIMIT = 50
DEFAULT_LIMIT = 10


def load_fixtures(folder):
    with open(os.path.join(folder, "services.json"), encoding="utf-8") as f:
        services = json.load(f)
    with open(os.path.join(folder, "metrics.json"), encoding="utf-8") as f:
        metrics = json.load(f)
    with open(os.path.join(folder, "deploys.json"), encoding="utf-8") as f:
        deploys = json.load(f)
    deploys = sorted(deploys, key=lambda d: (d["deployed_at"], d["id"]), reverse=True)
    return services, metrics, deploys


def parse_ts(value):
    """Strict YYYY-MM-DDTHH:MM:SSZ -> aware datetime, or raise ValueError."""
    if not isinstance(value, str) or len(value) != 20 or not value.endswith("Z"):
        raise ValueError("expected YYYY-MM-DDTHH:MM:SSZ")
    return dt.datetime.strptime(value, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)


def encode_cursor(offset):
    return base64.urlsafe_b64encode(f"offset:{offset}".encode()).decode().rstrip("=")


def decode_cursor(cursor):
    padded = cursor + "=" * (-len(cursor) % 4)
    try:
        raw = base64.urlsafe_b64decode(padded.encode()).decode()
    except (binascii.Error, UnicodeDecodeError, ValueError):
        raise ValueError("invalid") from None
    prefix, _, num = raw.partition(":")
    if prefix != "offset" or not num.isdigit():
        raise ValueError("invalid")
    return int(num)


class Api:
    def __init__(self, fixtures_dir, chaos_every=0, chaos_delay_ms=0):
        self.services, self.metrics, self.deploys = load_fixtures(fixtures_dir)
        self.service_ids = [s["id"] for s in self.services]
        self.chaos_every = chaos_every
        self.chaos_delay_ms = chaos_delay_ms
        self.counted = 0
        self.request_id = 0
        self.lock = threading.Lock()

    def handle(self, method, raw_path):
        """Return (status, headers dict, body dict)."""
        url = urlparse(raw_path)
        path = url.path.rstrip("/") or "/"
        query = {k: v[-1] for k, v in parse_qs(url.query, keep_blank_values=True).items()}
        with self.lock:
            self.request_id += 1
            headers = {"X-Request-Id": str(self.request_id)}
            if method != "GET":
                return 405, {**headers, "Allow": "GET"}, {"error": "method: only GET is allowed"}
            if path == "/api/health":
                return 200, headers, {"status": "ok", "counted_requests": self.counted}
            if path.startswith("/api/"):
                self.counted += 1
                if self.chaos_every > 0 and self.counted % self.chaos_every == 0:
                    return 503, {**headers, "Retry-After": "1"}, {"error": "chaos: injected 503"}
        if path == "/api/services":
            return 200, headers, {"services": self.services}
        if path == "/api/metrics":
            if self.chaos_delay_ms > 0:
                time.sleep(self.chaos_delay_ms / 1000)
            return self.get_metrics(query, headers)
        if path == "/api/deploys":
            return self.get_deploys(query, headers)
        return 404, headers, {"error": f"path: no route for {path}"}

    def get_metrics(self, query, headers):
        service = query.get("service", "")
        if not service:
            return 400, headers, {"error": "service: required"}
        if service not in self.metrics:
            return 404, headers, {"error": f"service: unknown '{service}'"}
        bounds = {}
        for name in ("from", "to"):
            if name in query:
                try:
                    bounds[name] = parse_ts(query[name])
                except ValueError as exc:
                    return 400, headers, {"error": f"{name}: {exc}"}
        if "from" in bounds and "to" in bounds and bounds["from"] >= bounds["to"]:
            return 400, headers, {"error": "from: must be before to"}
        buckets = []
        for b in self.metrics[service]:
            ts = parse_ts(b["ts"])
            if "from" in bounds and ts < bounds["from"]:
                continue
            if "to" in bounds and ts >= bounds["to"]:
                continue
            buckets.append(dict(b))
        return 200, headers, {"service": service, "step_seconds": STEP_SECONDS, "buckets": buckets}

    def get_deploys(self, query, headers):
        service = query.get("service")
        if service is not None and service not in self.service_ids:
            return 404, headers, {"error": f"service: unknown '{service}'"}
        raw_limit = query.get("limit", str(DEFAULT_LIMIT))
        if not raw_limit.isdigit() or not 1 <= int(raw_limit) <= MAX_LIMIT:
            return 400, headers, {"error": f"limit: must be an integer 1..{MAX_LIMIT}"}
        limit = int(raw_limit)
        rows = [d for d in self.deploys if service is None or d["service"] == service]
        offset = 0
        if "cursor" in query:
            try:
                offset = decode_cursor(query["cursor"])
            except ValueError:
                return 400, headers, {"error": "cursor: invalid, pass next_cursor back unchanged"}
            if offset > len(rows):
                return 400, headers, {"error": "cursor: out of range"}
        page = [dict(d) for d in rows[offset:offset + limit]]
        nxt = offset + limit
        return 200, headers, {"deploys": page, "next_cursor": encode_cursor(nxt) if nxt < len(rows) else None}


def make_handler(api):
    class Handler(BaseHTTPRequestHandler):
        server_version = "slo-api/1.0"
        sys_version = ""

        def _send(self):
            status, headers, body = api.handle(self.command, self.path)
            data = json.dumps(body).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            for k, v in headers.items():
                self.send_header(k, v)
            self.end_headers()
            self.wfile.write(data)

        do_GET = do_POST = do_PUT = do_DELETE = do_PATCH = _send

        def log_message(self, fmt, *args):
            sys.stderr.write("slo-api %s %s\n" % (self.address_string(), fmt % args))

    return Handler


def main():
    api = Api(
        os.environ.get("FIXTURES_DIR", os.path.join(HERE, "..", "fixtures")),
        chaos_every=int(os.environ.get("CHAOS_EVERY", "0") or 0),
        chaos_delay_ms=int(os.environ.get("CHAOS_DELAY_MS", "0") or 0),
    )
    bind = os.environ.get("BIND", "127.0.0.1")
    port = int(os.environ.get("PORT", "8787"))
    httpd = ThreadingHTTPServer((bind, port), make_handler(api))
    print(f"slo-api listening on http://{bind}:{port} (chaos_every={api.chaos_every}, "
          f"chaos_delay_ms={api.chaos_delay_ms})", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
