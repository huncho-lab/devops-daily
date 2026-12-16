"""Tests for jobd (GIVEN, don't edit). Run from skills/docker-pid1: python3 -m unittest discover -s app -v"""
import json
import os
import signal
import socket
import subprocess
import sys
import tempfile
import time
import unittest
import urllib.error
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
JOBD = os.path.join(HERE, "jobd.py")


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class JobdProcess:
    def __init__(self, grace="2"):
        self.tmp = tempfile.TemporaryDirectory()
        self.port = free_port()
        env = dict(os.environ, PORT=str(self.port), DATA_DIR=self.tmp.name, GRACE_SECONDS=grace, APP_VERSION="t")
        self.proc = subprocess.Popen([sys.executable, JOBD], env=env, stdout=subprocess.PIPE, text=True)
        deadline = time.monotonic() + 10
        while time.monotonic() < deadline:
            try:
                self.call("GET", "/healthz")
                return
            except OSError:
                time.sleep(0.05)
        raise RuntimeError("jobd did not start")

    def call(self, method, path):
        req = urllib.request.Request(f"http://127.0.0.1:{self.port}{path}", method=method)
        try:
            with urllib.request.urlopen(req, timeout=10) as resp:
                return resp.status, json.loads(resp.read())
        except urllib.error.HTTPError as err:
            return err.code, json.loads(err.read())

    def stop(self, sig=signal.SIGTERM):
        self.proc.send_signal(sig)
        out, _ = self.proc.communicate(timeout=20)
        return self.proc.returncode, [json.loads(line) for line in out.splitlines() if line.strip()]

    def joblog(self):
        path = os.path.join(self.tmp.name, "jobs.log")
        if not os.path.exists(path):
            return []
        with open(path, encoding="utf-8") as fh:
            return fh.read().splitlines()

    def close(self):
        if self.proc.poll() is None:
            self.proc.kill()
            self.proc.communicate()
        if self.proc.stdout:
            self.proc.stdout.close()
        self.tmp.cleanup()


class JobdTest(unittest.TestCase):
    def setUp(self):
        self.j = JobdProcess()

    def tearDown(self):
        self.j.close()

    def test_healthz_and_stats(self):
        self.assertEqual(self.j.call("GET", "/healthz"), (200, {"status": "ok"}))
        code, stats = self.j.call("GET", "/stats")
        self.assertEqual(code, 200)
        self.assertEqual(
            set(stats), {"pid", "ppid", "uid", "version", "in_flight", "done", "held_mb", "zombies"}
        )
        self.assertEqual(stats["version"], "t")

    def test_job_is_written_to_the_log(self):
        self.assertEqual(self.j.call("POST", "/jobs?seconds=0.2"), (202, {"id": 1}))
        time.sleep(0.6)
        self.assertEqual(self.j.joblog(), ["1 done 0.2"])
        self.assertEqual(self.j.call("GET", "/stats")[1]["done"], 1)

    def test_bad_requests(self):
        for path in ("/jobs", "/jobs?seconds=0", "/jobs?seconds=31", "/jobs?seconds=x",
                     "/alloc?mb=0", "/alloc?mb=1.5", "/burn?seconds=11", "/spawn?n=0", "/spawn?n=2&hold=-1"):
            self.assertEqual(self.j.call("POST", path)[0], 400, path)
        self.assertEqual(self.j.call("GET", "/nope")[0], 404)

    def test_sigterm_finishes_in_flight_job(self):
        self.j.call("POST", "/jobs?seconds=1")
        code, lines = self.j.stop()
        self.assertEqual(code, 0)
        self.assertEqual(lines[-1]["msg"], "shutdown")
        self.assertEqual((lines[-1]["finished"], lines[-1]["abandoned"], lines[-1]["signal"]), (1, 0, "SIGTERM"))
        self.assertEqual(self.j.joblog(), ["1 done 1"])

    def test_sigterm_abandons_job_longer_than_grace(self):
        self.j.call("POST", "/jobs?seconds=10")
        start = time.monotonic()
        code, lines = self.j.stop()
        self.assertLess(time.monotonic() - start, 5)
        self.assertEqual(code, 1)
        self.assertEqual((lines[-1]["finished"], lines[-1]["abandoned"]), (0, 1))
        self.assertEqual(self.j.joblog(), [])

    def test_draining_refuses_new_work(self):
        self.j.call("POST", "/jobs?seconds=1.5")
        self.j.proc.send_signal(signal.SIGTERM)
        time.sleep(0.8)
        self.assertEqual(self.j.call("GET", "/healthz"), (503, {"status": "draining"}))
        self.assertEqual(self.j.call("POST", "/jobs?seconds=1")[0], 503)
        out, _ = self.j.proc.communicate(timeout=10)
        self.assertEqual(self.j.proc.returncode, 0)

    def test_sigint_is_handled_too(self):
        code, lines = self.j.stop(signal.SIGINT)
        self.assertEqual(code, 0)
        self.assertEqual(lines[-1]["signal"], "SIGINT")

    def test_alloc_burn_spawn(self):
        self.assertEqual(self.j.call("POST", "/alloc?mb=2"), (200, {"held_mb": 2}))
        code, body = self.j.call("POST", "/burn?seconds=0.2")
        self.assertEqual((code, body["burned_s"]), (200, 0.2))
        self.assertEqual(self.j.call("POST", "/spawn?n=2&hold=0"), (200, {"spawned": 2}))


if __name__ == "__main__":
    unittest.main()
