import subprocess
from unittest.mock import patch

from domainhunter.models import Status
from domainhunter.parsers.factory import get_parser
from domainhunter.whois import WhoisClient


def test_query():

    client = WhoisClient()

    with patch.object(client, "query", return_value="hello"):

        assert client.query("google.com") == "hello"


def test_query_uses_server_when_provided():
    client = WhoisClient()

    with patch("domainhunter.whois.subprocess.run") as run:
        run.return_value.stdout = "hello"
        run.return_value.stderr = ""

        assert client.query("example.es", server="whois.nic.es") == "hello"

    run.assert_called_once_with(
        ["whois", "-h", "whois.nic.es", "example.es"],
        capture_output=True,
        text=True,
        timeout=20,
    )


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


def test_parser_factory_selects_es_parser():
    assert get_parser("es")("Nombre del Dominio: example.es") is Status.TAKEN


def test_parser_factory_defaults_to_generic_parser():
    assert get_parser("com")("No match for domain") is Status.FREE


def test_es_whois_message_is_unknown():
    client = WhoisClient()
    output = "Este TLD no dispone de servidor whois..."

    with patch.object(client, "query", return_value=output):
        result = client.check("example.es")

    assert result.status is Status.UNKNOWN
    assert result.source == "whois"


def test_es_whois_unauthorized_message_is_unknown():
    client = WhoisClient()
    output = "The IP address used to perform the query is not authorised"

    with patch.object(client, "query", return_value=output):
        result = client.check("example.es", server="whois.nic.es")

    assert result.status is Status.UNKNOWN
    assert result.source == "whois"


def test_missing_whois_executable_is_unknown():
    client = WhoisClient()

    with patch.object(client, "query", side_effect=FileNotFoundError):
        result = client.check("example.test")

    assert result.status is Status.UNKNOWN
    assert result.source == "whois"
    assert result.error == "WHOIS executable not found"


def test_whois_timeout_is_unknown():
    client = WhoisClient()

    with patch.object(
        client,
        "query",
        side_effect=subprocess.TimeoutExpired(["whois"], 20),
    ):
        result = client.check("example.test")

    assert result.status is Status.UNKNOWN
    assert result.source == "whois"
    assert result.error == "WHOIS query timed out"
