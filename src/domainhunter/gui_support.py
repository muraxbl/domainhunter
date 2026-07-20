from __future__ import annotations

import re

from .models import DomainResult, Status


COMMON_TLDS = ("com", "net", "org", "es", "io", "dev", "app")


def parse_tlds(text: str) -> list[str]:
    """Parse a comma-, semicolon- or whitespace-separated TLD list."""
    result: list[str] = []
    seen: set[str] = set()

    for raw_tld in re.split(r"[\s,;]+", text):
        tld = raw_tld.strip().lower().removeprefix(".")
        if tld and tld not in seen:
            result.append(tld)
            seen.add(tld)

    return result


def merge_tlds(selected: list[str], custom: str) -> list[str]:
    return parse_tlds(" ".join(selected) + " " + custom)


def result_values(result: DomainResult) -> tuple[str, ...]:
    return (
        result.domain,
        result.status.value,
        result.source,
        result.registered_at or "-",
        result.expires_at or "-",
        result.registrar or "-",
        result.error or "",
    )


def format_summary(
    completed: int,
    total: int,
    counts: dict[Status, int],
) -> str:
    return (
        f"Comprobados: {completed}/{total}  |  "
        f"Libres: {counts.get(Status.FREE, 0)}  |  "
        f"Registrados: {counts.get(Status.TAKEN, 0)}  |  "
        f"Desconocidos: {counts.get(Status.UNKNOWN, 0)}"
    )
