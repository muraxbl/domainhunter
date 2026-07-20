from __future__ import annotations

from .checker import AvailabilityChecker
from .input import load_names
from .models import Status


class DomainHunter:

    def __init__(self) -> None:
        self.checker = AvailabilityChecker()

    def run(self, filename: str, tlds: list[str]) -> None:
        self.run_names(load_names(filename), tlds)

    def run_names(self, names: list[str], tlds: list[str]) -> None:
        names = [
            name.strip().lower()
            for name in names
            if name.strip()
        ]
        tlds = [
            tld.strip().lower().removeprefix(".")
            for tld in tlds
            if tld.strip()
        ]

        free = 0
        taken = 0
        unknown = 0

        for name in names:

            for tld in tlds:

                result = self.checker.check(f"{name}.{tld}")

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
