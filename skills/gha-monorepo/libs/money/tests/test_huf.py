import pytest

from money.huf import format_huf, label


def test_format_groups_thousands():
    assert format_huf(1234567) == "1 234 567 Ft"


def test_format_negative():
    assert format_huf(-500) == "-500 Ft"


def test_format_rejects_float():
    with pytest.raises(TypeError):
        format_huf(12.5)


def test_label_uses_slug():
    assert label("Spare Part #7", 12500) == "spare-part-7: 12 500 Ft"
