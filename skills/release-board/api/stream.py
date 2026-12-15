#!/usr/bin/env python3
"""release-stream: a tiny Server-Sent Events (SSE) feed of release events (given, don't edit).

Replays fixtures/events.jsonl as an SSE stream, the way a deploy bot or an
Alertmanager bridge would push events to a dashboard. Python stdlib only.

Endpoints
  GET /api/health   -> 200 {"ok": true, "events": <n>}
  GET /api/events   -> 200 text/event-stream

Stream format (https://html.spec.whatwg.org/multipage/server-sent-events.html)
  retry: <RETRY_MS>                 first frame of every connection
  id: <n>                           n = line number of the event in events.jsonl (1-based)
  data: <the line, exactly as in the file, valid or not>
  (blank line)
  ...
  event: end                        after the last line
  data: {"last_id": <n>}
  then ": keepalive" comments every 15 s until the client disconnects.

Resuming: a request with header Last-Event-ID: <k> (browsers send it by
themselves when an EventSource reconnects) continues after k, BUT first
re-sends REPLAY_OVERLAP events the client already has (ids k-REPLAY_OVERLAP+1..k).
That is at-least-once delivery: the client must drop duplicates by id.
Last-Event-ID that is not an integer 0..n -> 400.

Settings (environment variables)
  PORT              8787
  HOST              127.0.0.1 (use 0.0.0.0 inside a container)
  EVENTS_FILE       ../fixtures/events.jsonl relative to this file
  DELAY_MS          20     pause before each event (0 = as fast as possible)
  CHAOS_DROP_EVERY  0      if > 0: close the connection after this many events
                           on that connection (the client must reconnect + resume)
  REPLAY_OVERLAP    2      see "Resuming"
  RETRY_MS          500    reconnect delay advertised to the client

Every request is logged to stderr as one JSON line.
"""
import json
import os
import sys
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))


def env_int(name, default):
    raw = os.environ.get(name, str(default))
    try:
        value = int(raw)
    except ValueError:
        sys.exit(f"stream: error: {name} must be an integer, got {raw!r}")
    if value < 0:
        sys.exit(f"stream: error: {name} must be >= 0, got {value}")
    return value


def load_events(path):
    with open(path, encoding="utf-8") as f:
        return [line.rstrip("\n") for line in f if line.strip()]


class Config:
    def __init__(self):
        self.port = env_int("PORT", 8787)
        self.host = os.environ.get("HOST", "127.0.0.1")
        self.events_file = os.environ.get(
            "EVENTS_FILE", os.path.join(HERE, "..", "fixtures", "events.jsonl"))
        self.delay_ms = env_int("DELAY_MS", 20)
        self.chaos_drop_every = env_int("CHAOS_DROP_EVERY", 0)
        self.replay_overlap = env_int("REPLAY_OVERLAP", 2)
        self.retry_ms = env_int("RETRY_MS", 500)
        self.keepalive_s = 15.0
        self.events = load_events(self.events_file)


def make_handler(cfg):
    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"
        server_version = "release-stream/1.0"

        def log_message(self, fmt, *args):  # replaced by log()
            pass

        def log(self, status, **extra):
            rec = {"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                   "method": self.command, "path": self.path, "status": status}
            rec.update(extra)
            print(json.dumps(rec), file=sys.stderr, flush=True)

        def send_json(self, status, body):
            data = json.dumps(body).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(data)
            self.log(status)

        def do_GET(self):
            path = self.path.split("?", 1)[0]
            if path == "/api/health":
                return self.send_json(200, {"ok": True, "events": len(cfg.events)})
            if path == "/api/events":
                return self.stream()
            return self.send_json(404, {"error": "not found"})

        def stream(self):
            n = len(cfg.events)
            raw = self.headers.get("Last-Event-ID")
            last = 0
            if raw is not None and raw.strip() != "":
                try:
                    last = int(raw.strip())
                except ValueError:
                    return self.send_json(400, {"error": "Last-Event-ID must be an integer"})
                if last < 0 or last > n:
                    return self.send_json(400, {"error": f"Last-Event-ID must be 0..{n}"})
            start = max(0, last - cfg.replay_overlap) if last > 0 else 0

            self.send_response(200)
            self.send_header("Content-Type", "text/event-stream")
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Accel-Buffering", "no")
            self.send_header("Connection", "close")
            self.end_headers()
            self.close_connection = True
            sent = 0
            try:
                self.wfile.write(f"retry: {cfg.retry_ms}\n\n".encode())
                self.wfile.flush()
                for idx in range(start, n):
                    if cfg.chaos_drop_every and sent >= cfg.chaos_drop_every:
                        self.log(200, last_event_id=last, sent=sent, dropped=True)
                        return
                    if cfg.delay_ms:
                        time.sleep(cfg.delay_ms / 1000)
                    self.wfile.write(f"id: {idx + 1}\ndata: {cfg.events[idx]}\n\n".encode())
                    self.wfile.flush()
                    sent += 1
                self.wfile.write(f"event: end\ndata: {json.dumps({'last_id': n})}\n\n".encode())
                self.wfile.flush()
                self.log(200, last_event_id=last, sent=sent, dropped=False)
                while True:
                    time.sleep(cfg.keepalive_s)
                    self.wfile.write(b": keepalive\n\n")
                    self.wfile.flush()
            except (BrokenPipeError, ConnectionResetError):
                return

    return Handler


def make_server(cfg):
    srv = ThreadingHTTPServer((cfg.host, cfg.port), make_handler(cfg))
    srv.daemon_threads = True
    return srv


def main():
    cfg = Config()
    srv = make_server(cfg)
    print(f"stream: serving {len(cfg.events)} events on http://{cfg.host}:{srv.server_port} "
          f"(delay {cfg.delay_ms} ms, drop every {cfg.chaos_drop_every or 'never'}, "
          f"overlap {cfg.replay_overlap})", file=sys.stderr, flush=True)
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        pass


if __name__ == "__main__":
    main()
