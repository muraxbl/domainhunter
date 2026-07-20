import socket
import subprocess
import sys
from unittest.mock import MagicMock, patch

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

    expected_options = {
        "capture_output": True,
        "text": True,
        "timeout": 20,
    }
    if sys.platform == "win32":
        expected_options["creationflags"] = subprocess.CREATE_NO_WINDOW
    run.assert_called_once_with(
        ["whois", "-h", "whois.nic.es", "example.es"],
        **expected_options,
    )



def test_configured_windows_executable_uses_plain_domain_query():
    client = WhoisClient(executable="C:/Tools/whois.exe")

    with (
        patch("domainhunter.whois.sys.platform", "win32"),
        patch(
            "domainhunter.whois.subprocess.CREATE_NO_WINDOW",
            134217728,
            create=True,
        ),
        patch("domainhunter.whois.subprocess.run") as run,
    ):
        run.return_value.stdout = "hello"
        run.return_value.stderr = ""

        assert client.query("example.io", server="whois.nic.io") == "hello"

    run.assert_called_once_with(
        ["C:/Tools/whois.exe", "example.io"],
        capture_output=True,
        text=True,
        timeout=20,
        creationflags=134217728,
    )


def test_missing_configured_executable_reports_its_path():
    client = WhoisClient(executable="C:/Missing/whois.exe")

    with patch("domainhunter.whois.subprocess.run", side_effect=FileNotFoundError):
        result = client.check("example.test", server="whois.example.test")

    assert result.status is Status.UNKNOWN
    assert result.error == (
        "Configured WHOIS executable not found: C:/Missing/whois.exe"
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
    assert result.error == "WHOIS executable not found and no safe fallback is configured"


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


def test_missing_external_whois_uses_safe_portable_fallback():
    client = WhoisClient()

    with (
        patch("domainhunter.whois.subprocess.run", side_effect=FileNotFoundError),
        patch.object(
            client, "query_portable", return_value="Domain not found."
        ) as portable,
    ):
        output = client.query("example.io", server="whois.nic.io")

    assert output == "Domain not found."
    portable.assert_called_once_with("example.io", "whois.nic.io")


def test_portable_fallback_is_not_used_for_unlisted_server():
    client = WhoisClient()

    with (
        patch("domainhunter.whois.subprocess.run", side_effect=FileNotFoundError),
        patch.object(client, "query_portable") as portable,
    ):
        result = client.check("example.test", server="whois.example.test")

    assert result.status is Status.UNKNOWN
    assert result.error == (
        "WHOIS executable not found and no safe fallback is configured"
    )
    portable.assert_not_called()


def test_portable_query_uses_fixed_port_timeout_and_response_limit():
    client = WhoisClient()
    connection = MagicMock()
    connection.recv.side_effect = [b"Domain not found.", b""]
    context = MagicMock()
    context.__enter__.return_value = connection

    with patch("domainhunter.whois.socket.create_connection", return_value=context) as create:
        output = client.query_portable("example.io", "whois.nic.io")

    assert output == "Domain not found."
    create.assert_called_once_with(("whois.nic.io", 43), timeout=20)
    connection.settimeout.assert_called_once_with(20)
    connection.sendall.assert_called_once_with(b"example.io\r\n")


def test_portable_timeout_is_unknown():
    client = WhoisClient()

    with patch.object(client, "query", side_effect=socket.timeout):
        result = client.check("example.io", server="whois.nic.io")

    assert result.status is Status.UNKNOWN
    assert result.error == "WHOIS fallback query timed out"


def test_portable_query_rejects_control_characters_before_connecting():
    client = WhoisClient()

    with (
        patch("domainhunter.whois.subprocess.run", side_effect=FileNotFoundError),
        patch("domainhunter.whois.socket.create_connection") as create,
    ):
        result = client.check(
            "example.io\r\nHELP", server="whois.nic.io"
        )

    assert result.status is Status.UNKNOWN
    assert result.error == "Invalid domain for WHOIS fallback"
    create.assert_not_called()


def test_es_is_excluded_from_portable_port_43_fallback():
    client = WhoisClient()

    with (
        patch("domainhunter.whois.subprocess.run", side_effect=FileNotFoundError),
        patch.object(client, "query_portable") as portable,
    ):
        result = client.check("example.es", server="whois.nic.es")

    assert result.status is Status.UNKNOWN
    assert result.error == (
        "WHOIS executable not found and no safe fallback is configured"
    )
    portable.assert_not_called()
