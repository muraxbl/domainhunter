from __future__ import annotations

from ..models import Status


def parse(text: str) -> Status:

    lower = text.lower()

    if "no match" in lower:
        return Status.FREE

    if "not found" in lower:
        return Status.FREE

    if "domain name:" in lower:
        return Status.TAKEN

    return Status.UNKNOWN
