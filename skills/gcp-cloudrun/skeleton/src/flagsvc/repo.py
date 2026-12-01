"""Storage behind one small interface, so the app and its tests never care where flags live.

Move to: skills/gcp-cloudrun/src/flagsvc/repo.py (then delete this skeleton). You write every line.
Graded by criteria 5, 8 and 9.
"""

# TODO: imports (os; google.cloud.firestore imported lazily inside FirestoreRepo so unit tests
#       don't need the library configured)


class InMemoryRepo:
    """TODO: dict-backed store.

    get(key) -> dict | None      (return a copy, so callers can't mutate stored data)
    put(flag) -> bool            (True if created, False if replaced)
    list() -> list[dict]         (sorted by key)
    """


class FirestoreRepo:
    """TODO: same 3 methods on a Firestore collection (default "flags"), document id == flag key.

    Constructor takes an optional client (tests pass one) and a collection name.
    Use document(key).get() / .set() and a query ordered by key; never read the whole collection to find one flag.
    """


def repo_from_env():
    """TODO: FLAGS_BACKEND=memory (default) -> InMemoryRepo(); FLAGS_BACKEND=firestore -> FirestoreRepo()
    (project from GOOGLE_CLOUD_PROJECT); anything else -> ValueError.
    """
    raise NotImplementedError
