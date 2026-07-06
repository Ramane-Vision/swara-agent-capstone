"""
main.py
-------
CLI demo entrypoint for the capstone. Streams the sample sensor data
(data/sample_sensor_stream.json) through the multi-agent system so you
can see, turn by turn, how Perception -> Coordinator -> (Alert |
Report) agents reason and act.

Run:
    python main.py

Works fully offline (no API key needed) thanks to llm_client.py's
demo-safe fallback. Set GOOGLE_API_KEY in your environment (see
.env.example) to have the Alert/Report agents use real Gemini calls
instead of the offline template.
"""

from __future__ import annotations
import json
import time

from agents.coordinator import Coordinator
from agents.store import GLOBAL_STORE
from agents.llm_client import LLMClient


def main() -> None:
    llm = LLMClient()
    mode = "ONLINE (Gemini API)" if llm.online else "OFFLINE (demo fallback)"
    print("=" * 70)
    print(f" Swara Agent Capstone -- Multi-Agent River Monitoring Demo")
    print(f" LLM mode: {mode}")
    print("=" * 70)

    coordinator = Coordinator(store=GLOBAL_STORE, llm=llm)

    with open("data/sample_sensor_stream.json", "r", encoding="utf-8") as f:
        stream = json.load(f)

    for i, packet in enumerate(stream, start=1):
        print(f"\n--- tick {i}/{len(stream)} ---")
        coordinator.handle_packet(packet)
        time.sleep(0.02)  # tiny pause for readability if piped to a terminal

    print("\n" + "=" * 70)
    print(" Final river health summary:")
    print(json.dumps(GLOBAL_STORE.health_summary(), indent=2))
    print(f" Total alerts fired: {len(GLOBAL_STORE.alerts)}")
    print(f" Total reports generated: {len(GLOBAL_STORE.reports)}")
    print("=" * 70)


if __name__ == "__main__":
    main()
