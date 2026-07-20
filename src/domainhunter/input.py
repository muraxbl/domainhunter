from pathlib import Path


def parse_names(text: str) -> list[str]:
    """Parse domain labels pasted by the user or loaded from a text file."""
    result: list[str] = []

    for line in text.splitlines():
        line = line.strip().lower()

        if not line or line.startswith("#"):
            continue

        for name in line.replace(",", " ").replace(";", " ").split():
            if name:
                result.append(name)

    return result


def load_names(path: str) -> list[str]:
    return parse_names(Path(path).read_text(encoding="utf-8-sig"))
