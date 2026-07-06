# Video Script (target: 4:30–5:00 total)

Practical tips before recording:
- Record your screen (terminal running `python main.py`, plus the README's
  mermaid diagram rendered on GitHub) while you talk over it.
- You can use OBS Studio, Loom, or even your phone's screen recorder.
- Upload to YouTube as **Public or Unlisted** (must be viewable without
  login) and paste the link into the Writeup's Media Gallery.
- Speak in whichever language you're most comfortable and clear in —
  Indonesian is fine, judges just need clarity, not English specifically.

---

### [0:00–0:45] Problem Statement
"Rivers running through dense cities collect floating garbage that clogs
flow and worsens flooding. Cheap embedded sensors — a camera plus
ultrasonic sensors — can now detect this automatically. But raw sensor data
isn't something a busy environmental officer can act on directly. Someone
still has to watch the stream, decide what matters, and turn it into a
message a human will actually read. That's the gap I'm closing."

*(Show: a slide or diagram of a river monitoring point / the sensor
hardware concept.)*

### [0:45–1:30] Why Agents
"This is a perception-decision-communication pipeline, and each stage needs
a different skill. A Perception agent just validates and classifies data —
no language skill needed. An Alert agent needs to write calm, clear
messages for non-technical readers, and must never trigger a real-world
action on its own. A Report agent needs to summarize a trend across many
readings, not just react to one. Splitting these into separate agents means
I can test, swap, or scale each one independently — instead of one giant
prompt trying to do everything at once."

### [1:30–2:30] Architecture
"Here's the architecture." *(Show the mermaid diagram from the README.)*
"Sensor packets come in, the Perception Agent validates and fuses them into
a severity score. The Coordinator — an ADK-style orchestrator with no LLM
calls of its own, just routing logic — decides whether to call the Alert
Agent or the Report Agent. Both of those load a shared 'skill' file with
drafting style guidance, but only when they actually need to draft
something — that's the progressive-disclosure pattern from the course. And
everything is also exposed through an MCP server, so any MCP client like
Antigravity or Claude can query the system's data directly."

### [2:30–3:00] Security
"Three guardrails matter here: every sensor packet is validated before it
ever reaches a prompt, which blocks malformed or spoofed data. Alerts are
rate-limited so a flickering sensor reading can't spam notifications. And
critically — any action that would affect the physical world, like
dispatching a cleanup crew, always requires human approval. The agent
recommends; a person confirms."

### [3:00–4:15] Demo
*(Switch to terminal, run `python main.py` live or show a recording.)*
"Here it is running against 30 simulated readings from two monitoring
points. Watch — normal readings just get logged... here's a watch-level
reading... and here's the spike: severity ALERT, the Alert Agent drafts a
message, and it's marked pending human approval instead of firing
automatically. A few ticks later the same location spikes again but the
rate limiter suppresses the duplicate. And every 10 ticks, the Report Agent
synthesizes everything into a plain-language summary."

### [4:15–4:45] The Build
"I built this in Python, using Gemini for the language generation with a
graceful offline fallback so anyone can clone the repo and run it instantly
with zero setup, and Anthropic's MCP SDK to expose the system's tools. The
sensor-fusion formula here mirrors a real river-monitoring hardware project
I've been developing, so this capstone is the agentic decision layer that
sits on top of that kind of sensor stream."

### [4:45–5:00] Close
"That's Swara Agent — thanks for watching!"
