from __future__ import annotations

from functools import lru_cache
import ssl
import urllib.request

import certifi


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
    return urllib.request.urlopen(url, timeout=timeout, context=tls_context())
