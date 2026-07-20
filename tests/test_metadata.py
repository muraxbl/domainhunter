from domainhunter.metadata import normalize_date, parse_whois_metadata


def test_normalize_date_supports_iso_and_spanish_dates():
    assert normalize_date("2026-07-14T10:00:00Z") == "2026-07-14"
    assert normalize_date("14/07/2026") == "2026-07-14"


def test_parse_whois_metadata():
    output = """
Domain Name: EXAMPLE.TEST
Creation Date: 2020-01-02T10:20:30Z
Registry Expiry Date: 2027-01-02T10:20:30Z
Registrar Registration Expiration Date: 2026-12-31T10:20:30Z
Updated Date: 2025-04-03T12:00:00Z
Registrar WHOIS Server: whois.example.test
Registrar: Example Registrar, Inc.
"""

    metadata = parse_whois_metadata(output)

    assert metadata == {
        "registered_at": "2020-01-02",
        "expires_at": "2026-12-31",
        "updated_at": "2025-04-03",
        "registrar": "Example Registrar, Inc.",
    }


def test_parse_whois_metadata_handles_missing_fields():
    assert parse_whois_metadata("No match for domain") == {
        "registered_at": None,
        "expires_at": None,
        "updated_at": None,
        "registrar": None,
    }
