from unittest.mock import patch

from domainhunter.bootstrap import lookup


BOOTSTRAP = {
    "services": [
        [["com", "net"], ["https://rdap.example/"]],
        [["app"], ["https://rdap.app.example"]],
    ]
}


def test_lookup_com():
    with patch("domainhunter.bootstrap.load", return_value=BOOTSTRAP):
        assert lookup("com") == "https://rdap.example"


def test_lookup_app():
    with patch("domainhunter.bootstrap.load", return_value=BOOTSTRAP):
        assert lookup("app") == "https://rdap.app.example"


def test_lookup_unknown():
    with patch("domainhunter.bootstrap.load", return_value=BOOTSTRAP):
        assert lookup("inventadotld123") is None
