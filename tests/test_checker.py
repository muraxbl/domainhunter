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

        instance.check.assert_called_once_with(f"sercha.{tld}")

        assert result.status is Status.FREE
        assert result.domain == f"sercha.{tld}"


@pytest.mark.parametrize("tld", ["io", "es"])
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

        if tld == "es":
            instance.check.assert_called_once_with(
                f"sercha.{tld}",
                server="whois.nic.es",
            )
        else:
            instance.check.assert_called_once_with(f"sercha.{tld}", server=None)

        assert result.source == "whois"
