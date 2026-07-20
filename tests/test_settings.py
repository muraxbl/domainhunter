import json
from pathlib import Path
from unittest.mock import patch

import pytest

from domainhunter.settings import (
    AppSettings,
    config_file,
    load_settings,
    save_settings,
    validate_whois_executable,
)


def test_settings_round_trip(tmp_path: Path):
    target = tmp_path / "config.json"
    settings = AppSettings(whois_executable="C:/Tools/whois.exe")

    save_settings(settings, target)

    assert load_settings(target) == settings
    assert json.loads(target.read_text(encoding="utf-8")) == {
        "whois_executable": "C:/Tools/whois.exe"
    }


def test_invalid_or_missing_settings_use_defaults(tmp_path: Path):
    target = tmp_path / "config.json"
    assert load_settings(target) == AppSettings()

    target.write_text("not json", encoding="utf-8")
    assert load_settings(target) == AppSettings()


def test_windows_config_uses_appdata():
    with (
        patch("domainhunter.settings.sys.platform", "win32"),
        patch.dict(
            "domainhunter.settings.os.environ",
            {"APPDATA": "C:/Users/Test/AppData/Roaming"},
        ),
    ):
        assert config_file() == Path(
            "C:/Users/Test/AppData/Roaming/DomainHunter/config.json"
        )



def test_windows_config_has_home_fallback_without_appdata():
    with (
        patch("domainhunter.settings.sys.platform", "win32"),
        patch.dict("domainhunter.settings.os.environ", {}, clear=True),
        patch("domainhunter.settings.Path.home", return_value=Path("C:/Users/Test")),
    ):
        assert config_file() == Path(
            "C:/Users/Test/AppData/Roaming/DomainHunter/config.json"
        )

def test_validate_windows_whois_executable(tmp_path: Path):
    executable = tmp_path / "whois.exe"
    executable.write_bytes(b"")

    with patch("domainhunter.settings.sys.platform", "win32"):
        assert validate_whois_executable(str(executable)) == executable.resolve()


def test_validate_windows_rejects_non_executable_extension(tmp_path: Path):
    candidate = tmp_path / "whois.txt"
    candidate.write_text("", encoding="utf-8")

    with (
        patch("domainhunter.settings.sys.platform", "win32"),
        pytest.raises(ValueError, match="extensión .exe"),
    ):
        validate_whois_executable(str(candidate))


def test_empty_whois_path_selects_automatic_mode():
    assert validate_whois_executable("  ") is None
