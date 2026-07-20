from __future__ import annotations

import json
import urllib.error
import urllib.request

from .bootstrap import lookup
from .metadata import normalize_date
from .models import DomainResult, Status
from .network import urlopen

class RDAPClient:

    def check(self, domain: str, server: str | None = None) -> DomainResult:

        tld = domain.rsplit(".", 1)[1]

        if server is None:
            server = lookup(tld)

        if server is None:
            return DomainResult(
                domain=domain,
                status=Status.UNKNOWN,
                source="bootstrap",
                error="RDAP not supported for this TLD",
            )

        url = f"{server}/domain/{domain}"
        request = urllib.request.Request(
            url,
            headers={"Accept": "application/rdap+json, application/json"},
        )

        try:

            with urlopen(request, timeout=20) as response:

                payload = json.loads(response.read())
                metadata = parse_metadata(payload)

                return DomainResult(
                    domain=domain,
                    status=Status.TAKEN,
                    source="rdap",
                    http_status=response.status,
                    **metadata,
                )

        except urllib.error.HTTPError as e:

            if e.code == 404:

                return DomainResult(
                    domain=domain,
                    status=Status.FREE,
                    source="rdap",
                    http_status=404,
                )

            return DomainResult(
                domain=domain,
                status=Status.UNKNOWN,
                source="rdap",
                http_status=e.code,
                error=f"HTTP {e.code}",
            )

        except Exception as e:

            return DomainResult(
                domain=domain,
                status=Status.UNKNOWN,
                source="network",
                error=str(e),
            )


def parse_metadata(payload: object) -> dict[str, str | None]:
    metadata: dict[str, str | None] = {
        "registered_at": None,
        "expires_at": None,
        "updated_at": None,
        "registrar": None,
    }
    if not isinstance(payload, dict):
        return metadata

    event_fields = {
        "registration": "registered_at",
        "expiration": "expires_at",
        "last changed": "updated_at",
    }
    events = payload.get("events")
    if isinstance(events, list):
        for event in events:
            if not isinstance(event, dict):
                continue
            field = event_fields.get(str(event.get("eventAction", "")).casefold())
            if field and metadata[field] is None:
                metadata[field] = normalize_date(event.get("eventDate"))

    entities = payload.get("entities")
    if isinstance(entities, list):
        for entity in entities:
            if not isinstance(entity, dict):
                continue
            roles = entity.get("roles")
            if not isinstance(roles, list) or not any(
                str(role).casefold() == "registrar" for role in roles
            ):
                continue
            metadata["registrar"] = _entity_name(entity)
            if metadata["registrar"]:
                break

    return metadata


def _entity_name(entity: dict[object, object]) -> str | None:
    vcard = entity.get("vcardArray")
    if isinstance(vcard, list) and len(vcard) > 1 and isinstance(vcard[1], list):
        for field in vcard[1]:
            if (
                isinstance(field, list)
                and len(field) > 3
                and str(field[0]).casefold() == "fn"
                and isinstance(field[3], str)
            ):
                return field[3]

    handle = entity.get("handle")
    return handle if isinstance(handle, str) else None
