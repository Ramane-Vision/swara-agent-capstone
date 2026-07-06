"""
alert_agent.py
--------------
Drafts and (in production) dispatches a human-readable alert when the
Coordinator decides a reading crossed the "alert" threshold.

Demonstrates:
  - agent skill loading (progressive disclosure): the drafting style
    guide lives in skills/river-report-skill/SKILL.md and is only read
    into the prompt when an alert actually needs drafting, not on every
    turn -- this is the "avoid context rot" pattern from Unit 3.
  - security guardrails: rate limiting + human-in-the-loop gate for any
    action that would trigger a physical-world side effect.
"""

from __future__ import annotations
from pathlib import Path

from agents.llm_client import LLMClient
from agents.store import SensorReading
from security.guardrails import RateLimiter, requires_human_approval

SKILL_PATH = Path(__file__).parent.parent / "skills" / "river-report-skill" / "SKILL.md"


class AlertAgent:
    name = "AlertAgent"

    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm
        # Max 1 alert per location per 60s of simulated/real time -- prevents
        # notification spam if the fusion score oscillates near the threshold.
        self.rate_limiter = RateLimiter(max_events=1, per_seconds=60)

    def _load_skill_guidance(self) -> str:
        """Progressive disclosure: only load the skill file's drafting
        rules when we are actually about to draft an alert."""
        return SKILL_PATH.read_text(encoding="utf-8")

    def handle(self, reading: SensorReading) -> dict | None:
        if reading.severity != "alert":
            return None

        if not self.rate_limiter.allow():
            print(f"[{self.name}] Suppressed duplicate alert (rate limit) "
                  f"for {reading.location}")
            return None

        skill_guidance = self._load_skill_guidance()
        draft = self.llm.generate(
            system_prompt=(
                "You are an alert-drafting assistant for a river-pollution "
                "monitoring system. Follow this style guide:\n" + skill_guidance
            ),
            user_prompt=(
                f"Location: {reading.location}\n"
                f"Timestamp: {reading.timestamp}\n"
                f"Fusion score: {reading.fusion_score} (threshold exceeded)\n"
                "Draft a short alert message for the local environmental team."
            ),
        )

        action = "dispatch_cleanup_crew"
        needs_human = requires_human_approval(action)

        alert = {
            "location": reading.location,
            "timestamp": reading.timestamp,
            "fusion_score": reading.fusion_score,
            "message": draft,
            "action_recommended": action,
            "status": "pending_human_approval" if needs_human else "auto_dispatched",
        }

        print(f"[{self.name}] Draft ready. Status: {alert['status']}")
        print(f"[{self.name}] Message: {alert['message']}")
        if needs_human:
            print(f"[{self.name}] >> Waiting for human confirmation before "
                  f"dispatching '{action}' (physical-world action guardrail)")

        return alert
