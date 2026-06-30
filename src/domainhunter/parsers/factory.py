from __future__ import annotations

from collections.abc import Callable

from ..models import Status
from . import es
from . import generic
from . import io

Parser = Callable[[str], Status]


def get_parser(tld: str) -> Parser:
    normalized_tld = tld.lower()

    if normalized_tld == "es":
        return es.parse

    if normalized_tld == "io":
        return io.parse

    return generic.parse
