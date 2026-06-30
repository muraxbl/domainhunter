from __future__ import annotations

import subprocess

from .models import DomainResult, Status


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

	    if tld == "io":

	        from .parsers.io import parse

	    else:

	        from .parsers.generic import parse

	    status = parse(output)

	    return DomainResult(
	        domain=domain,
	        status=status,
	        source="whois",
	    )
