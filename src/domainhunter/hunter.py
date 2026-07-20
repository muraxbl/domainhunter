from __future__ import annotations

from collections.abc import Iterator

from .checker import AvailabilityChecker
from .input import load_names
from .models import DomainResult, Status


def normalize_names(names: list[str]) -> list[str]:
    return [name.strip().lower() for name in names if name.strip()]


def normalize_tlds(tlds: list[str]) -> list[str]:
    return [
        tld.strip().lower().removeprefix(".")
        for tld in tlds
        if tld.strip().removeprefix(".")
    ]


class DomainHunter:

    def __init__(self, whois_executable: str | None = None) -> None:
        self.checker = AvailabilityChecker(whois_executable=whois_executable)

    def run(self, filename: str, tlds: list[str]) -> None:
        self.run_names(load_names(filename), tlds)

    def iter_results(
        self,
        names: list[str],
        tlds: list[str],
    ) -> Iterator[DomainResult]:
        for name in normalize_names(names):
            for tld in normalize_tlds(tlds):
                yield self.checker.check(f"{name}.{tld}")

    def run_names(self, names: list[str], tlds: list[str]) -> None:
        free = 0
        taken = 0
        unknown = 0

        for result in self.iter_results(names, tlds):
            if result.status is Status.FREE:
                icon = "🟢"
                free += 1

            elif result.status is Status.TAKEN:
                icon = "🔴"
                taken += 1

            else:
                icon = "🟡"
                unknown += 1

            print(
                f"{icon} "
                f"{result.domain:<35}"
                f"{result.status.value:<8}"
                f"{result.source:<14}"
                f"alta={result.registered_at or '-':<10} "
                f"caduca={result.expires_at or '-':<10}"
                + (f" registrador={result.registrar}" if result.registrar else "")
            )

        print()
        print("-" * 60)
        print(f"FREE    : {free}")
        print(f"TAKEN   : {taken}")
        print(f"UNKNOWN : {unknown}")
