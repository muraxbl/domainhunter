from __future__ import annotations

import json
import urllib.error
import urllib.request

from .bootstrap import lookup
from .models import DomainResult, Status
from .provider import AvailabilityProvider

class RDAPClient:

    def check(self, domain: str) -> DomainResult:

        tld = domain.rsplit(".", 1)[1]

        server = lookup(tld)

        if server is None:
            return DomainResult(
                domain=domain,
                status=Status.UNKNOWN,
                source="bootstrap",
                error="RDAP not supported for this TLD",
            )

        url = f"{server}/domain/{domain}"

        try:

            with urllib.request.urlopen(url, timeout=20) as response:

                json.loads(response.read())

                return DomainResult(
                    domain=domain,
                    status=Status.TAKEN,
                    source="rdap",
                    http_status=response.status,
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
