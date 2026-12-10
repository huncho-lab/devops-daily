"""fleetweb: the tiny web service you deploy today. GIVEN, don't edit.

python app.py --port 8090 --log C:/fleetweb/app.log
Reads release.json next to this file: {"version": "1.0.0", "mode": "ok"}
"""
import argparse
import json
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

RELEASE = json.loads((Path(__file__).resolve().parent / "release.json").read_text(encoding="utf-8"))


class Server(ThreadingHTTPServer):
    # On Windows SO_REUSEADDR would let two processes share one port and hide bugs.
    allow_reuse_address = os.name != "nt"


class Handler(BaseHTTPRequestHandler):
    log_path = None

    def do_GET(self):
        if self.path == "/healthz":
            ok = RELEASE["mode"] != "unhealthy"
            self.reply(200 if ok else 503, {"status": "ok" if ok else "database unreachable"})
        elif self.path == "/version":
            self.reply(200, {"version": RELEASE["version"], "pid": os.getpid()})
        else:
            self.reply(404, {"error": "not found"})

    def reply(self, status, body):
        data = json.dumps(body).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, fmt, *args):
        write_log(self.log_path, fmt % args)


def write_log(path, line):
    with open(path, "a", encoding="utf-8") as f:
        f.write(f"{RELEASE['version']} pid={os.getpid()} {line}\n")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--port", type=int, required=True)
    parser.add_argument("--log", required=True)
    args = parser.parse_args()
    if RELEASE["mode"] == "crash":
        write_log(args.log, "FATAL: missing setting FLEET_DB")
        sys.exit(3)
    Handler.log_path = args.log
    server = Server(("127.0.0.1", args.port), Handler)
    write_log(args.log, f"listening on 127.0.0.1:{args.port}")
    server.serve_forever()


if __name__ == "__main__":
    main()
