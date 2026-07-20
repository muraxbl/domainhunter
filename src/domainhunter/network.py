from __future__ import annotations

from functools import lru_cache
import ssl
import urllib.request

import certifi

USER_AGENT = "DomainHunter/0.3.2 (+https://github.com/muraxbl/domainhunter)"


@lru_cache(maxsize=1)
def tls_context() -> ssl.SSLContext:
    """Return a verified TLS context with system and portable CA roots."""
    context = ssl.create_default_context()
    context.load_verify_locations(cafile=certifi.where())
    return context


def urlopen(
    url: str | urllib.request.Request,
    *,
    timeout: float,
):
    if isinstance(url, str):
        request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    else:
        request = url
        if not any(
            name.casefold() == "user-agent" for name, _ in request.header_items()
        ):
            request.add_header("User-Agent", USER_AGENT)

    return urllib.request.urlopen(request, timeout=timeout, context=tls_context())
