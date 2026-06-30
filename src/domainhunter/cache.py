from __future__ import annotations

from pathlib import Path


CACHE_DIR = Path.home() / ".cache" / "domainhunter"


def ensure_cache_dir() -> Path:
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    return CACHE_DIR
