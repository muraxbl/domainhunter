from pathlib import Path


def load_names(path: str) -> list[str]:

    result: list[str] = []

    for line in Path(path).read_text(encoding="utf8").splitlines():

        line = line.strip().lower()

        if not line:
            continue

        if line.startswith("#"):
            continue

        result.append(line)

    return result
