from __future__ import annotations

import argparse

from . import __version__
from .hunter import DomainHunter


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(
        prog="domainhunter",
        description="Bulk domain availability checker",
    )

    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
    )

    parser.add_argument(
        "file",
        nargs="?",
        help="Text file containing one domain name per line",
    )

    parser.add_argument(
        "--names",
        nargs="+",
        metavar="NAME",
        help="Domain names to check directly, without TLDs",
    )

    parser.add_argument(
        "--tlds",
        nargs="+",
        required=True,
        help="TLDs to check (example: com io app dev)",
    )

    args = parser.parse_args(argv)

    if args.file is None and args.names is None:
        parser.error("provide a file or --names")
    if args.file is not None and args.names is not None:
        parser.error("file and --names cannot be used together")

    hunter = DomainHunter()
    if args.names is not None:
        hunter.run_names(args.names, args.tlds)
    else:
        hunter.run(args.file, args.tlds)


if __name__ == "__main__":
    main()
