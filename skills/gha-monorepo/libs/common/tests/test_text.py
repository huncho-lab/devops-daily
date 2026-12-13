import pytest

from common.text import slugify, truncate


def test_slugify_accents_and_punctuation():
    assert slugify("Hello, Világ!") == "hello-vilag"


def test_slugify_empty_is_na():
    assert slugify("!!!") == "n-a"


def test_truncate_short_value_unchanged():
    assert truncate("tractor", 10) == "tractor"


def test_truncate_cuts_with_ellipsis():
    assert truncate("combine harvester", 8) == "combine…"


def test_truncate_rejects_zero():
    with pytest.raises(ValueError):
        truncate("x", 0)
