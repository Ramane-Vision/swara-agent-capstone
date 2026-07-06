# KAGGLE WRITEUP — copy/paste this into the Writeup editor
(Track: **Agents for Good**. Word count target: under 2,500. Current draft is
~950 words — you have plenty of room to expand with your own screenshots,
results, and personal notes before submitting.)

---

## Title
Swara Agent: A Multi-Agent System That Turns River Sensor Data Into Action

## Subtitle
Perception, decision, and human-in-the-loop alerting for low-cost river
pollution monitoring — built with a small team of specialist agents instead
of one giant prompt.

---

## The Problem

Urban rivers accumulate floating garbage that clogs flow and worsens local
flooding. Low-cost embedded hardware — a camera plus ultrasonic sensors on a
microcontroller — can now detect garbage accumulation automatically and
cheaply. But that only solves half the problem. Raw sensor telemetry (a
"coverage score" from a vision model, a "height ratio" from an ultrasonic
sensor) is not something a busy local environmental officer or volunteer
cleanup coordinator can act on directly. Someone still has to watch the
stream, decide what's actually significant, and turn it into a message a
human will read and act on — every hour, every day, at every monitoring
point along the river.

That gap between "sensor detected something" and "a human took the right
action" is the problem this project addresses.

## Why Agents

This is naturally a perception → decision → communication pipeline, and each
stage needs a different kind of "skill":

- **Perception** needs to validate incoming data and fuse two sensor
  readings into one classification. No language ability required — just
  correctness and speed.
- **Alerting** needs to draft calm, plain-language, non-alarmist messages
  for non-technical readers, and must *never* independently trigger a
  real-world action like dispatching a cleanup crew.
- **Reporting** needs to look across many readings and summarize a *trend*,
  which is a fundamentally different task from reacting to one reading.
- Tying these together needs an explicit, auditable **orchestrator** — not
  one opaque mega-prompt silently deciding everything.

Splitting these concerns into a small team of specialist agents means each
one can be tested, replaced, or scaled independently. For example, the
Report Agent could later use a stronger (and slower/costlier) model for
higher-quality weekly summaries, without touching the Perception Agent's
fast validate-and-classify path at all — a pattern the course's "10x agent"
material calls out directly.

## Solution & Architecture

The system has four agents plus a shared MCP layer:

1. **Perception Agent** — validates each incoming sensor packet, computes
   the fusion score (`Score = α·Coverage_camera + (1−α)·Height_ratio_sensor`,
   mirroring the real weighting used in the underlying hardware project this
   is built for), and classifies it as `normal`, `watch`, or `alert`.
2. **Coordinator Agent** — the ADK-style orchestrator. It contains no LLM
   calls itself; it is pure routing logic that decides which specialist
   agent should act next based on the Perception Agent's output. This keeps
   the control flow auditable and testable independent of any LLM's
   behavior.
3. **Alert Agent** — when a reading crosses the alert threshold, drafts a
   short, plain-language alert using a style guide loaded from an **Agent
   Skill** file (`skills/river-report-skill/SKILL.md`). The skill is only
   loaded into the prompt when actually needed (progressive disclosure),
   keeping the base system prompt lean. Two guardrails apply here: a rate
   limiter prevents alert-spam if the fusion score oscillates near the
   threshold, and any action with a physical-world consequence (like
   dispatching a cleanup crew) is always returned as
   `pending_human_approval` rather than auto-executed.
4. **Report Agent** — periodically synthesizes accumulated readings into a
   short trend summary for officials, using the same skill file's reporting
   guidance.

All of this is also exposed through a small **MCP server**
(`mcp_server/server.py`), so any MCP-compatible client — Antigravity, Claude,
Gemini CLI, or a future dashboard — can query `get_latest_reading`,
`get_detection_log`, `get_river_health_summary`, or request an action, without
needing to know anything about this codebase's internals. This is the
plug-and-play integration pattern the course's Unit 2 whitepaper describes:
standardizing access to tools/data behind one protocol instead of bespoke
integrations per client.

Security is treated as a first-class concern rather than an afterthought
(Unit 4): every sensor packet is validated against a strict schema before it
ever reaches an LLM prompt (blocking a data-poisoning / injection vector),
outbound alerts are rate-limited, and anything touching the physical world
requires explicit human sign-off.

## The Build

The system is written in Python with a Gemini-backed `LLMClient` wrapper
that gracefully degrades to a deterministic offline mode when no API key is
present — so anyone cloning the repo sees the full multi-agent reasoning
trace immediately with zero setup (`python main.py`), and can switch to real
Gemini calls just by adding a key. The MCP server uses Anthropic's official
`mcp` Python SDK (`FastMCP`) to expose tools over stdio.

A synthetic 30-reading dataset (`data/sample_sensor_stream.json`) simulates a
realistic day at two monitoring points, including a deliberate mid-stream
spike so the demo run visibly exercises every code path: normal logging,
watch-level logging, a fired alert, rate-limit suppression of repeat alerts,
and periodic report generation.

## Results

Running `python main.py` against the sample data: 30 readings processed, 1
alert correctly fired and flagged for human approval (with duplicate alerts
correctly suppressed by the rate limiter over the following two ticks), and
3 periodic health reports generated automatically. Every rejection,
classification, routing decision, and guardrail trigger is printed to the
console, making the whole decision trail auditable.

## Grounding & Motivation

The sensor-fusion approach and hardware profile in this project (camera +
dual ultrasonic sensors on a microcontroller) mirrors a real embedded
river-garbage-monitoring system currently in development as part of an
Indonesian student research program. This capstone builds the *agentic
decision and communication layer* that such a system needs on top of its raw
sensor stream — the part that turns detections into something a human can
actually act on, safely and without alert fatigue.

## What I'd Build Next

- Replace the in-memory store with Firestore and deploy the Coordinator and
  MCP server as separate Cloud Run services, triggered by real sensor
  packets over Pub/Sub.
- Add an Agent2Agent (A2A) handoff so a future "Dispatch Agent" could
  coordinate directly with a volunteer-scheduling system once a human
  approves an action.
- Add OpenTelemetry tracing across agent handoffs for the kind of trajectory
  evaluation covered in Unit 4.
