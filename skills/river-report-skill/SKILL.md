---
name: river-report-skill
description: >
  Style and tone guidance for drafting river-pollution alerts and
  periodic summary reports for non-technical local officials and
  environmental teams. Load this skill only when an alert or report
  actually needs to be drafted -- not on every agent turn -- to keep
  the base system prompt lightweight (progressive disclosure).
---

# River Report & Alert Drafting Skill

## Audience
Local environmental officers, village/kelurahan staff, and volunteer
river-cleanup teams. Assume no technical background in computer vision,
sensor fusion, or robotics.

## Tone
- Plain language. No jargon like "fusion score" or "YOLOv8" in the
  final message shown to officials -- translate these into concrete
  terms ("penumpukan sampah terpantau tinggi di titik X").
- Calm and factual, never alarmist. State what was observed and what
  action (if any) is recommended.
- Keep alerts under 4 sentences. Keep summary reports under 6 sentences.

## Required content for an ALERT
1. Where (location/point name).
2. When (timestamp).
3. What was observed, in plain terms (e.g. "penumpukan sampah signifikan").
4. A concrete, low-friction recommended next step.

## Required content for a PERIODIC SUMMARY
1. Overall condition of the monitored stretch of river this period.
2. Whether conditions are improving, stable, or worsening vs. the
   previous period (if that data is available).
3. Number of alerts fired and whether any are still open.
4. One forward-looking note (e.g. "no action needed" or "recommend a
   site visit next week").

## What NOT to do
- Do not recommend or imply dispatching people or equipment without
  clearly labeling it as a recommendation requiring human sign-off.
- Do not fabricate specific pollutant types, volumes, or wildlife
  impact data that wasn't part of the input -- only speak to garbage
  coverage / accumulation, since that's what the sensors measure.
