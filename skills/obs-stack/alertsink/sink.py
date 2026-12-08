"""alertsink: records Alertmanager webhook notifications so CI can assert on them.

GIVEN FILE, DON'T EDIT (criterion 14 checks its sha256).

Point an Alertmanager webhook receiver at  http://alertsink:9095/hook/<receiver-name>
(the last path segment is recorded as "receiver", so use the receiver's own name).

Endpoints
  POST   /hook/<receiver>   Alertmanager webhook payload (version "4"); 200 {"recorded": n}
  GET    /alerts            {"count": n, "alerts": [...]}, oldest first
                            optional filters: ?alertname=X&status=firing|resolved&receiver=Y
  DELETE /alerts            clears the list; 200 {"cleared": n}
  GET    /healthz           200 {"status": "ok"}

Each recorded alert: {"receiver", "status", "alertname", "severity", "service",
"labels", "annotations", "startsAt", "endsAt", "received_at" (UTC ISO, ms)}.
Every recorded alert is also printed as one JSON line to stdout (docker logs).
Environment: PORT (9095).
"""

import json
import os
import sys
import threading
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

LOCK = threading.Lock()
ALERTS = []


def record(receiver, payload):
    now = datetime.now(timezone.utc).isoformat(timespec="milliseconds").replace("+00:00", "Z")
    rows = []
    for a in payload.get("alerts", []):
        labels = a.get("labels", {})
        rows.append(
            {
                "receiver": receiver,
                "status": a.get("status", ""),
                "alertname": labels.get("alertname", ""),
                "severity": labels.get("severity", ""),
                "service": labels.get("service", ""),
                "labels": labels,
                "annotations": a.get("annotations", {}),
                "startsAt": a.get("startsAt", ""),
                "endsAt": a.get("endsAt", ""),
                "received_at": now,
            }
        )
    with LOCK:
        ALERTS.extend(rows)
    for r in rows:
        print(json.dumps(r, sort_keys=True), flush=True)
    return len(rows)


class Handler(BaseHTTPRequestHandler):
    server_version = "alertsink"
    sys_version = ""

    def log_message(self, fmt, *args):
        pass

    def _send(self, status, obj):
        data = json.dumps(obj).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urlsplit(self.path)
        if url.path == "/healthz":
            return self._send(200, {"status": "ok"})
        if url.path == "/alerts":
            q = {k: v[0] for k, v in parse_qs(url.query).items()}
            with LOCK:
                rows = [
                    r for r in ALERTS
                    if all(r.get(k) == q[k] for k in ("alertname", "status", "receiver") if k in q)
                ]
            return self._send(200, {"count": len(rows), "alerts": rows})
        return self._send(404, {"error": "not found"})

    def do_POST(self):
        url = urlsplit(self.path)
        parts = url.path.strip("/").split("/")
        if len(parts) != 2 or parts[0] != "hook" or not parts[1]:
            return self._send(404, {"error": "use POST /hook/<receiver>"})
        length = int(self.headers.get("Content-Length") or 0)
        try:
            payload = json.loads(self.rfile.read(length).decode() or "null")
        except (ValueError, UnicodeDecodeError):
            payload = None
        if not isinstance(payload, dict) or not isinstance(payload.get("alerts"), list):
            return self._send(400, {"error": "expected an Alertmanager webhook payload"})
        return self._send(200, {"recorded": record(parts[1], payload)})

    def do_DELETE(self):
        if urlsplit(self.path).path != "/alerts":
            return self._send(404, {"error": "not found"})
        with LOCK:
            n = len(ALERTS)
            ALERTS.clear()
        return self._send(200, {"cleared": n})


def make_server(port):
    return ThreadingHTTPServer(("0.0.0.0", port), Handler)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "9095"))
    if len(sys.argv) > 1 and sys.argv[1] == "-healthcheck":
        import urllib.request

        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{port}/healthz", timeout=2) as r:
                raise SystemExit(0 if r.status == 200 else 1)
        except OSError:
            raise SystemExit(1)
    print(f"alertsink listening on :{port}", flush=True)
    make_server(port).serve_forever()
