from unittest.mock import Mock, patch

from domainhunter.checker import AvailabilityChecker
from domainhunter.models import DomainResult, Status


def test_checker_delegates_to_rdap():

    fake_result = DomainResult(
        domain="sercha.com",
        status=Status.FREE,
        source="rdap",
    )

    with patch("domainhunter.checker.RDAPClient") as MockRDAP:

        instance = MockRDAP.return_value
        instance.check.return_value = fake_result

        checker = AvailabilityChecker()

        result = checker.check("sercha.com")

        instance.check.assert_called_once_with("sercha.com")

        assert result.status is Status.FREE
        assert result.domain == "sercha.com"
