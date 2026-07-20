from pathlib import Path

from domainhunter.input import load_names, parse_names


def test_load_names(tmp_path: Path):

    f = tmp_path / "domains.txt"

    f.write_text(
        """
# comentario

Sercha

topia

  vexa

""",
        encoding="utf8",
    )

    assert load_names(str(f)) == [
        "sercha",
        "topia",
        "vexa",
    ]


def test_parse_names_accepts_pasted_lists():
    assert parse_names("Uno, DOS; tres\n# comentario\ncuatro") == [
        "uno",
        "dos",
        "tres",
        "cuatro",
    ]


def test_load_names_accepts_utf8_bom(tmp_path: Path):
    names = tmp_path / "bom.txt"
    names.write_text("\ufeffEjemplo\n", encoding="utf-8")

    assert load_names(str(names)) == ["ejemplo"]
