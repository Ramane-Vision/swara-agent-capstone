"""
guardrails.py
-------------
Security & reliability pillar for the capstone (per course Unit 4:
"Vibe Coding Agent Security and Evaluation").

Three concrete guardrails are implemented here, each mapped to a real
failure mode this system could otherwise have:

1. validate_sensor_packet()
   Rejects malformed / out-of-range sensor input BEFORE it ever reaches
   an agent or an LLM prompt. This blocks a classic prompt-injection /
   data-poisoning vector: a corrupted or spoofed ESP32-S3 packet trying
   to smuggle instructions into a field that later gets interpolated
   into an LLM prompt.

2. RateLimiter
   Prevents alert-spam: if the fusion score oscillates around the
   threshold, the Alert Agent could otherwise fire a notification every
   few seconds. This caps real-world side effects (SMS / webhook calls)
   to a sane frequency.

3. requires_human_approval()
   Any action that would trigger a PHYSICAL side effect (e.g. dispatching
   a cleanup crew, or in a future version, commanding a river-skimmer
   robot) is flagged for human-in-the-loop confirmation rather than fired
   autonomously. This is the "Effective Trust" pattern from the Unit 4
   whitepaper: agents may recommend, but humans confirm high-stakes actions.
"""

from __future__ import annotations
import time


class ValidationError(Exception):
    pass


def validate_sensor_packet(packet: dict) -> None:
    required_fields = {"timestamp", "location", "coverage_camera", "height_ratio_sensor"}
    missing = required_fields - packet.keys()
    if missing:
        raise ValidationError(f"Missing fields in sensor packet: {missing}")

    for field_name in ("coverage_camera", "height_ratio_sensor"):
        value = packet[field_name]
        if not isinstance(value, (int, float)):
            raise ValidationError(f"{field_name} must be numeric, got {type(value)}")
        if not (0.0 <= value <= 1.0):
            raise ValidationError(f"{field_name}={value} out of valid range [0, 1]")

    if not isinstance(packet["location"], str) or len(packet["location"]) > 100:
        raise ValidationError("location field invalid or suspiciously long")


class RateLimiter:
    """Simple sliding-window rate limiter for outbound alerts."""

    def __init__(self, max_events: int, per_seconds: float) -> None:
        self.max_events = max_events
        self.per_seconds = per_seconds
        self._events: list[float] = []

    def allow(self) -> bool:
        now = time.time()
        self._events = [t for t in self._events if now - t < self.per_seconds]
        if len(self._events) < self.max_events:
            self._events.append(now)
            return True
        return False


def requires_human_approval(action: str) -> bool:
    """Actions with real-world physical/financial consequences require
    a human to confirm before execution."""
    physical_actions = {"dispatch_cleanup_crew", "trigger_skimmer_robot"}
    return action in physical_actions
