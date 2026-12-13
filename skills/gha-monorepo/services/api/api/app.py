"""Tiny request router (given, don't edit). Depends on libs/common and libs/money."""
from common.text import truncate
from money.huf import label


def handle(path: str) -> tuple[int, dict]:
    """Return (status, body) for a GET path."""
    if path == "/healthz":
        return 200, {"ok": True}
    parts = path.strip("/").split("/")
    if len(parts) == 3 and parts[0] == "price":
        name, amount = parts[1], parts[2]
        if not amount.lstrip("-").isdigit():
            return 400, {"error": "amount must be an integer"}
        return 200, {"label": truncate(label(name, int(amount)), 40)}
    return 404, {"error": "not found"}
