from pathlib import Path
from unittest.mock import patch

from domainhunter.hunter import DomainHunter
from domainhunter.models import DomainResult, Status


class FakeChecker:
    def check(self, domain: str) -> DomainResult:
        return DomainResult(
            domain=domain,
            status=Status.TAKEN,
            source="rdap",
            registered_at="2020-01-02",
            expires_at="2027-01-02",
            registrar="Example Registrar",
        )


def test_hunter_prints_registration_metadata(tmp_path: Path, capsys):
    names = tmp_path / "names.txt"
    names.write_text("example\n", encoding="utf8")

    hunter = DomainHunter()
    hunter.checker = FakeChecker()
    hunter.run(str(names), ["com"])

    output = capsys.readouterr().out
    assert "alta=2020-01-02" in output
    assert "caduca=2027-01-02" in output
    assert "registrador=Example Registrar" in output


def test_hunter_accepts_names_directly(capsys):
    hunter = DomainHunter()
    hunter.checker = FakeChecker()
    hunter.run_names([" Example ", "SECOND"], [".COM"])

    output = capsys.readouterr().out
    assert "example.com" in output
    assert "second.com" in output


def test_hunter_iter_results_reuses_normalized_inputs():
    hunter = DomainHunter()
    hunter.checker = FakeChecker()

    results = list(hunter.iter_results([" Example ", "SECOND"], [".COM", " es "]))

    assert [result.domain for result in results] == [
        "example.com",
        "example.es",
        "second.com",
        "second.es",
    ]



def test_hunter_passes_configured_executable_to_checker():
    with patch("domainhunter.hunter.AvailabilityChecker") as checker:
        DomainHunter(whois_executable="C:/Tools/whois.exe")

    checker.assert_called_once_with(whois_executable="C:/Tools/whois.exe")
