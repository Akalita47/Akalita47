from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any


@dataclass(slots=True)
class RawDocument:
    source: str
    url: str
    title: str | None = None
    summary: str | None = None
    body: str | None = None
    published_at: datetime | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class NormalizedItem:
    source: str
    canonical_url: str
    title: str
    summary: str
    body: str
    published_at: datetime | None
    ingested_at: datetime
    category: str
    threat_score: float
    credibility_score: float
    corroboration_score: float
    geolocations: list[str]
    cluster_id: str | None = None
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(slots=True)
class EventCluster:
    cluster_id: str
    representative_title: str
    category: str
    first_seen_at: datetime
    last_seen_at: datetime
    threat_score: float
    credibility_score: float
    corroboration_score: float
    source_count: int
    article_count: int
    geolocations: list[str]
    article_urls: list[str]


@dataclass(slots=True)
class Alert:
    cluster_id: str
    title: str
    severity: str
    rationale: str
    source_count: int
    corroboration_score: float
    threat_score: float
    created_at: datetime
