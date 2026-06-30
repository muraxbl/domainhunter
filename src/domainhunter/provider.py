from __future__ import annotations

from abc import ABC
from abc import abstractmethod

from .models import DomainResult


class AvailabilityProvider(ABC):

    @abstractmethod
    def check(self, domain: str) -> DomainResult:
        raise NotImplementedError
