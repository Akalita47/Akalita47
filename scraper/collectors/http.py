from __future__ import annotations

import asyncio
from typing import Any

import aiohttp


DEFAULT_HEADERS = {
    "User-Agent": "GlobalIntelDesk-Ingestion/1.0",
    "Accept": "text/html,application/xml,application/rss+xml,application/json;q=0.9,*/*;q=0.8",
}


async def fetch_text(session: aiohttp.ClientSession, url: str, timeout: int = 15) -> str:
    async with session.get(url, timeout=timeout) as response:
        response.raise_for_status()
        return await response.text()


async def gather_limited(tasks: list[asyncio.Task[Any]], limit: int = 20) -> list[Any]:
    semaphore = asyncio.Semaphore(limit)

    async def _guard(task: asyncio.Task[Any]) -> Any:
        async with semaphore:
            return await task

    return await asyncio.gather(*[_guard(t) for t in tasks], return_exceptions=True)
