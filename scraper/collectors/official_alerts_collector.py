from __future__ import annotations

import json
from collections.abc import AsyncIterator
from datetime import datetime

import aiohttp
import feedparser

from scraper.collectors.base import BaseCollector
from scraper.collectors.http import DEFAULT_HEADERS
from scraper.models import RawDocument


class OfficialAlertsCollector(BaseCollector):
    name = "official_alerts"

    def __init__(self, endpoints: list[str]) -> None:
        self.endpoints = endpoints

    async def collect(self) -> AsyncIterator[RawDocument]:
        if not self.endpoints:
            return

        async with aiohttp.ClientSession(headers=DEFAULT_HEADERS) as session:
            for endpoint in self.endpoints:
                try:
                    async with session.get(endpoint, timeout=20) as response:
                        response.raise_for_status()
                        content_type = response.headers.get("Content-Type", "")
                        payload = await response.text()
                except Exception:
                    continue

                if "json" in content_type:
                    for doc in _parse_json_payload(payload, endpoint):
                        yield doc
                else:
                    parsed = feedparser.parse(payload)
                    for entry in parsed.entries:
                        published = _parse_iso(entry.get("published"))
                        yield RawDocument(
                            source=parsed.feed.get("title", endpoint),
                            url=entry.get("link", endpoint),
                            title=entry.get("title"),
                            summary=entry.get("summary"),
                            body=entry.get("summary"),
                            published_at=published,
                            metadata={"collector": self.name, "official_endpoint": endpoint},
                        )


def _parse_json_payload(payload: str, endpoint: str) -> list[RawDocument]:
    try:
        data = json.loads(payload)
    except json.JSONDecodeError:
        return []

    if isinstance(data, dict):
        entries = data.get("items") or data.get("alerts") or []
    else:
        entries = data

    docs: list[RawDocument] = []
    for entry in entries:
        if not isinstance(entry, dict):
            continue
        url = entry.get("url") or entry.get("link") or endpoint
        docs.append(
            RawDocument(
                source=entry.get("source", endpoint),
                url=url,
                title=entry.get("title"),
                summary=entry.get("summary") or entry.get("description"),
                body=entry.get("body") or entry.get("description"),
                published_at=_parse_iso(entry.get("published_at") or entry.get("published")),
                metadata={"collector": "official_alerts", "official_endpoint": endpoint},
            )
        )
    return docs


def _parse_iso(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        return datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return None
