from __future__ import annotations

from dataclasses import asdict

from supabase import Client, create_client

from scraper.config.settings import SupabaseConfig
from scraper.models import Alert, EventCluster, NormalizedItem


class SupabaseStore:
    def __init__(self, config: SupabaseConfig) -> None:
        self.config = config
        self.client: Client | None = None
        if config.url and config.key:
            self.client = create_client(config.url, config.key)

    def save_items(self, items: list[NormalizedItem]) -> None:
        if not self.client or not items:
            return
        payload = [asdict(item) for item in items]
        self.client.table(self.config.items_table).upsert(payload).execute()

    def save_clusters(self, clusters: list[EventCluster]) -> None:
        if not self.client or not clusters:
            return
        payload = [asdict(cluster) for cluster in clusters]
        self.client.table(self.config.clusters_table).upsert(payload).execute()

    def save_alerts(self, alerts: list[Alert]) -> None:
        if not self.client or not alerts:
            return
        payload = [asdict(alert) for alert in alerts]
        self.client.table(self.config.alerts_table).upsert(payload).execute()
