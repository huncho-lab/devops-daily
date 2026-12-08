"""Given tests for sink.py (GIVEN FILE, DON'T EDIT). Run: cd alertsink && python3 -m unittest -v"""

import json
import threading
import unittest
import urllib.error
import urllib.request

import sink

PAYLOAD = {
    "version": "4",
    "status": "firing",
    "receiver": "page",
    "alerts": [
        {
            "status": "firing",
            "labels": {"alertname": "OrdersHighErrorRate", "severity": "page", "service": "orders"},
            "annotations": {"summary": "x"},
            "startsAt": "2026-12-08T10:00:00Z",
            "endsAt": "0001-01-01T00:00:00Z",
        }
    ],
}


class SinkTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.server = sink.make_server(0)
        cls.base = f"http://127.0.0.1:{cls.server.server_address[1]}"
        threading.Thread(target=cls.server.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.server.shutdown()
        cls.server.server_close()

    def req(self, method, path, body=None):
        data = json.dumps(body).encode() if body is not None else None
        r = urllib.request.Request(self.base + path, data=data, method=method)
        try:
            with urllib.request.urlopen(r, timeout=5) as resp:
                return resp.status, json.loads(resp.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read())

    def setUp(self):
        self.req("DELETE", "/alerts")

    def test_record_and_filter(self):
        self.assertEqual(self.req("POST", "/hook/page", PAYLOAD), (200, {"recorded": 1}))
        resolved = json.loads(json.dumps(PAYLOAD))
        resolved["alerts"][0]["status"] = "resolved"
        self.req("POST", "/hook/page", resolved)
        status, body = self.req("GET", "/alerts?alertname=OrdersHighErrorRate&status=firing")
        self.assertEqual(status, 200)
        self.assertEqual(body["count"], 1)
        row = body["alerts"][0]
        self.assertEqual((row["receiver"], row["severity"], row["service"]), ("page", "page", "orders"))
        self.assertTrue(row["received_at"].endswith("Z"))
        self.assertEqual(self.req("GET", "/alerts?receiver=ticket")[1]["count"], 0)

    def test_bad_requests(self):
        self.assertEqual(self.req("POST", "/hook/page", [1])[0], 400)
        self.assertEqual(self.req("POST", "/hook", PAYLOAD)[0], 404)
        self.assertEqual(self.req("GET", "/healthz"), (200, {"status": "ok"}))

    def test_clear(self):
        self.req("POST", "/hook/ticket", PAYLOAD)
        self.assertEqual(self.req("DELETE", "/alerts"), (200, {"cleared": 1}))
        self.assertEqual(self.req("GET", "/alerts")[1]["count"], 0)


if __name__ == "__main__":
    unittest.main()
