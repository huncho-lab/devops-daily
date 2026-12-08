"""Given tests for app.py (GIVEN FILE, DON'T EDIT). Run: cd app && python3 -m unittest -v

They need your instrumentation.py next to app.py (criterion 3). The exact
metrics format is tested by YOUR tests in tests/test_instrumentation.py.
"""

import json
import threading
import unittest
import urllib.error
import urllib.request

import app


class AppTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        app.CHAOS_ENABLED = True
        cls.server = app.make_server(0)
        cls.base = f"http://127.0.0.1:{cls.server.server_address[1]}"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def setUp(self):
        app.STATE.set_chaos(0.0, 0)

    def req(self, method, path, body=None):
        data = json.dumps(body).encode() if body is not None else None
        r = urllib.request.Request(self.base + path, data=data, method=method)
        if data is not None:
            r.add_header("Content-Type", "application/json")
        try:
            with urllib.request.urlopen(r, timeout=5) as resp:
                return resp.status, resp.headers, resp.read().decode()
        except urllib.error.HTTPError as e:
            return e.code, e.headers, e.read().decode()

    def test_01_healthz(self):
        status, _, body = self.req("GET", "/healthz")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["status"], "ok")

    def test_02_create_and_get_order(self):
        status, _, body = self.req("POST", "/api/orders", {"item": "tractor-filter", "qty": 2})
        self.assertEqual(status, 201)
        oid = json.loads(body)["id"]
        status, _, body = self.req("GET", f"/api/orders/{oid}")
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(body)["item"], "tractor-filter")

    def test_03_validation(self):
        for bad in ({"item": "", "qty": 1}, {"item": "x", "qty": 0}, {"item": "x", "qty": True}, {"item": "x"}, [1]):
            status, _, _ = self.req("POST", "/api/orders", bad)
            self.assertEqual(status, 400, bad)
        self.assertEqual(self.req("GET", "/api/orders/999999")[0], 404)
        self.assertEqual(self.req("GET", "/nope")[0], 404)

    def test_04_chaos_exact_error_share(self):
        status, _, _ = self.req("POST", "/admin/chaos", {"error_rate": 0.25, "latency_ms": 0})
        self.assertEqual(status, 200)
        codes = [self.req("GET", "/api/orders")[0] for _ in range(8)]
        self.assertEqual(codes.count(500), 2)
        self.assertEqual(self.req("GET", "/healthz")[0], 200)  # chaos never touches /healthz
        self.assertEqual(self.req("POST", "/admin/chaos", {"error_rate": 2})[0], 400)

    def test_05_metrics_endpoint(self):
        self.req("GET", "/api/orders")
        status, headers, body = self.req("GET", "/metrics")
        self.assertEqual(status, 200)
        self.assertTrue(headers["Content-Type"].startswith("text/plain"))
        self.assertIn('http_requests_total{method="GET",route="/api/orders",status="200"}', body)
        self.assertIn("# TYPE http_request_duration_seconds histogram", body)
        self.assertNotIn('route="/metrics"', body)  # scrapes are not counted
        self.assertTrue(body.endswith("\n"))

    def test_06_route_label_is_bounded(self):
        self.req("GET", "/api/orders/424242")
        self.req("GET", "/api/orders/434343")
        self.req("GET", "/random/thing")
        body = self.req("GET", "/metrics")[2]
        self.assertIn('route="/api/orders/{id}"', body)
        self.assertNotIn("424242", body)
        self.assertIn('route="other"', body)

    def test_07_chaos_disabled_is_404(self):
        app.CHAOS_ENABLED = False
        try:
            self.assertEqual(self.req("GET", "/admin/chaos")[0], 404)
        finally:
            app.CHAOS_ENABLED = True


if __name__ == "__main__":
    unittest.main()
