from domainhunter.bootstrap import lookup


def test_lookup_com():
    assert lookup("com") is not None


def test_lookup_app():
    assert lookup("app") is not None


def test_lookup_unknown():
    assert lookup("inventadotld123") is None
