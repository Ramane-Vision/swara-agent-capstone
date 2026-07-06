"""
store.py
--------
A tiny in-memory "state store" shared by all agents and by the MCP server.

In a production deployment this would be swapped for a real database
(e.g. Firestore / Cloud SQL) — see docs/architecture.md for the
deployability notes. Keeping it in-memory here makes the capstone demo
runnable instantly with `python main.py`, with no cloud account needed.
"""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Literal

Severity = Literal["normal", "watch", "alert"]


@dataclass
class SensorReading:
    timestamp: str
    location: str
    coverage_camera: float      # 0.0 - 1.0, YOLOv8+SAHI garbage coverage estimate
    height_ratio_sensor: float  # 0.0 - 1.0, dual JSN-SR04T ultrasonic height ratio
    fusion_score: float         # alpha * coverage + (1 - alpha) * height_ratio
    severity: Severity


class Store:
    def __init__(self) -> None:
        self.readings: list[SensorReading] = []
        self.alerts: list[dict] = []
        self.reports: list[dict] = []

    def add_reading(self, reading: SensorReading) -> None:
        self.readings.append(reading)

    def add_alert(self, alert: dict) -> None:
        self.alerts.append(alert)

    def add_report(self, report: dict) -> None:
        self.reports.append(report)

    def latest_reading(self) -> SensorReading | None:
        return self.readings[-1] if self.readings else None

    def recent_readings(self, n: int = 20) -> list[SensorReading]:
        return self.readings[-n:]

    def health_summary(self) -> dict:
        if not self.readings:
            return {"status": "no_data"}
        scores = [r.fusion_score for r in self.readings]
        return {
            "n_readings": len(self.readings),
            "avg_fusion_score": round(sum(scores) / len(scores), 3),
            "max_fusion_score": round(max(scores), 3),
            "n_alerts_fired": len(self.alerts),
            "last_updated": self.readings[-1].timestamp,
        }


# A single shared instance, used by main.py (CLI demo) and mcp_server/server.py
GLOBAL_STORE = Store()
