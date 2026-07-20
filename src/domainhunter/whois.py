from __future__ import annotations

import re
import socket
import subprocess
import sys

from .metadata import parse_whois_metadata
from .models import DomainResult, Status
from .parsers.factory import get_parser


# Deliberately narrow: .es must never use the portable port-43 fallback.
PORTABLE_WHOIS_SERVERS = frozenset({"whois.nic.io"})


class WhoisClient:
    def __init__(self, executable: str | None = None) -> None:
        self.executable = executable

    def query_portable(self, domain: str, server: str) -> str:
        chunks: list[bytes] = []
        received = 0
        max_response_bytes = 2 * 1024 * 1024
        wire_domain = domain.encode("idna").decode("ascii")
        if re.fullmatch(r"[A-Za-z0-9.-]{1,253}", wire_domain) is None:
            raise ValueError("invalid WHOIS domain")

        with socket.create_connection((server, 43), timeout=20) as connection:
            connection.settimeout(20)
            connection.sendall(f"{wire_domain}\r\n".encode("ascii"))

            while received < max_response_bytes:
                chunk = connection.recv(
                    min(65536, max_response_bytes - received)
                )
                if not chunk:
                    break
                chunks.append(chunk)
                received += len(chunk)

        return b"".join(chunks).decode("utf-8", errors="replace")

    def query(self, domain: str, server: str | None = None) -> str:
        if self.executable is not None:
            # Windows WHOIS clients do not share a standard server flag.
            command = [self.executable, domain]
        else:
            command = ["whois"]
            if server is not None:
                command.extend(["-h", server])
            command.append(domain)

        try:
            run_options: dict[str, object] = {
                "capture_output": True,
                "text": True,
                "timeout": 20,
            }
            if sys.platform == "win32":
                run_options["creationflags"] = subprocess.CREATE_NO_WINDOW
            result = subprocess.run(command, **run_options)
        except FileNotFoundError:
            if server not in PORTABLE_WHOIS_SERVERS:
                raise
            return self.query_portable(domain, server)

        return result.stdout + result.stderr

    def check(self, domain: str, server: str | None = None) -> DomainResult:
        try:
            output = self.query(domain, server=server)
        except FileNotFoundError:
            return DomainResult(
                domain=domain,
                status=Status.UNKNOWN,
                source="whois",
                error=(
                    f"Configured WHOIS executable not found: {self.executable}"
                    if self.executable
                    else "WHOIS executable not found and no safe fallback is configured"
                ),
            )
        except subprocess.TimeoutExpired:
            return DomainResult(
                domain=domain,
                status=Status.UNKNOWN,
                source="whois",
                error="WHOIS query timed out",
            )
        except (TimeoutError, socket.timeout):
            return DomainResult(
                domain=domain,
                status=Status.UNKNOWN,
                source="whois",
                error="WHOIS fallback query timed out",
            )
        except OSError as error:
            return DomainResult(
                domain=domain,
                status=Status.UNKNOWN,
                source="whois",
                error=f"WHOIS connection failed: {error}",
            )
        except ValueError:
            return DomainResult(
                domain=domain,
                status=Status.UNKNOWN,
                source="whois",
                error="Invalid domain for WHOIS fallback",
            )

        tld = domain.rsplit(".", 1)[1].lower()
        parser = get_parser(tld)
        status = parser(output)
        metadata = parse_whois_metadata(output)

        return DomainResult(
            domain=domain,
            status=status,
            source="whois",
            **metadata,
        )
