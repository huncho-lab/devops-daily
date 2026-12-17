"""Tests for the given probe app (given, don't edit). Run from skills/k8s-guardrails:
    python3 -m unittest discover -s app -v
"""

import json
import socket
import threading
import unittest
import urllib.error
import urllib.request
from unittest import mock

import probe


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


class CheckTests(unittest.TestCase):
    def test_open(self):
        listener = socket.socket()
        listener.bind(("127.0.0.1", 0))
        listener.listen(1)
        try:
            self.assertEqual(probe.check("127.0.0.1", listener.getsockname()[1], 1), "open")
        finally:
            listener.close()

    def test_refused(self):
        self.assertEqual(probe.check("127.0.0.1", free_port(), 1), "refused")

    def test_dns_fail(self):
        self.assertEqual(probe.check("no-such-host.invalid", 80, 1), "dns-fail")

    def test_blocked_and_error(self):
        with mock.patch("probe.socket.create_connection", side_effect=TimeoutError):
            self.assertEqual(probe.check("10.0.0.1", 80, 0.1), "blocked")
        with mock.patch("probe.socket.create_connection", side_effect=OSError(101, "unreachable")):
            self.assertEqual(probe.check("10.0.0.1", 80, 0.1), "error")


class HttpTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = probe.make_server(0)
        cls.base = f"http://127.0.0.1:{cls.server.server_address[1]}"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def get(self, path):
        try:
            with urllib.request.urlopen(self.base + path, timeout=5) as r:
                return r.status, r.read().decode()
        except urllib.error.HTTPError as e:
            return e.code, e.read().decode()

    def test_healthz_whoami_404(self):
        self.assertEqual(self.get("/healthz"), (200, "ok"))
        status, body = self.get("/whoami")
        self.assertEqual(status, 200)
        self.assertEqual(set(json.loads(body)), {"app", "namespace", "uid", "token_mounted"})
        self.assertEqual(self.get("/nope")[0], 404)

    def test_probe_endpoint(self):
        port = self.server.server_address[1]
        status, body = self.get(f"/probe?host=127.0.0.1&port={port}&timeout=1")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["result"], "open")
        self.assertEqual(json.loads(body)["target"], f"127.0.0.1:{port}")
        for bad in ("/probe?port=80", "/probe?host=x&port=0", "/probe?host=x&port=70000",
                    "/probe?host=x&port=abc", "/probe?host=x&port=80&timeout=11"):
            self.assertEqual(self.get(bad)[0], 400, bad)

    def test_cli(self):
        with mock.patch("builtins.print") as p:
            self.assertEqual(probe.main(["check", "127.0.0.1", str(free_port()), "1"]), 0)
        p.assert_called_with("refused")
        with mock.patch("builtins.print"):
            self.assertEqual(probe.main(["check", "x", "0"]), 2)
            self.assertEqual(probe.main(["nope"]), 2)


if __name__ == "__main__":
    unittest.main()
