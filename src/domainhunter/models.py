from __future__ import annotations

from dataclasses import dataclass
from enum import Enum


class Status(str, Enum):
    FREE = "FREE"
    TAKEN = "TAKEN"
    UNKNOWN = "UNKNOWN"


@dataclass(slots=True)
class DomainResult:
    domain: str
    status: Status
    source: str
    registered_at: str | None = None
    expires_at: str | None = None
    updated_at: str | None = None
    registrar: str | None = None
    http_status: int | None = None
    elapsed_ms: int | None = None
    cached: bool = False
    error: str | None = None
