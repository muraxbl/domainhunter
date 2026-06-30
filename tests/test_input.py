from pathlib import Path

from domainhunter.input import load_names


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
