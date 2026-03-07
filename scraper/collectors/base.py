from __future__ import annotations

import abc
from collections.abc import AsyncIterator

from scraper.models import RawDocument


class BaseCollector(abc.ABC):
    name: str = "base"

    @abc.abstractmethod
    async def collect(self) -> AsyncIterator[RawDocument]:
        raise NotImplementedError
