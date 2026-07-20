from __future__ import annotations

WHOIS_SERVERS = {
    "es": "whois.nic.es",
    "io": "whois.nic.io",
}


def lookup(tld: str) -> str | None:
    return WHOIS_SERVERS.get(tld.lower())
