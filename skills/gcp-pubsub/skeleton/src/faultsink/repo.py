"""Storage behind one interface (criteria 3 and 4).

TODO: class StoreUnavailable(Exception)  -> the app maps it to 503.

TODO: class InMemoryRepo
  - store(event) -> "stored" | "duplicate"
  - machine(machine_id) -> dict | None   (events, info, warning, critical, last_ts)

TODO: class FirestoreRepo
  - Collections: events/<event_id> (idempotency marker), machines/<machine_id> (counters).
  - store(event): ONE transaction. Read the marker; if it exists -> "duplicate".
    Otherwise create the marker and update the machine doc with firestore.Increment.
    No read-modify-write of counters in Python. last_ts must still end up as the latest ts:
    think about how to do that safely inside the same transaction.
  - Map Google API errors that mean "try again later" to StoreUnavailable.

TODO: make_repo() -> picks the implementation from STORE_BACKEND=memory|firestore (default memory).
"""
