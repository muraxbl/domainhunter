from domainhunter.gui_support import format_summary, merge_tlds, parse_tlds, result_values
from domainhunter.models import DomainResult, Status


def test_parse_tlds_normalizes_and_deduplicates():
    assert parse_tlds(".COM, es; io com") == ["com", "es", "io"]


def test_merge_tlds_keeps_checkbox_order_and_custom_values():
    assert merge_tlds(["com", "es"], ".dev, com") == ["com", "es", "dev"]


def test_result_values_formats_missing_metadata():
    result = DomainResult(
        domain="example.com",
        status=Status.FREE,
        source="rdap",
    )

    assert result_values(result) == (
        "example.com",
        "FREE",
        "rdap",
        "-",
        "-",
        "-",
        "",
    )


def test_format_summary_uses_all_status_counts():
    counts = {
        Status.FREE: 2,
        Status.TAKEN: 1,
        Status.UNKNOWN: 3,
    }

    assert format_summary(6, 10, counts) == (
        "Comprobados: 6/10  |  Libres: 2  |  "
        "Registrados: 1  |  Desconocidos: 3"
    )
