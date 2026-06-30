from __future__ import annotations

import argparse

from .hunter import DomainHunter


def main() -> None:
    parser = argparse.ArgumentParser(
        prog="domainhunter",
        description="Bulk domain availability checker",
    )

    parser.add_argument(
        "file",
        help="Text file containing one domain name per line",
    )

    parser.add_argument(
        "--tlds",
        nargs="+",
        required=True,
        help="TLDs to check (example: com io app dev)",
    )

    args = parser.parse_args()

    hunter = DomainHunter()
    hunter.run(args.file, args.tlds)


if __name__ == "__main__":
    main()
