"""Forint formatting (given, don't edit). Depends on libs/common."""
from common.text import slugify


def format_huf(amount: int) -> str:
    """12500 -> '12 500 Ft' (thin grouping with plain spaces, no decimals)."""
    if not isinstance(amount, int) or isinstance(amount, bool):
        raise TypeError("amount must be an int")
    sign = "-" if amount < 0 else ""
    return f"{sign}{abs(amount):,}".replace(",", " ") + " Ft"


def label(name: str, amount: int) -> str:
    """('Spare Part #7', 12500) -> 'spare-part-7: 12 500 Ft'."""
    return f"{slugify(name)}: {format_huf(amount)}"
