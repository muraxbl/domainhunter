from __future__ import annotations

from html.parser import HTMLParser
import urllib.error
import urllib.parse
import urllib.request

from .models import DomainResult, Status
from .network import urlopen


ENDPOINT = "https://nic.es/sgnd/dominio/publicBuscarDominios.action"


class EsNicClient:
    """Check .es availability through the registry's public HTTPS search."""

    def check(self, domain: str) -> DomainResult:
        name = domain.removesuffix(".es")
        query = urllib.parse.urlencode(
            {
                "tDominio.nombreDominio": name,
                "flag": "activado",
                "request_locale": "es",
            }
        )
        request = urllib.request.Request(
            f"{ENDPOINT}?{query}",
            headers={"User-Agent": "DomainHunter/0.1 (+bulk availability checker)"},
        )

        try:
            with urlopen(request, timeout=20) as response:
                encoding = response.headers.get_content_charset() or "utf-8"
                body = response.read().decode(encoding, errors="replace")
                status = parse_availability(body, domain)

                return DomainResult(
                    domain=domain,
                    status=status,
                    source="nic.es-https",
                    http_status=response.status,
                    error=None if status is not Status.UNKNOWN else "Domain row not found",
                )
        except urllib.error.HTTPError as error:
            return DomainResult(
                domain=domain,
                status=Status.UNKNOWN,
                source="nic.es-https",
                http_status=error.code,
                error=f"HTTP {error.code}",
            )
        except Exception as error:
            return DomainResult(
                domain=domain,
                status=Status.UNKNOWN,
                source="nic.es-https",
                error=str(error),
            )


def parse_availability(html: str, domain: str) -> Status:
    parser = _AvailabilityParser(domain)
    parser.feed(html)
    parser.close()
    return parser.status


class _AvailabilityParser(HTMLParser):
    def __init__(self, domain: str) -> None:
        super().__init__()
        self.domain = domain.casefold()
        self.status = Status.UNKNOWN
        self._in_row = False
        self._text: list[str] = []
        self._image_labels: list[str] = []

    def handle_starttag(
        self,
        tag: str,
        attrs: list[tuple[str, str | None]],
    ) -> None:
        if tag.casefold() == "tr":
            self._in_row = True
            self._text = []
            self._image_labels = []
            return

        if self._in_row and tag.casefold() == "img":
            values = dict(attrs)
            for name in ("title", "alt"):
                value = values.get(name)
                if value:
                    self._image_labels.append(value.casefold())

    def handle_data(self, data: str) -> None:
        if self._in_row:
            self._text.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag.casefold() != "tr" or not self._in_row:
            return

        row_text = " ".join(self._text).casefold()
        if self.domain in row_text:
            if any("no disponible" in label for label in self._image_labels):
                self.status = Status.TAKEN
            elif any("disponible" in label for label in self._image_labels):
                self.status = Status.FREE

        self._in_row = False
