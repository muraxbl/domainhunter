from __future__ import annotations

import json
import time
import urllib.request
from pathlib import Path

from .cache import ensure_cache_dir

BOOTSTRAP_URL = "https://data.iana.org/rdap/dns.json"

CACHE_FILE = ensure_cache_dir() / "bootstrap.json"

CACHE_SECONDS = 60 * 60 * 24 * 7  # 7 días


def _download() -> dict:

    with urllib.request.urlopen(BOOTSTRAP_URL, timeout=20) as r:
        data = json.load(r)

    CACHE_FILE.write_text(json.dumps(data), encoding="utf8")

    return data


def load() -> dict:

    if CACHE_FILE.exists():

        age = time.time() - CACHE_FILE.stat().st_mtime

        if age < CACHE_SECONDS:

            return json.loads(
                CACHE_FILE.read_text(encoding="utf8")
            )

    return _download()


def lookup(tld: str) -> str | None:

    tld = tld.lower()

    data = load()

    for suffixes, urls in data["services"]:

        if tld in suffixes:
            return urls[0].rstrip("/")

    return None
