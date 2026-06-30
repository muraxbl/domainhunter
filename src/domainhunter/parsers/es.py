from __future__ import annotations

from ..models import Status


def parse(text: str) -> Status:
    lower = text.lower()

    if "not authorised" in lower or "not authorized" in lower:
        return Status.UNKNOWN

    if "has exceeded the established limit" in lower:
        return Status.UNKNOWN

    if "este tld no dispone de servidor whois" in lower:
        return Status.UNKNOWN

    if "no entries found" in lower:
        return Status.FREE

    if "not found" in lower:
        return Status.FREE

    if "no match" in lower:
        return Status.FREE

    if "nombre del dominio:" in lower:
        return Status.TAKEN

    if "domain name:" in lower:
        return Status.TAKEN

    return Status.UNKNOWN
