from __future__ import annotations

import subprocess

from .models import DomainResult
from .parsers.factory import get_parser


class WhoisClient:
    def query(self, domain: str) -> str:
        result = subprocess.run(
            ["whois", domain],
            capture_output=True,
            text=True,
            timeout=20,
        )

        return result.stdout

    def check(self, domain: str) -> DomainResult:
        output = self.query(domain)
        tld = domain.rsplit(".", 1)[1].lower()
        parser = get_parser(tld)
        status = parser(output)

        return DomainResult(
            domain=domain,
            status=status,
            source="whois",
        )
