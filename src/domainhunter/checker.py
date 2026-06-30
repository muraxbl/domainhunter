from __future__ import annotations

from .bootstrap import lookup
from .models import DomainResult
from .rdap import RDAPClient
from .whois import WhoisClient


class AvailabilityChecker:
    """
    Punto de entrada para comprobar dominios.
    """

    def __init__(self) -> None:
        self.rdap = RDAPClient()
        self.whois = WhoisClient()

    def check(self, domain: str) -> DomainResult:

        tld = domain.rsplit(".", 1)[1]

        if lookup(tld) is None:
            return self.whois.check(domain)

        return self.rdap.check(domain)
