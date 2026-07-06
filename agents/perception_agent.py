"""
perception_agent.py
--------------------
Ingests a raw sensor packet (camera coverage + dual-ultrasonic height
ratio, matching the real Swara hardware's sensor-fusion formula:

    Score = alpha * Coverage_camera + (1 - alpha) * Height_ratio_sensor

turns it into a validated, classified SensorReading, and hands it to the
Coordinator Agent. This agent owns exactly one job (perception ->
classification) so it can be tested, swapped, or scaled independently
of the decision-making logic in coordinator.py.
"""

from __future__ import annotations
from agents.store import SensorReading
from security.guardrails import validate_sensor_packet, ValidationError

ALPHA = 0.6  # weighting between camera coverage and ultrasonic height ratio

WATCH_THRESHOLD = 0.45
ALERT_THRESHOLD = 0.70


def classify_severity(fusion_score: float) -> str:
    if fusion_score >= ALERT_THRESHOLD:
        return "alert"
    if fusion_score >= WATCH_THRESHOLD:
        return "watch"
    return "normal"


class PerceptionAgent:
    name = "PerceptionAgent"

    def process(self, packet: dict) -> SensorReading | None:
        try:
            validate_sensor_packet(packet)
        except ValidationError as e:
            print(f"[{self.name}] REJECTED packet: {e}")
            return None

        fusion_score = (
            ALPHA * packet["coverage_camera"]
            + (1 - ALPHA) * packet["height_ratio_sensor"]
        )
        severity = classify_severity(fusion_score)

        reading = SensorReading(
            timestamp=packet["timestamp"],
            location=packet["location"],
            coverage_camera=packet["coverage_camera"],
            height_ratio_sensor=packet["height_ratio_sensor"],
            fusion_score=round(fusion_score, 3),
            severity=severity,
        )
        print(
            f"[{self.name}] {reading.timestamp} @ {reading.location} "
            f"-> fusion_score={reading.fusion_score} severity={severity.upper()}"
        )
        return reading
