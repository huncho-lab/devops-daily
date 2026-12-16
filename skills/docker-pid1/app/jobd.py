#!/usr/bin/env python3
"""jobd: a tiny job runner for practising PID 1, signals and resource limits.

GIVEN FILE: don't edit (SHA256SUMS checks it). Python 3.12+ stdlib only.

Endpoints (all answers are JSON):
  GET  /healthz                 200 {"status": "ok"}, or 503 {"status": "draining"} after SIGTERM
  GET  /stats                   200 {"pid", "ppid", "uid", "version", "in_flight", "done", "held_mb", "zombies"}
                                "zombies" = processes in state Z visible in /proc (in a container: the container's)
  POST /jobs?seconds=S          202 {"id": n}. A job sleeps S seconds (0 < S <= 30), then appends
                                "<id> done <S>" to $DATA_DIR/jobs.log. 400 on a bad S, 503 while draining.
  POST /alloc?mb=N              200 {"held_mb": total}. Allocates N MiB (1..1024) and really touches it,
                                then keeps it until the process exits. Over a memory limit the kernel kills us.
  POST /burn?seconds=S          200 {"burned_s": S, "wall_s": x}. Busy loop on one core for S CPU-ish seconds
                                (0 < S <= 10), measured with time.process_time().
  POST /spawn?n=N&hold=H        200 {"spawned": N}. Starts N helper processes (1..200). Each helper forks a
                                grandchild and exits at once; the grandchild sleeps H seconds (0 <= H <= 30,
                                default 0.2) and exits. The grandchild is re-parented to PID 1, so whoever is
                                PID 1 must reap it, or it stays a zombie.
                                503 {"error": "spawn: failed after k: <reason>"} when a fork fails (e.g. pids limit).

Settings (environment): PORT (8080), DATA_DIR (/data), GRACE_SECONDS (8), APP_VERSION (dev).

Signals: on SIGTERM or SIGINT jobd drains: /healthz answers 503, new jobs get 503, it waits up to
GRACE_SECONDS for in-flight jobs, logs
  {"msg": "shutdown", "signal": "SIGTERM", "finished": k, "abandoned": m}
and exits 0 if m == 0, else 1. jobd installs these handlers itself, so it also works as PID 1.

Logs: one JSON object per line on stdout (msg "listening", "job started", "job done", "draining", "shutdown").
"""
import json
import os
import signal
import subprocess
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

PORT = int(os.environ.get("PORT", "8080"))
DATA_DIR = os.environ.get("DATA_DIR", "/data")
GRACE_SECONDS = float(os.environ.get("GRACE_SECONDS", "8"))
VERSION = os.environ.get("APP_VERSION", "dev")

# The helper started by /spawn: fork a grandchild that sleeps, and exit straight away.
HELPER = (
    "import os, sys, time\n"
    "hold = float(sys.argv[1])\n"
    "try:\n"
    "    pid = os.fork()\n"
    "except OSError:\n"
    "    os._exit(3)\n"
    "if pid == 0:\n"
    "    time.sleep(hold)\n"
    "    os._exit(0)\n"
    "os._exit(0)\n"
)

_lock = threading.Lock()
_state = {"next_id": 1, "in_flight": 0, "done": 0, "draining": False}
_held = []  # memory kept by /alloc
_stop = threading.Event()
_signal_name = []


def log(msg, **fields):
    line = {"ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "msg": msg}
    line.update(fields)
    sys.stdout.write(json.dumps(line, sort_keys=True) + "\n")
    sys.stdout.flush()


def count_zombies():
    n = 0
    for entry in os.listdir("/proc"):
        if not entry.isdigit():
            continue
        try:
            with open(f"/proc/{entry}/stat", encoding="utf-8", errors="replace") as fh:
                stat = fh.read()
        except OSError:
            continue
        # format: pid (comm) state ... ; comm may contain spaces and ')'
        state = stat[stat.rfind(")") + 2:].split(" ", 1)[0]
        if state == "Z":
            n += 1
    return n


def _number(qs, key, default=None):
    raw = qs.get(key, [None])[0]
    if raw is None:
        if default is None:
            raise ValueError(f"{key} is required")
        return default
    try:
        value = float(raw)
    except ValueError:
        raise ValueError(f"{key} must be a number") from None
    if value != value or value in (float("inf"), float("-inf")):
        raise ValueError(f"{key} must be a number")
    return value


def _run_job(job_id, seconds):
    time.sleep(seconds)
    with open(os.path.join(DATA_DIR, "jobs.log"), "a", encoding="utf-8") as fh:
        fh.write(f"{job_id} done {seconds:g}\n")
    with _lock:
        _state["in_flight"] -= 1
        _state["done"] += 1
    log("job done", id=job_id, seconds=seconds)


class Handler(BaseHTTPRequestHandler):
    server_version = "jobd"
    sys_version = ""

    def log_message(self, fmt, *args):  # quiet: we log JSON ourselves
        pass

    def _send(self, code, body):
        data = (json.dumps(body, sort_keys=True) + "\n").encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/healthz":
            if _state["draining"]:
                return self._send(503, {"status": "draining"})
            return self._send(200, {"status": "ok"})
        if path == "/stats":
            with _lock:
                body = {
                    "pid": os.getpid(),
                    "ppid": os.getppid(),
                    "uid": os.getuid(),
                    "version": VERSION,
                    "in_flight": _state["in_flight"],
                    "done": _state["done"],
                    "held_mb": len(_held),
                }
            body["zombies"] = count_zombies()
            return self._send(200, body)
        return self._send(404, {"error": "not found"})

    def do_POST(self):
        url = urlparse(self.path)
        qs = parse_qs(url.query)
        try:
            if url.path == "/jobs":
                return self._jobs(qs)
            if url.path == "/alloc":
                return self._alloc(qs)
            if url.path == "/burn":
                return self._burn(qs)
            if url.path == "/spawn":
                return self._spawn(qs)
        except ValueError as exc:
            return self._send(400, {"error": str(exc)})
        return self._send(404, {"error": "not found"})

    def _jobs(self, qs):
        seconds = _number(qs, "seconds")
        if not 0 < seconds <= 30:
            raise ValueError("seconds must be > 0 and <= 30")
        with _lock:
            if _state["draining"]:
                return self._send(503, {"error": "draining"})
            job_id = _state["next_id"]
            _state["next_id"] += 1
            _state["in_flight"] += 1
        threading.Thread(target=_run_job, args=(job_id, seconds), daemon=True).start()
        log("job started", id=job_id, seconds=seconds)
        return self._send(202, {"id": job_id})

    def _alloc(self, qs):
        mb = _number(qs, "mb")
        if mb != int(mb) or not 1 <= mb <= 1024:
            raise ValueError("mb must be an integer 1..1024")
        for _ in range(int(mb)):
            _held.append(bytearray(b"\x01") * (1024 * 1024))  # filled, so the pages are really used
        return self._send(200, {"held_mb": len(_held)})

    def _burn(self, qs):
        seconds = _number(qs, "seconds")
        if not 0 < seconds <= 10:
            raise ValueError("seconds must be > 0 and <= 10")
        start_cpu, start_wall = time.process_time(), time.monotonic()
        x = 0
        while time.process_time() - start_cpu < seconds:
            for i in range(10000):
                x ^= i
        wall = time.monotonic() - start_wall
        return self._send(200, {"burned_s": seconds, "wall_s": round(wall, 2)})

    def _spawn(self, qs):
        n = _number(qs, "n")
        hold = _number(qs, "hold", 0.2)
        if n != int(n) or not 1 <= n <= 200:
            raise ValueError("n must be an integer 1..200")
        if not 0 <= hold <= 30:
            raise ValueError("hold must be >= 0 and <= 30")
        spawned = 0
        for _ in range(int(n)):
            try:
                helper = subprocess.Popen([sys.executable, "-c", HELPER, str(hold)])
                code = helper.wait(timeout=10)
            except (OSError, subprocess.SubprocessError) as exc:
                return self._send(503, {"error": f"spawn: failed after {spawned}: {exc}"})
            if code != 0:
                return self._send(503, {"error": f"spawn: failed after {spawned}: helper could not fork"})
            spawned += 1
        return self._send(200, {"spawned": spawned})


def _on_signal(signum, _frame):
    if not _signal_name:
        _signal_name.append(signal.Signals(signum).name)
    _stop.set()


def main():
    os.makedirs(DATA_DIR, exist_ok=True)
    signal.signal(signal.SIGTERM, _on_signal)
    signal.signal(signal.SIGINT, _on_signal)
    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    server.daemon_threads = True
    threading.Thread(target=server.serve_forever, daemon=True).start()
    log("listening", port=PORT, pid=os.getpid(), version=VERSION, grace_seconds=GRACE_SECONDS)

    while not _stop.wait(0.5):
        pass

    with _lock:
        _state["draining"] = True
        started_in_flight = _state["in_flight"]
        done_before = _state["done"]
    log("draining", signal=_signal_name[0], in_flight=started_in_flight)
    deadline = time.monotonic() + GRACE_SECONDS
    while time.monotonic() < deadline:
        with _lock:
            if _state["in_flight"] == 0:
                break
        time.sleep(0.1)
    with _lock:
        finished = _state["done"] - done_before
        abandoned = _state["in_flight"]
    server.shutdown()
    log("shutdown", signal=_signal_name[0], finished=finished, abandoned=abandoned)
    sys.exit(0 if abandoned == 0 else 1)


if __name__ == "__main__":
    main()
