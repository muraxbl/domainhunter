from unittest.mock import MagicMock, patch

from domainhunter.models import Status
from domainhunter.rdap import RDAPClient, parse_metadata


def test_parse_rdap_metadata():
    payload = {
        "events": [
            {"eventAction": "registration", "eventDate": "2020-01-02T10:20:30Z"},
            {"eventAction": "expiration", "eventDate": "2027-01-02T10:20:30Z"},
            {"eventAction": "last changed", "eventDate": "2025-04-03T12:00:00Z"},
        ],
        "entities": [
            {
                "handle": "123",
                "roles": ["registrar"],
                "vcardArray": [
                    "vcard",
                    [["fn", {}, "text", "Example Registrar, Inc."]],
                ],
            }
        ],
    }

    assert parse_metadata(payload) == {
        "registered_at": "2020-01-02",
        "expires_at": "2027-01-02",
        "updated_at": "2025-04-03",
        "registrar": "Example Registrar, Inc.",
    }


def test_parse_rdap_metadata_handles_invalid_payload():
    assert parse_metadata(None) == {
        "registered_at": None,
        "expires_at": None,
        "updated_at": None,
        "registrar": None,
    }


def test_rdap_request_declares_json_media_types():
    response = MagicMock()
    response.read.return_value = b"{}"
    response.status = 200
    context = MagicMock()
    context.__enter__.return_value = response

    with patch("domainhunter.rdap.urlopen", return_value=context) as opener:
        result = RDAPClient().check(
            "example.org", server="https://rdap.example/rdap"
        )

    request = opener.call_args.args[0]
    headers = dict((key.casefold(), value) for key, value in request.header_items())
    assert request.full_url == "https://rdap.example/rdap/domain/example.org"
    assert headers["accept"] == "application/rdap+json, application/json"
    assert result.status is Status.TAKEN
