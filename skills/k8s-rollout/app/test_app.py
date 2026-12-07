"""Unit tests for app.py. GIVEN FILE, don't edit. Run: python3 -m unittest -v (inside app/)."""

import unittest

import app


class ConfigTests(unittest.TestCase):
    def test_defaults(self):
        cfg = app.config({})
        self.assertEqual(cfg["port"], 8080)
        self.assertEqual(cfg["version"], "0.0.0-dev")
        self.assertEqual(cfg["env"], "unset")
        self.assertEqual(cfg["startup_delay"], 3.0)
        self.assertFalse(cfg["fail_readiness"])

    def test_env_values(self):
        cfg = app.config({"PORT": "9090", "APP_VERSION": "1.1.0", "APP_ENV": "prod",
                          "GREETING": "hi", "STARTUP_DELAY_SECONDS": "0",
                          "FAIL_READINESS": "TRUE"})
        self.assertEqual(cfg["port"], 9090)
        self.assertEqual(cfg["version"], "1.1.0")
        self.assertEqual(cfg["env"], "prod")
        self.assertEqual(cfg["greeting"], "hi")
        self.assertEqual(cfg["startup_delay"], 0.0)
        self.assertTrue(cfg["fail_readiness"])

    def test_bad_delay_falls_back(self):
        self.assertEqual(app.config({"STARTUP_DELAY_SECONDS": "soon"})["startup_delay"], 3.0)
        self.assertEqual(app.config({"STARTUP_DELAY_SECONDS": "-5"})["startup_delay"], 0.0)


class ReadinessTests(unittest.TestCase):
    def test_warming_up(self):
        status, body = app.readiness(app.config({}), 1.0)
        self.assertEqual(status, 503)
        self.assertEqual(body["reason"], "warming up")

    def test_ready_after_delay(self):
        self.assertEqual(app.readiness(app.config({}), 3.5), (200, {"ready": True}))

    def test_fail_readiness_always_503(self):
        cfg = app.config({"FAIL_READINESS": "true"})
        self.assertEqual(app.readiness(cfg, 9999)[0], 503)


class RouteTests(unittest.TestCase):
    def setUp(self):
        self.cfg = app.config({"APP_VERSION": "1.0.0", "APP_ENV": "dev", "GREETING": "servus"})

    def test_healthz_always_ok(self):
        cfg = app.config({"FAIL_READINESS": "true"})
        self.assertEqual(app.route("/healthz", cfg, 0, "p", 10001, 0), (200, {"status": "ok"}))

    def test_version(self):
        status, body = app.route("/version?x=1", self.cfg, 10, "quotes-abc", 10001, 0)
        self.assertEqual(status, 200)
        self.assertEqual(body, {"version": "1.0.0", "env": "dev", "pod": "quotes-abc", "uid": 10001})

    def test_root(self):
        status, body = app.route("/", self.cfg, 10, "p", 10001, 1)
        self.assertEqual(status, 200)
        self.assertEqual(body["greeting"], "servus")
        self.assertEqual(body["quote"], app.QUOTES[1])

    def test_not_found(self):
        self.assertEqual(app.route("/admin", self.cfg, 10, "p", 0, 0)[0], 404)


if __name__ == "__main__":
    unittest.main()
