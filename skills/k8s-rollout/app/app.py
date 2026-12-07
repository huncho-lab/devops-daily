"""quotes: a tiny HTTP service used as the workload for the 2026-12-07 Kubernetes task.

GIVEN FILE, don't edit (its sha256 is checked by the review).

Stdlib only. Configuration comes from environment variables:

  PORT                   port to listen on (default 8080)
  APP_VERSION            reported by /version (baked in by the Dockerfile build arg)
  APP_ENV                reported by /version (dev / prod; comes from your ConfigMap)
  GREETING               returned by / (comes from your ConfigMap)
  STARTUP_DELAY_SECONDS  /readyz answers 503 for this long after start (default 3)
  FAIL_READINESS         "true" -> /readyz always 503 (the bad release, baked in at build time)

Endpoints (all JSON):
  GET /          200 {"greeting", "quote", "version", "pod"}
  GET /healthz   200 {"status": "ok"}                      liveness: the process is alive
  GET /readyz    200 {"ready": true} or 503 {"ready": false, "reason": ...}
  GET /version   200 {"version", "env", "pod", "uid"}
  anything else  404 {"error": "not found"}

Like many real apps, it does NOT drain on SIGTERM: Python's default SIGTERM
handling stops the process immediately. Making rollouts lossless is the
platform's job in this task (readiness, preStop, grace period, rollout strategy).
"""

import json
import os
import socket
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

QUOTES = [
    "Everything fails, all the time.",
    "Hope is not a strategy.",
    "If it hurts, do it more often.",
    "You build it, you run it.",
    "Automate the boring parts.",
]

STARTED_AT = time.monotonic()


def config(env=None):
    """Read configuration from a mapping (os.environ by default)."""
    env = os.environ if env is None else env
    try:
        delay = float(env.get("STARTUP_DELAY_SECONDS", "3"))
    except ValueError:
        delay = 3.0
    return {
        "port": int(env.get("PORT", "8080")),
        "version": env.get("APP_VERSION", "0.0.0-dev"),
        "env": env.get("APP_ENV", "unset"),
        "greeting": env.get("GREETING", "hello"),
        "startup_delay": max(delay, 0.0),
        "fail_readiness": env.get("FAIL_READINESS", "false").strip().lower() == "true",
    }


def readiness(cfg, uptime):
    """Return (status_code, body) for /readyz given the config and seconds since start."""
    if cfg["fail_readiness"]:
        return 503, {"ready": False, "reason": "FAIL_READINESS is set"}
    if uptime < cfg["startup_delay"]:
        return 503, {"ready": False, "reason": "warming up"}
    return 200, {"ready": True}


def route(path, cfg, uptime, pod, uid, counter):
    """Pure routing function: (status_code, body) for a GET path."""
    path = path.split("?", 1)[0]
    if path == "/healthz":
        return 200, {"status": "ok"}
    if path == "/readyz":
        return readiness(cfg, uptime)
    if path == "/version":
        return 200, {"version": cfg["version"], "env": cfg["env"], "pod": pod, "uid": uid}
    if path == "/":
        return 200, {
            "greeting": cfg["greeting"],
            "quote": QUOTES[counter % len(QUOTES)],
            "version": cfg["version"],
            "pod": pod,
        }
    return 404, {"error": "not found"}


class Handler(BaseHTTPRequestHandler):
    cfg = config()
    counter = 0
    server_version = "quotes"
    sys_version = ""

    def do_GET(self):  # noqa: N802 (stdlib naming)
        Handler.counter += 1
        status, body = route(
            self.path,
            self.cfg,
            time.monotonic() - STARTED_AT,
            socket.gethostname(),
            os.getuid(),
            Handler.counter,
        )
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, fmt, *args):
        sys.stdout.write("%s %s\n" % (self.address_string(), fmt % args))
        sys.stdout.flush()


def main():
    cfg = config()
    Handler.cfg = cfg
    server = ThreadingHTTPServer(("0.0.0.0", cfg["port"]), Handler)
    print(f"quotes {cfg['version']} ({cfg['env']}) listening on :{cfg['port']}", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
