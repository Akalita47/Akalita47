from __future__ import annotations

import os
from dataclasses import dataclass, field


@dataclass(slots=True)
class PollingConfig:
    interval_seconds: int = 30
    jitter_seconds: int = 5
    batch_size: int = 50


@dataclass(slots=True)
class SupabaseConfig:
    url: str = field(default_factory=lambda: os.getenv("SUPABASE_URL", ""))
    key: str = field(default_factory=lambda: os.getenv("SUPABASE_KEY", ""))
    items_table: str = field(default_factory=lambda: os.getenv("SUPABASE_ITEMS_TABLE", "intel_items"))
    clusters_table: str = field(default_factory=lambda: os.getenv("SUPABASE_CLUSTERS_TABLE", "intel_clusters"))
    alerts_table: str = field(default_factory=lambda: os.getenv("SUPABASE_ALERTS_TABLE", "intel_alerts"))


@dataclass(slots=True)
class IntelligenceConfig:
    dedup_threshold: int = 92
    cluster_threshold: int = 84
    corroboration_source_floor: int = 2
    alert_threat_threshold: float = 0.65
    alert_corroboration_threshold: float = 0.55


@dataclass(slots=True)
class CollectorConfig:
    rss_feeds: list[str] = field(default_factory=list)
    sitemaps: list[str] = field(default_factory=list)
    sections: list[str] = field(default_factory=list)
    official_alert_endpoints: list[str] = field(default_factory=list)


def _csv_env(key: str) -> list[str]:
    value = os.getenv(key, "")
    if not value:
        return []
    return [x.strip() for x in value.split(",") if x.strip()]


def load_collector_config() -> CollectorConfig:
    return CollectorConfig(
        rss_feeds=_csv_env("RSS_FEEDS"),
        sitemaps=_csv_env("SITEMAPS"),
        sections=_csv_env("SECTIONS"),
        official_alert_endpoints=_csv_env("OFFICIAL_ALERT_ENDPOINTS"),
    )
