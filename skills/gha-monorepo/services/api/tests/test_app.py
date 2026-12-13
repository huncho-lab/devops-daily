from api.app import handle


def test_healthz():
    assert handle("/healthz") == (200, {"ok": True})


def test_price_label():
    assert handle("/price/Oil Filter/4990") == (200, {"label": "oil-filter: 4 990 Ft"})


def test_price_bad_amount():
    status, body = handle("/price/x/abc")
    assert status == 400 and "integer" in body["error"]


def test_unknown_path():
    assert handle("/nope")[0] == 404
