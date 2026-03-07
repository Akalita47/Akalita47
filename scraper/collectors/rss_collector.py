from __future__ import annotations

from collections.abc import AsyncIterator
from datetime import datetime
from email.utils import parsedate_to_datetime

import aiohttp
import feedparser

from scraper.collectors.base import BaseCollector
from scraper.collectors.http import DEFAULT_HEADERS, fetch_text
from scraper.models import RawDocument


class RSSCollector(BaseCollector):
    name = "rss"

    def __init__(self, feeds: list[str]) -> None:
        self.feeds = feeds

    async def collect(self) -> AsyncIterator[RawDocument]:
        if not self.feeds:
            return

        async with aiohttp.ClientSession(headers=DEFAULT_HEADERS) as session:
            for feed_url in self.feeds:
                try:
                    xml = await fetch_text(session, feed_url)
                    parsed = feedparser.parse(xml)
                except Exception:
                    continue

                for entry in parsed.entries:
                    published = _parse_datetime(entry.get("published"))
                    yield RawDocument(
                        source=parsed.feed.get("title", feed_url),
                        url=entry.get("link", ""),
                        title=entry.get("title"),
                        summary=entry.get("summary"),
                        body=entry.get("summary"),
                        published_at=published,
                        metadata={"collector": self.name, "feed_url": feed_url},
                    )


def _parse_datetime(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return parsedate_to_datetime(value)
    except Exception:
        return None
