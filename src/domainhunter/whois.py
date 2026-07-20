from __future__ import annotations

import subprocess

from .metadata import parse_whois_metadata
from .models import DomainResult, Status
from .parsers.factory import get_parser


class WhoisClient:
    def query(self, domain: str, server: str | None = None) -> str:
        command = ["whois"]

        if server is not None:
            command.extend(["-h", server])

        command.append(domain)

        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=20,
        )

        return result.stdout + result.stderr

    def check(self, domain: str, server: str | None = None) -> DomainResult:
        try:
            output = self.query(domain, server=server)
        except FileNotFoundError:
            return DomainResult(
                domain=domain,
                status=Status.UNKNOWN,
                source="whois",
                error="WHOIS executable not found",
            )
        except subprocess.TimeoutExpired:
            return DomainResult(
                domain=domain,
                status=Status.UNKNOWN,
                source="whois",
                error="WHOIS query timed out",
            )

        tld = domain.rsplit(".", 1)[1].lower()
        parser = get_parser(tld)
        status = parser(output)
        metadata = parse_whois_metadata(output)

        return DomainResult(
            domain=domain,
            status=status,
            source="whois",
            **metadata,
        )
