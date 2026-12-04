"""Unit tests for statusd (GIVEN, don't edit). Run: python3 -m unittest -v test_app.py"""

import json
import os
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

import app


class StatusdTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        root = Path(self.tmp.name)
        self.data = root / "shared"
        self.data.mkdir()
        self.release = root / "release"
        self.release.mkdir()
        self.server = app.create_server("127.0.0.1", 0, self.data, self.release)
        self.port = self.server.server_address[1]
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.tmp.cleanup()

    def call(self, path, method="GET"):
        req = urllib.request.Request(f"http://127.0.0.1:{self.port}{path}", method=method)
        try:
            with urllib.request.urlopen(req, timeout=5) as resp:
                return resp.status, json.loads(resp.read())
        except urllib.error.HTTPError as err:
            return err.code, json.loads(err.read())

    def test_healthz_ok(self):
        self.assertEqual(self.call("/healthz"), (200, {"status": "ok"}))

    def test_healthz_degraded_without_data_dir(self):
        os.rmdir(self.data)
        code, body = self.call("/healthz")
        self.assertEqual(code, 503)
        self.assertEqual(body["status"], "degraded")

    def test_version_unknown_without_file(self):
        code, body = self.call("/version")
        self.assertEqual(code, 200)
        self.assertEqual(body["version"], "unknown")
        self.assertEqual(body["release_dir"], str(self.release))
        self.assertEqual(body["uid"], os.getuid())

    def test_version_from_file(self):
        (self.release / "VERSION").write_text("1.1.0\n")
        self.assertEqual(self.call("/version")[1]["version"], "1.1.0")

    def test_hits_increment_and_persist(self):
        self.assertEqual(self.call("/hits"), (200, {"hits": 0}))
        self.assertEqual(self.call("/hit", "POST"), (200, {"hits": 1}))
        self.assertEqual(self.call("/hit", "POST"), (200, {"hits": 2}))
        self.assertEqual((self.data / "hits.txt").read_text().strip(), "2")

    def test_unknown_route_404(self):
        self.assertEqual(self.call("/nope"), (404, {"error": "not found"}))


if __name__ == "__main__":
    unittest.main()
