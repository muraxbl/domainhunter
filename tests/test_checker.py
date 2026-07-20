import pytest
from unittest.mock import patch

from domainhunter.checker import AvailabilityChecker
from domainhunter.models import DomainResult, Status


@pytest.mark.parametrize("tld", ["com", "net", "org", "app", "dev"])
def test_checker_delegates_rdap_tlds_to_rdap(tld):

    fake_result = DomainResult(
        domain=f"sercha.{tld}",
        status=Status.FREE,
        source="rdap",
    )

    with (
        patch("domainhunter.checker.lookup", return_value="https://rdap.example"),
        patch("domainhunter.checker.RDAPClient") as MockRDAP,
    ):

        instance = MockRDAP.return_value
        instance.check.return_value = fake_result

        checker = AvailabilityChecker()

        result = checker.check(f"sercha.{tld}")

        instance.check.assert_called_once_with(
            f"sercha.{tld}",
            server="https://rdap.example",
        )

        assert result.status is Status.FREE
        assert result.domain == f"sercha.{tld}"


@pytest.mark.parametrize("tld", ["io"])
def test_checker_delegates_non_rdap_tlds_to_whois(tld):
    fake_result = DomainResult(
        domain=f"sercha.{tld}",
        status=Status.UNKNOWN,
        source="whois",
    )

    with (
        patch("domainhunter.checker.lookup", return_value=None),
        patch("domainhunter.checker.WhoisClient") as MockWhois,
    ):
        instance = MockWhois.return_value
        instance.check.return_value = fake_result

        checker = AvailabilityChecker()

        result = checker.check(f"sercha.{tld}")

        instance.check.assert_called_once_with(
            f"sercha.{tld}", server="whois.nic.io"
        )

        assert result.source == "whois"


def test_checker_delegates_es_to_https_registry_client():
    fake_result = DomainResult(
        domain="sercha.es",
        status=Status.TAKEN,
        source="nic.es-https",
    )

    with patch("domainhunter.checker.EsNicClient") as MockEsNic:
        instance = MockEsNic.return_value
        instance.check.return_value = fake_result

        checker = AvailabilityChecker()
        result = checker.check("sercha.es")

    instance.check.assert_called_once_with("sercha.es")
    assert result.source == "nic.es-https"

def test_checker_returns_unknown_when_bootstrap_download_fails():
    with patch(
        "domainhunter.checker.lookup",
        side_effect=OSError("certificate verify failed"),
    ):
        result = AvailabilityChecker().check("sercha.com")

    assert result.status is Status.UNKNOWN
    assert result.source == "bootstrap"
    assert result.error == "certificate verify failed"



def test_checker_passes_configured_executable_to_whois_client():
    with patch("domainhunter.checker.WhoisClient") as whois_client:
        AvailabilityChecker(whois_executable="C:/Tools/whois.exe")

    whois_client.assert_called_once_with(executable="C:/Tools/whois.exe")
