from domainhunter.rdap import parse_metadata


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
