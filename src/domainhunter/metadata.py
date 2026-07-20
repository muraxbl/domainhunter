from __future__ import annotations

import re


_ISO_DATE = re.compile(r"(?<!\d)(\d{4}-\d{2}-\d{2})(?!\d)")
_DMY_DATE = re.compile(r"(?<!\d)(\d{2})[-/](\d{2})[-/](\d{4})(?!\d)")


def normalize_date(value: object) -> str | None:
    """Return a compact ISO date when the source uses a known format."""
    if not isinstance(value, str):
        return None

    value = value.strip()
    if not value:
        return None

    match = _ISO_DATE.search(value)
    if match:
        return match.group(1)

    match = _DMY_DATE.search(value)
    if match:
        day, month, year = match.groups()
        return f"{year}-{month}-{day}"

    return value


def parse_whois_metadata(text: str) -> dict[str, str | None]:
    fields = {
        "registered_at": _first_field(
            text,
            (
                "creation date",
                "created date",
                "created on",
                "registered on",
                "registration date",
                "fecha de alta",
            ),
        ),
        "expires_at": _first_field(
            text,
            (
                "registrar registration expiration date",
                "registry expiry date",
                "expiration date",
                "expiry date",
                "expires on",
                "paid-till",
                "fecha de caducidad",
            ),
        ),
        "updated_at": _first_field(
            text,
            (
                "updated date",
                "last updated",
                "modified on",
                "fecha de modificación",
                "fecha de modificacion",
            ),
        ),
        "registrar": _first_field(
            text,
            (
                "registrar",
                "sponsoring registrar",
                "agente registrador",
            ),
        ),
    }

    for name in ("registered_at", "expires_at", "updated_at"):
        fields[name] = normalize_date(fields[name])

    return fields


def _first_field(text: str, labels: tuple[str, ...]) -> str | None:
    parsed_lines: list[tuple[str, str]] = []

    for line in text.splitlines():
        if ":" not in line:
            continue

        label, value = line.split(":", 1)
        value = value.strip()
        if value:
            parsed_lines.append((label.strip().casefold(), value))

    for wanted in labels:
        normalized_wanted = wanted.casefold()
        for label, value in parsed_lines:
            if label == normalized_wanted:
                return value

    return None
