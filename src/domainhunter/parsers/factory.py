from __future__ import annotations

from collections.abc import Callable

from ..models import Status
from . import generic
from . import io

Parser = Callable[[str], Status]


def get_parser(tld: str) -> Parser:
    if tld.lower() == "io":
        return io.parse

    return generic.parse
