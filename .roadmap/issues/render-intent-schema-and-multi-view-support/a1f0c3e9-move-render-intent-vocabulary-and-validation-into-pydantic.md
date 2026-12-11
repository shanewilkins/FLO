---
id: a1f0c3e9
title: Move render intent vocabulary and validation into Pydantic models (0.6)
headline: Make the authored render block a typed Pydantic model sourced from one vocabulary module.
priority: high
status: open
archived: false
issue_type: feature
milestone: render-intent-schema-and-multi-view-support
labels:
- schema
- validation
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

# Move render intent vocabulary and validation into Pydantic models

Today the authored `render` block is `dict[str, Any] | None` in
`CanonicalProcessContract` (`src/flo/process/contracts.py`), and
`validate_render_intent` hand-codes its accepted values. The 0.5.x fix in
`validate_render_intent.py` mirrors the runtime `Literal`s and aliases in
`src/flo/render/options.py`, but only a parity test keeps them in sync, because
`flo.process` may not import `flo.render` (import-linter contract in
`pyproject.toml`).

## Scope

- Put the render vocabulary (`Literal`s and `_OPTION_ALIASES`) in a neutral module
  that both `flo.process` and `flo.render` can import.
- Model the nested `render` block (defaults, views, per-diagram sections) as
  Pydantic models with strict types and the same alias handling.
- Use the models in `CanonicalProcessContract.render` and in the generated JSON
  schema, so the schema and the runtime cannot drift.
- Decide whether render diagnostics get E-codes.
- Delete the hand-written checks once the models cover them.

## Acceptance

- The parity tests in `tests/unit/test_render_intent_runtime_parity.py` still pass
  without the hand-written sets.
- Generated contract schemas include the render models.
