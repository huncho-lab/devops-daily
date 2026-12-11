"""Flask app for Cloud Run (criterion 3). See the HTTP contract table in TASK.md.

TODO: create_app(repo=None) -> Flask
  - POST /pubsub/push : 200 stored / 200 duplicate / 400 invalid / 503 store unavailable
  - GET  /healthz     : {"status": "ok", "backend": ...}
  - GET  /machines/<machine_id> : 200 counters + machine_id, or 404 {"error": "machine_id: not found"}
  - One JSON log line per push on stdout:
    {"severity", "message": "push", "status", "event_id", "message_id", "subscription"}
    severity INFO for 200, WARNING for 400, ERROR for 503.

TODO: module-level `app = create_app()` (or a factory string) for gunicorn.
"""
