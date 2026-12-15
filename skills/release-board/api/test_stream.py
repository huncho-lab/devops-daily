"""Tests for the given release-stream server (given, don't edit).

Run from skills/release-board/:  python3 -m unittest discover -s api -v
"""
import http.client
import json
import os
import threading
import unittest

import stream


def make(drop=0, overlap=2):
    os.environ.update({"PORT": "0", "DELAY_MS": "0", "CHAOS_DROP_EVERY": str(drop),
                       "REPLAY_OVERLAP": str(overlap), "RETRY_MS": "500"})
    cfg = stream.Config()
    cfg.keepalive_s = 0.05
    srv = stream.make_server(cfg)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return cfg, srv


def read_frames(port, last_event_id=None, stop_on_end=True, max_frames=1000):
    """Return (status, frames). A frame is a dict of its SSE fields."""
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
    headers = {} if last_event_id is None else {"Last-Event-ID": str(last_event_id)}
    conn.request("GET", "/api/events", headers=headers)
    resp = conn.getresponse()
    if resp.status != 200:
        body = resp.read()
        conn.close()
        return resp.status, json.loads(body)
    frames, cur = [], {}
    while len(frames) < max_frames:
        line = resp.fp.readline()
        if not line:
            break
        line = line.decode().rstrip("\n")
        if line == "":
            if cur:
                frames.append(cur)
                if stop_on_end and cur.get("event") == "end":
                    break
            cur = {}
            continue
        if line.startswith(":"):
            cur.setdefault("comment", line)
            continue
        field, _, value = line.partition(": ")
        cur[field] = value
    conn.close()
    return 200, frames


class StreamTest(unittest.TestCase):
    def setUp(self):
        self.srv = None

    def tearDown(self):
        if self.srv:
            self.srv.shutdown()
            self.srv.server_close()

    def start(self, **kw):
        self.cfg, self.srv = make(**kw)
        return self.srv.server_port

    def test_health(self):
        port = self.start()
        conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
        conn.request("GET", "/api/health")
        resp = conn.getresponse()
        self.assertEqual(resp.status, 200)
        self.assertEqual(json.loads(resp.read()), {"ok": True, "events": len(self.cfg.events)})
        conn.close()

    def test_unknown_path_404(self):
        port = self.start()
        conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
        conn.request("GET", "/nope")
        self.assertEqual(conn.getresponse().status, 404)
        conn.close()

    def test_full_stream_in_order_then_end(self):
        port = self.start()
        status, frames = read_frames(port)
        self.assertEqual(status, 200)
        self.assertEqual(frames[0], {"retry": "500"})
        events = [f for f in frames if "id" in f]
        self.assertEqual([int(f["id"]) for f in events], list(range(1, len(self.cfg.events) + 1)))
        self.assertEqual([f["data"] for f in events], self.cfg.events)
        self.assertEqual(frames[-1]["event"], "end")
        self.assertEqual(json.loads(frames[-1]["data"]), {"last_id": len(self.cfg.events)})

    def test_invalid_lines_are_sent_unchanged(self):
        port = self.start()
        _, frames = read_frames(port)
        datas = [f["data"] for f in frames if "id" in f]
        self.assertTrue(any(d.endswith(",") for d in datas), "truncated JSON line expected")

    def test_chaos_drops_connection(self):
        port = self.start(drop=10)
        _, frames = read_frames(port)
        self.assertEqual(len([f for f in frames if "id" in f]), 10)
        self.assertFalse(any(f.get("event") == "end" for f in frames))

    def test_resume_replays_overlap(self):
        port = self.start(drop=10, overlap=2)
        _, frames = read_frames(port, last_event_id=10)
        self.assertEqual([int(f["id"]) for f in frames if "id" in f], list(range(9, 19)))

    def test_resume_without_overlap(self):
        port = self.start(overlap=0)
        _, frames = read_frames(port, last_event_id=5)
        self.assertEqual(int([f for f in frames if "id" in f][0]["id"]), 6)

    def test_resume_at_end_gets_overlap_then_end(self):
        port = self.start()
        n = len(self.cfg.events)
        _, frames = read_frames(port, last_event_id=n)
        self.assertEqual([int(f["id"]) for f in frames if "id" in f], [n - 1, n])
        self.assertEqual(frames[-1]["event"], "end")

    def test_keepalive_after_end(self):
        port = self.start()
        _, frames = read_frames(port, stop_on_end=False, max_frames=len(self.cfg.events) + 3)
        self.assertEqual(frames[-1].get("comment"), ": keepalive")

    def test_bad_last_event_id(self):
        port = self.start()
        for bad in ["abc", "-1", str(len(self.cfg.events) + 1)]:
            status, body = read_frames(port, last_event_id=bad)
            self.assertEqual(status, 400, bad)
            self.assertIn("Last-Event-ID", body["error"])


if __name__ == "__main__":
    unittest.main()
