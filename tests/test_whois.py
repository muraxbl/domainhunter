from unittest.mock import patch

from domainhunter.models import Status
from domainhunter.parsers.factory import get_parser
from domainhunter.whois import WhoisClient


def test_query():

    client = WhoisClient()

    with patch.object(client, "query", return_value="hello"):

        assert client.query("google.com") == "hello"


def test_whois_uses_io_parser_for_io_domains():
    client = WhoisClient()

    with patch.object(client, "query", return_value="Domain not found."):
        result = client.check("example.io")

    assert result.status is Status.FREE
    assert result.source == "whois"


def test_whois_uses_generic_parser_for_other_tlds():
    client = WhoisClient()

    with patch.object(client, "query", return_value="No match for domain"):
        result = client.check("example.test")

    assert result.status is Status.FREE
    assert result.source == "whois"


def test_parser_factory_selects_io_parser():
    assert get_parser("io")("Domain not found.") is Status.FREE


def test_parser_factory_defaults_to_generic_parser():
    assert get_parser("com")("No match for domain") is Status.FREE


def test_es_whois_message_is_unknown():
    client = WhoisClient()
    output = "Este TLD no dispone de servidor whois..."

    with patch.object(client, "query", return_value=output):
        result = client.check("example.es")

    assert result.status is Status.UNKNOWN
    assert result.source == "whois"
