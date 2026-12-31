---
id: f08dbe61
title: Review proposed technical constraints for 1.0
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

## Review proposed technical constraints for 1.0

Check each criterion against existing implementation and release evidence before opening implementation work.
Record prior delivery separately from outstanding verification.
Proposals require a scope decision before implementation.

### TR-091 · Variant resolution

Proposed · Must · 1.0

Process-family variant selection and composition resolve deterministically to one ordinary canonical process before semantic validation, rendering, analysis, export, telemetry alignment, or publication.

- [ ] Conformance fixtures prove each declared variant resolves to one complete canonical IR; unresolved conditions or variant sets never appear as canonical nodes or edges; every existing single-process downstream consumer operates on the resolved IR without variant-specific graph semantics.

Open decision for 1.0: ratify the process-family manifest and resolver boundary; assign it to a belt only if its accepted specification requires it.

See `docs/research/formal_semantics.md`, `docs/user_guide.md`.

### TR-092 · Variant identity

Proposed · Must · 1.0

Family ID, variant ID, concrete process ID, process version, descriptive dimensions, and source provenance have non-overlapping semantics and survive every supported interchange boundary.

- [ ] Source-to-IR-to-JSON-to-writer fixtures preserve exact identities; process version is distinct from FLO spec_version; shared step IDs remain stable only where activity meaning is stable; telemetry and artifacts target the concrete process identity.

Open decision for 1.0: ratify the canonical IR field shape; assign it to a belt only if its accepted specification requires it.

See `docs/research/formal_semantics.md`, `docs/user_guide.md`, `schema/flo_ir.json`.

### TR-093 · Variant isolation

Proposed · Must · 1.0

Variant resolution, diagnostics, batch ordering, artifact naming, and outputs are deterministic and one variant cannot mutate shared source or contaminate another variant's result.

- [ ] Fixtures cover missing sources, path cycles, duplicate family and variant IDs, composition conflicts, ambiguous selection, stable all-variant ordering, collision-free artifact paths, and repeated byte-identical canonical output.

Open decision for 1.0: keep initial composition explicit and assign it to a belt only if its accepted specification requires it.

See `docs/research/formal_semantics.md`, `docs/user_guide.md`.

### TR-094 · Variant interfaces

Proposed · Must · 1.0

CLI and public Python API expose explicit typed list, select, and all-variant operations and associate every result, artifact, warning, and diagnostic with its concrete variant identity.

- [ ] CLI and API tests prove deterministic enumeration, exact selection, explicit defaults, ambiguity failure, per-variant batch results, collision-free outputs, and backward-compatible single-process behavior.

Open decision for 1.0: ratify command names and result types; assign them to a belt only if its accepted specification requires them.

See `docs/research/formal_semantics.md`, `docs/user_guide.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.
