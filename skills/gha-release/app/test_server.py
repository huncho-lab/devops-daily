"""Unit tests for server.py. GIVEN FILE, don't edit (criterion 14 checks its sha256).

Run from skills/gha-release/app/:  python3 -m unittest -v test_server.py
Your pipeline runs these before it builds the image (criterion 1).
"""

import json
import os
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer
from unittest import mock

import server


class RouteTests(unittest.TestCase):
    def test_root_lists_routes(self):
        status, body = server.route("/")
        self.assertEqual(status, 200)
        self.assertEqual(body["service"], "release-demo")
        self.assertEqual(body["routes"], ["/", "/healthz", "/version"])

    def test_healthz(self):
        self.assertEqual(server.route("/healthz"), (200, {"status": "ok"}))

    def test_query_string_ignored(self):
        self.assertEqual(server.route("/healthz?probe=1")[0], 200)

    def test_unknown_path_404(self):
        self.assertEqual(server.route("/nope"), (404, {"error": "not found"}))

    def test_version_defaults(self):
        with mock.patch.dict(os.environ, {}, clear=True):
            body = server.version_info()
        self.assertEqual(body["version"], "dev")
        self.assertEqual(body["git_sha"], "unknown")

    def test_version_from_env(self):
        with mock.patch.dict(os.environ, {"APP_VERSION": "1.2.3", "GIT_SHA": "abc123"}):
            status, body = server.route("/version")
        self.assertEqual(status, 200)
        self.assertEqual(body["version"], "1.2.3")
        self.assertEqual(body["git_sha"], "abc123")


class HttpTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.httpd = ThreadingHTTPServer(("127.0.0.1", 0), server.Handler)
        cls.base = f"http://127.0.0.1:{cls.httpd.server_address[1]}"
        cls.thread = threading.Thread(target=cls.httpd.serve_forever, daemon=True)
        cls.thread.start()

    @classmethod
    def tearDownClass(cls):
        cls.httpd.shutdown()
        cls.httpd.server_close()

    def get(self, path):
        try:
            with urllib.request.urlopen(self.base + path, timeout=5) as resp:
                return resp.status, resp.headers["Content-Type"], json.loads(resp.read())
        except urllib.error.HTTPError as err:
            return err.code, err.headers["Content-Type"], json.loads(err.read())

    def test_http_healthz(self):
        self.assertEqual(self.get("/healthz"), (200, "application/json", {"status": "ok"}))

    def test_http_404_is_json(self):
        status, ctype, body = self.get("/missing")
        self.assertEqual((status, ctype, body), (404, "application/json", {"error": "not found"}))


if __name__ == "__main__":
    unittest.main()
