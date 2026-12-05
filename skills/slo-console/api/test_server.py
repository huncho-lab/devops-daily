"""Tests for slo-api (GIVEN, don't edit). Run: python3 -m unittest discover -s api -v"""
import json
import os
import threading
import unittest
import urllib.error
import urllib.request
from http.server import ThreadingHTTPServer

from server import Api, decode_cursor, encode_cursor, make_handler

FIXTURES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "fixtures")


class ApiUnitTests(unittest.TestCase):
    def setUp(self):
        self.api = Api(FIXTURES)

    def get(self, path):
        status, headers, body = self.api.handle("GET", path)
        return status, headers, body

    def test_services(self):
        status, _, body = self.get("/api/services")
        self.assertEqual(status, 200)
        self.assertEqual([s["id"] for s in body["services"]], ["checkout", "catalog", "search"])

    def test_metrics_full_window(self):
        status, _, body = self.get("/api/metrics?service=checkout")
        self.assertEqual(status, 200)
        self.assertEqual(len(body["buckets"]), 72)
        self.assertEqual(body["buckets"][0]["ts"], "2026-12-01T12:00:00Z")
        self.assertEqual(body["buckets"][-1]["ts"], "2026-12-01T17:55:00Z")

    def test_metrics_from_to(self):
        _, _, body = self.get("/api/metrics?service=checkout&from=2026-12-01T17:00:00Z&to=2026-12-01T18:00:00Z")
        self.assertEqual(len(body["buckets"]), 12)

    def test_metrics_errors(self):
        self.assertEqual(self.get("/api/metrics")[0], 400)
        self.assertEqual(self.get("/api/metrics?service=nope")[0], 404)
        status, _, body = self.get("/api/metrics?service=checkout&from=2026-12-01 12:00")
        self.assertEqual(status, 400)
        self.assertTrue(body["error"].startswith("from:"))

    def test_catalog_has_one_gap(self):
        _, _, body = self.get("/api/metrics?service=catalog")
        gaps = [b for b in body["buckets"] if b["requests"] == 0]
        self.assertEqual(len(gaps), 1)
        self.assertIsNone(gaps[0]["p95_ms"])

    def test_deploys_pagination_follows_cursor(self):
        seen, cursor, pages = [], None, 0
        while True:
            q = "/api/deploys?service=checkout&limit=5" + (f"&cursor={cursor}" if cursor else "")
            status, _, body = self.get(q)
            self.assertEqual(status, 200)
            seen += body["deploys"]
            pages += 1
            cursor = body["next_cursor"]
            if cursor is None:
                break
        self.assertEqual(pages, 3)
        self.assertEqual(len(seen), 13)
        self.assertEqual(seen[0]["version"], "1.8.3")
        self.assertEqual(seen[-1]["version"], "1.6.0")

    def test_deploys_default_limit_and_all_services(self):
        _, _, body = self.get("/api/deploys")
        self.assertEqual(len(body["deploys"]), 10)
        self.assertIsNotNone(body["next_cursor"])

    def test_deploys_bad_input(self):
        for q in ("limit=0", "limit=51", "limit=abc", "cursor=%%%", "cursor=" + encode_cursor(999)):
            status, _, body = self.get("/api/deploys?" + q)
            self.assertEqual(status, 400, q)
        self.assertEqual(self.get("/api/deploys?service=nope")[0], 404)

    def test_cursor_roundtrip(self):
        self.assertEqual(decode_cursor(encode_cursor(20)), 20)

    def test_chaos_every_third_counted_request(self):
        api = Api(FIXTURES, chaos_every=3)
        codes = [api.handle("GET", "/api/services")[0] for _ in range(6)]
        self.assertEqual(codes, [200, 200, 503, 200, 200, 503])
        status, headers, _ = api.handle("GET", "/api/health")
        self.assertEqual(status, 200)
        self.assertEqual(api.handle("GET", "/api/services")[1].get("Retry-After"), None)
        status, headers, _ = api.handle("GET", "/api/services")
        self.assertEqual(status, 200)
        status, headers, body = api.handle("GET", "/api/services")
        self.assertEqual((status, headers["Retry-After"]), (503, "1"))

    def test_method_not_allowed_and_unknown_path(self):
        self.assertEqual(self.api.handle("POST", "/api/services")[0], 405)
        self.assertEqual(self.get("/api/nope")[0], 404)


class ApiHttpTest(unittest.TestCase):
    def test_over_http(self):
        httpd = ThreadingHTTPServer(("127.0.0.1", 0), make_handler(Api(FIXTURES)))
        t = threading.Thread(target=httpd.serve_forever, daemon=True)
        t.start()
        try:
            base = f"http://127.0.0.1:{httpd.server_address[1]}"
            with urllib.request.urlopen(base + "/api/health") as r:
                self.assertEqual(r.status, 200)
                self.assertEqual(r.headers["Cache-Control"], "no-store")
                self.assertEqual(json.load(r)["status"], "ok")
            with self.assertRaises(urllib.error.HTTPError) as ctx:
                urllib.request.urlopen(base + "/api/metrics")
            self.assertEqual(ctx.exception.code, 400)
        finally:
            httpd.shutdown()
            httpd.server_close()


if __name__ == "__main__":
    unittest.main()
