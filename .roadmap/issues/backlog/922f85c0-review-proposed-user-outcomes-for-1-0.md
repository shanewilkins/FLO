---
id: 922f85c0
title: Review proposed user outcomes for 1.0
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

## Review proposed user outcomes for 1.0

Check each criterion against existing implementation and release evidence before opening implementation work.
Record prior delivery separately from outstanding verification.
Proposals require a scope decision before implementation.

### UR-065 · Process families

Proposed · Must · 1.0

Users can organize related concrete process definitions into a named process family with stable family, variant, concrete-process, and version identities.

Keeps site-specific, product-specific, service-level, and as-is/to-be process definitions related without conflating them with runtime branches or historical revisions.

- [ ] A family has an explicit stable ID; every variant has an explicit stable variant ID, globally unambiguous concrete process ID, independent version, and optional descriptive dimensions; all identities survive resolution and canonical export.

Open decision: ratify the process-family source artifact and exact family/variant identity fields for 1.0; assign it to a belt only if that belt's accepted specification requires it.

See `docs/research/formal_semantics.md`, `docs/user_guide.md`.

### UR-066 · Variant authoring

Proposed · Must · 1.0

Users can reuse shared process fragments across variants while declaring variant differences explicitly and without hidden mutation or order-dependent overrides.

Reduces duplication while keeping every concrete process understandable and safe to review.

- [ ] Every selected variant resolves to one complete independently valid process; missing sources, cycles, duplicate identities, and composition conflicts produce source-aware diagnostics; resolving one variant cannot modify shared source or another variant.

Open decision for 1.0: begin with manifest-selected concrete entry files and ordinary includes; assign it to a belt only if that belt's accepted specification requires it.

See `docs/research/formal_semantics.md`, `docs/user_guide.md`.

### UR-067 · Variant operations

Proposed · Must · 1.0

Users and automation can list, select, inspect, validate, render, and export one declared process variant or all declared variants.

Makes process variants operationally first-class rather than metadata that downstream commands ignore.

- [ ] Omitted selection succeeds only for one available variant or an explicit default; ambiguous selection fails; all-variant operations use stable ordering, collision-free artifact names, and per-variant results and diagnostics.

Open decision for 1.0: ratify CLI command and option names plus public API result types; assign them to a belt only if its accepted specification requires them.

See `docs/research/formal_semantics.md`, `docs/user_guide.md`.

### UR-068 · Variant comparison

Proposed · Should · 1.0

Users can compare two concrete process variants and receive deterministic structural and semantic differences based on stable identities.

Supports standardization, rollout planning, local-versus-global review, and as-is/to-be analysis without relying on visual inspection alone.

- [ ] Human- and machine-readable reports distinguish added, removed, and changed steps, transitions, items, resources, locations, and metadata; matching uses stable IDs rather than approximate names and explicitly flags semantic changes under a shared ID.

Open decision for 1.0: define the normalized comparison report schema; assign comparison to a belt only if its accepted specification requires it.

See `docs/research/formal_semantics.md`, `docs/engineering/interchange.md`.

### UR-069 · Variant telemetry

Proposed · Must · 1.0

Users can align observations to an exact concrete process variant and version and request family-level aggregation only explicitly.

Prevents telemetry from being silently attributed to the wrong local implementation while still enabling cross-variant analysis.

- [ ] Alignment requires an exact concrete process ID and version under the existing explicit mapping rules; FLO never guesses from family identity, display names, or variant dimensions; family reports retain contributing variant identities.

Open decision for 1.0: define the family-level telemetry surface; assign it to a belt only if its accepted specification requires it.

See `docs/research/formal_semantics.md`, `docs/engineering/interchange.md`, `SECURITY.md`.

## Related work to check

- [Improve CLI diagnostics and render UX](../v0-1-core-completion/10085780-improve-cli-diagnostics-and-render-ux.md)
