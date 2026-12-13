"""Text helpers shared by the other packages (given, don't edit)."""
import re
import unicodedata


def slugify(value: str) -> str:
    """'Hello, Világ!' -> 'hello-vilag'. Empty result -> 'n-a'."""
    ascii_only = unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", ascii_only).strip("-").lower()
    return slug or "n-a"


def truncate(value: str, limit: int) -> str:
    """Shorten to at most `limit` characters, ending with an ellipsis when cut."""
    if limit < 1:
        raise ValueError("limit must be >= 1")
    if len(value) <= limit:
        return value
    return value[: limit - 1] + "…"
