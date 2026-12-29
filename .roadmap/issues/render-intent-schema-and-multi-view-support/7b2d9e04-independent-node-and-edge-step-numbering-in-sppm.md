---
id: 7b2d9e04
title: Independent node and edge step numbering in SPPM renderer (0.6)
headline: Let node and edge step numbers be shown independently instead of as one mode.
priority: medium
status: open
archived: false
issue_type: feature
milestone: render-intent-schema-and-multi-view-support
labels:
- sppm
- render
remote_ids: {}
created: '2026-12-11T16:00:00+00:00'
updated: '2026-12-11T16:00:00+00:00'
assignee: null
estimated_hours: null
due_date: null
depends_on: []
blocks: []
actual_start_date: null
actual_end_date: null
progress_percentage: 0.0
handoff_notes: null
previous_assignee: null
handoff_date: null
git_branches: []
git_commits: []
---

# Independent node and edge step numbering in SPPM renderer

In 0.5.x, `sppm_step_numbering` is one `off/node/edge` mode. The authored
`edge_numbering` key folds into that mode, and setting both `node_numbering` and
`edge_numbering` is a validation error (`src/flo/process/ir/validate_render_intent.py`).

## Scope

- Add separate node and edge numbering options to `RenderOptions`
  (`src/flo/render/options.py`) and the SPPM renderer.
- Replace the single-mode fold in `src/flo/app/render_intent.py` with independent fields.
- Update the both-keys validation and its test in `tests/unit/test_render_intent_runtime_parity.py`.
- Update the authored schema and docs in `docs/design/renderers/render_intent_schema.md`.
