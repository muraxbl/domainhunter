from __future__ import annotations

from .bootstrap import lookup
from .esnic import EsNicClient
from .models import DomainResult, Status
from .rdap import RDAPClient
from .whois import WhoisClient
from .whois_servers import lookup as lookup_whois_server


class AvailabilityChecker:
    """
    Punto de entrada para comprobar dominios.
    """

    def __init__(self, whois_executable: str | None = None) -> None:
        self.rdap = RDAPClient()
        self.whois = WhoisClient(executable=whois_executable)
        self.esnic = EsNicClient()

    def check(self, domain: str) -> DomainResult:

        tld = domain.rsplit(".", 1)[1]

        if tld == "es":
            return self.esnic.check(domain)

        try:
            server = lookup(tld)
        except Exception as error:
            return DomainResult(
                domain=domain,
                status=Status.UNKNOWN,
                source="bootstrap",
                error=str(error),
            )

        if server is None:
            server = lookup_whois_server(tld)
            return self.whois.check(domain, server=server)

        return self.rdap.check(domain, server=server)
