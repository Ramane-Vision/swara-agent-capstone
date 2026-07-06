"""
mcp_server/server.py
---------------------
Exposes this project's data and actions as an MCP (Model Context
Protocol) server, so ANY MCP-compatible client -- Antigravity, Claude,
Gemini CLI, a custom dashboard -- can query the river-monitoring system
and (with guardrails) request actions, without needing to know this
codebase's internals.

This is the "MCP Server" pillar from the evaluation rubric: it
standardizes access to the system's tools/data behind a single
plug-and-play interface instead of bespoke integrations per client.

Run with:
    python -m mcp_server.server
Then connect any MCP client (e.g. Antigravity's MCP settings, or the
Claude/Gemini CLI) pointing at this stdio server.
"""

from __future__ import annotations
import json

from mcp.server.fastmcp import FastMCP

from agents.store import GLOBAL_STORE
from security.guardrails import requires_human_approval

mcp = FastMCP("swara-river-monitor")


@mcp.tool()
def get_latest_reading() -> str:
    """Get the most recent sensor-fusion reading from the river monitor."""
    reading = GLOBAL_STORE.latest_reading()
    if reading is None:
        return json.dumps({"status": "no_data"})
    return json.dumps(reading.__dict__)


@mcp.tool()
def get_detection_log(n: int = 10) -> str:
    """Get the last N sensor-fusion readings (default 10)."""
    readings = GLOBAL_STORE.recent_readings(n)
    return json.dumps([r.__dict__ for r in readings])


@mcp.tool()
def get_river_health_summary() -> str:
    """Get an aggregate health summary (avg/max fusion score, alert count)."""
    return json.dumps(GLOBAL_STORE.health_summary())


@mcp.tool()
def request_action(action_name: str, location: str) -> str:
    """
    Request a real-world action (e.g. 'dispatch_cleanup_crew').
    Physical-world actions are NEVER auto-executed here -- they are
    returned as 'pending_human_approval' per the project's security
    guardrails (see security/guardrails.py).
    """
    if requires_human_approval(action_name):
        return json.dumps({
            "action": action_name,
            "location": location,
            "status": "pending_human_approval",
            "note": "This action affects the physical world and requires "
                    "a human operator to confirm before dispatch.",
        })
    return json.dumps({
        "action": action_name,
        "location": location,
        "status": "not_recognized",
    })


if __name__ == "__main__":
    mcp.run(transport="stdio")
