from unittest.mock import patch

import pytest

from domainhunter.cli import main


def test_cli_accepts_names_directly():
    with patch("domainhunter.cli.DomainHunter") as MockHunter:
        main([
            "--names",
            "Dominio1",
            "dominio2",
            "dominio3",
            "--tlds",
            "com",
            "net",
            "es",
        ])

    instance = MockHunter.return_value
    instance.run_names.assert_called_once_with(
        ["Dominio1", "dominio2", "dominio3"],
        ["com", "net", "es"],
    )
    instance.run.assert_not_called()


def test_cli_keeps_file_usage():
    with patch("domainhunter.cli.DomainHunter") as MockHunter:
        main(["domains.txt", "--tlds", "com", "es"])

    instance = MockHunter.return_value
    instance.run.assert_called_once_with("domains.txt", ["com", "es"])
    instance.run_names.assert_not_called()


@pytest.mark.parametrize(
    "arguments",
    [
        ["--tlds", "com"],
        ["domains.txt", "--names", "dominio1", "--tlds", "com"],
    ],
)
def test_cli_requires_exactly_one_name_source(arguments):
    with pytest.raises(SystemExit) as error:
        main(arguments)

    assert error.value.code == 2
