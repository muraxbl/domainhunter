from __future__ import annotations

from dataclasses import asdict, dataclass
import json
import os
from pathlib import Path
import sys


@dataclass
class AppSettings:
    whois_executable: str | None = None


def config_file() -> Path:
    if sys.platform == "win32":
        appdata = os.environ.get("APPDATA")
        base = Path(appdata) if appdata else Path.home() / "AppData" / "Roaming"
        return base / "DomainHunter" / "config.json"
    return Path.home() / ".config" / "domainhunter" / "config.json"


def load_settings(path: Path | None = None) -> AppSettings:
    target = path or config_file()
    try:
        payload = json.loads(target.read_text(encoding="utf-8"))
    except (FileNotFoundError, OSError, UnicodeError, json.JSONDecodeError):
        return AppSettings()

    executable = payload.get("whois_executable") if isinstance(payload, dict) else None
    if not isinstance(executable, str) or not executable.strip():
        executable = None
    return AppSettings(whois_executable=executable)


def save_settings(settings: AppSettings, path: Path | None = None) -> None:
    target = path or config_file()
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(
        json.dumps(asdict(settings), indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )


def validate_whois_executable(value: str) -> Path | None:
    stripped = value.strip().strip('"')
    if not stripped:
        return None

    candidate = Path(stripped).expanduser()
    if not candidate.is_file():
        raise ValueError("La ruta seleccionada no existe o no es un archivo.")
    if sys.platform == "win32" and candidate.suffix.casefold() != ".exe":
        raise ValueError("Selecciona un ejecutable WHOIS con extensión .exe.")
    return candidate.resolve()
