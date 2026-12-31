---
id: c83d5966
title: White Belt First-Run Observation
priority: medium
status: todo
archived: false
issue_type: task
milestone: null
labels:
- documentation-migration
remote_ids: {}
created: '2026-12-31T00:00:00+00:00'
updated: '2026-12-31T00:00:00+00:00'
depends_on: []
blocks: []
---

## White Belt First-Run Observation

Review the remaining acceptance criteria against the current implementation.
The original planning context below records the baseline at migration.
Adopted language rules take precedence over trial proposals.


This protocol evaluates the 0.4 White Belt MVP authoring journey without
coaching the participant through individual commands.

The automated clean-install journey is the 0.4 release gate. On September 9,
2026, the maintainer approved the representative-user observation as follow-up
evidence for the 1.0 stable-promotion gate. That observation remains incomplete
and must not be represented as completed 0.4 evidence.

## Participant

A process-improvement professional who is comfortable creating a basic process
map but is not a FLO contributor and has not used FLO before.

## Starting condition

- A supported Python runtime and the documented FLO installation path are
  available.
- The participant receives only the maintained quickstart.
- No repository checkout or development environment is required.

## Task

Within ten minutes, the participant should:

1. Create a named starter model.
2. Change at least one task name to match a familiar business process.
3. Validate the model.
4. Correct one validation error using the diagnostic alone.
5. Render a readable single-page SPPM SVG.
6. Export canonical JSON.

Record elapsed time, requests for help, failed commands, diagnostic
comprehension, and whether the final diagram is understandable without an oral
explanation.

## Acceptance

The observation passes only when all artifacts are produced in ten minutes or
less without contributor intervention. `scripts/release/check_wb_journey.py` is the
0.4 automated packaging and command rehearsal; it does not substitute for the
representative-user observation required before 1.0 stable promotion.
