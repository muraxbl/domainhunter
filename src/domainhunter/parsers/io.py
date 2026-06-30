from __future__ import annotations

from ..models import Status


def parse(text: str) -> Status:

    lower = text.lower()

    if "domain not found." in lower:
        return Status.FREE

    if "domain name:" in lower:
        return Status.TAKEN

    return Status.UNKNOWN
