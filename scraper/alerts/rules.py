from __future__ import annotations

from datetime import UTC, datetime

from scraper.config.settings import IntelligenceConfig
from scraper.models import Alert, EventCluster


SEVERITY_THRESHOLDS = [
    (0.85, "critical"),
    (0.70, "high"),
    (0.55, "medium"),
    (0.0, "low"),
]


def build_alerts(clusters: list[EventCluster], cfg: IntelligenceConfig) -> list[Alert]:
    alerts: list[Alert] = []
    for cluster in clusters:
        if cluster.threat_score < cfg.alert_threat_threshold:
            continue
        if cluster.corroboration_score < cfg.alert_corroboration_threshold:
            continue
        if cluster.source_count < cfg.corroboration_source_floor:
            continue

        combined = cluster.threat_score * 0.6 + cluster.corroboration_score * 0.4
        severity = _severity(combined)
        rationale = (
            f"Threat={cluster.threat_score:.2f}; corroboration={cluster.corroboration_score:.2f}; "
            f"sources={cluster.source_count}; category={cluster.category}"
        )
        alerts.append(
            Alert(
                cluster_id=cluster.cluster_id,
                title=cluster.representative_title,
                severity=severity,
                rationale=rationale,
                source_count=cluster.source_count,
                corroboration_score=cluster.corroboration_score,
                threat_score=cluster.threat_score,
                created_at=datetime.now(UTC),
            )
        )
    return alerts


def _severity(score: float) -> str:
    for threshold, label in SEVERITY_THRESHOLDS:
        if score >= threshold:
            return label
    return "low"
