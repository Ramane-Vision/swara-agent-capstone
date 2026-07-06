"""
report_agent.py
---------------
Synthesizes accumulated sensor readings into a periodic (e.g. daily)
human-readable summary for environmental officers who don't have time
to watch raw camera/sensor feeds all day -- this is the core "Agents
for Good" value proposition: turning a stream of embedded-sensor data
into a decision-ready briefing.
"""

from __future__ import annotations
from pathlib import Path

from agents.llm_client import LLMClient
from agents.store import Store

SKILL_PATH = Path(__file__).parent.parent / "skills" / "river-report-skill" / "SKILL.md"


class ReportAgent:
    name = "ReportAgent"

    def __init__(self, llm: LLMClient) -> None:
        self.llm = llm

    def generate(self, store: Store) -> dict:
        summary = store.health_summary()
        skill_guidance = SKILL_PATH.read_text(encoding="utf-8")

        narrative = self.llm.generate(
            system_prompt=(
                "You are a reporting assistant for a river-pollution "
                "monitoring system, writing for non-technical local "
                "officials. Follow this style guide:\n" + skill_guidance
            ),
            user_prompt=(
                f"Readings collected: {summary.get('n_readings')}\n"
                f"Average fusion score: {summary.get('avg_fusion_score')}\n"
                f"Peak fusion score: {summary.get('max_fusion_score')}\n"
                f"Alerts fired this period: {summary.get('n_alerts_fired')}\n"
                "Write a short (3-4 sentence) plain-language summary."
            ),
        )

        report = {**summary, "narrative": narrative}
        store.add_report(report)
        print(f"[{self.name}] Report generated:\n{narrative}")
        return report
