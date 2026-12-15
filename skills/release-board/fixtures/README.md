# Fixtures (given, don't edit; checked by ../SHA256SUMS)

- `events.jsonl`: 63 release events from Mon 14 Dec 2026, 08:00 to 11:06 UTC, one JSON object per line,
  for 3 services (`tractor-api`, `telemetry-ingest`, `dealer-portal`) in 2 environments (`staging`, `prod`).
  7 lines are deliberately invalid (one per field: env, version, type, ts, ok, json, severity).
  The stream server sends line n as SSE `id: n`.
- `recording.json`: the 69 frames a client actually received from
  `CHAOS_DROP_EVERY=20 REPLAY_OVERLAP=2 DELAY_MS=0 python3 api/stream.py`, reconnecting with
  `Last-Event-ID` each time it was dropped (4 connections: ids 1-20, 19-38, 37-56, 55-63).
  Each frame is `{"id": "<string>", "data": "<raw line>"}`, exactly as `MessageEvent.lastEventId` and
  `MessageEvent.data` give them in a browser.
