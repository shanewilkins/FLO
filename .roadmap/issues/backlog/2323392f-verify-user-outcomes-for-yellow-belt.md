---
id: 2323392f
title: Verify user outcomes for Yellow Belt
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

## Verify user outcomes for Yellow Belt

Check each criterion against existing implementation and release evidence before opening implementation work.
Record prior delivery separately from outstanding verification.
Proposals require a scope decision before implementation.

### UR-034 · SPPM

Committed · Should · 0.5

Users can select top-level, child-map, or bounded inline subprocess projections while collapsed subprocesses retain discovery cues.

Supports both overview and drill-down from one model.

- [ ] Projection selection preserves process meaning; parent-only hides children; child-map includes context; inline expansion falls back according to readability policy.

Standalone projection selection belongs to 0.5. Automatic child-map publication and cross-page references are accepted with multi-page SPPM in 0.6.

See `docs/user_guide.md`, `docs/engineering/rendering.md`, `docs/engineering/interchange.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

### UR-079 · Measurement profiles

Committed · Must · 0.5

Users and downstream tools can author and exchange timing profiles containing multiple explicitly identified statistics with units, basis, sample context, and external evidence references.

Preserves the meaning and provenance of manually calculated or generated measurements without making FLO an event repository or statistical-computation system.

- [ ] Source, canonical IR, schema, JSON export, writer, and public Python APIs preserve one or more statistic results; explicit observed, simulated, estimated, planned, or target basis; sample count and unit; cohort, window, and aggregation context where supplied; method parameters; namespaced extension methods; and opaque evidence references without fetching or embedding external evidence.

The initial book-aligned source syntax, evidence fields, schemas and exchange are implemented locally on 2026-10-29. Yellow Belt 0.5 retains release acceptance and the writer/interoperability obligations remain open.

See `docs/engineering/interchange.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

### UR-080 · Measurement presentation

Committed · Should · 0.5

Users can choose compact, detailed, and machine-readable projections of measurement profiles without losing unsupported or non-displayed results.

Keeps diagrams readable while allowing future interactive inspection, complete print publication, and lossless downstream interchange.

- [ ] Compact output shows the explicit primary statistic and approved sample context; detail output exposes all supported statistics, method parameters, basis, sample context, and evidence identity; machine output preserves the complete profile; required meaning never depends on hover, clicking, scripting, or color; unsupported shapes produce diagnostics rather than silent coercion.

Primary presentation and complete machine/inspection evidence are implemented. Richer detailed-publication projection remains planned for Yellow Belt 0.5; current diagrams do not expose every statistic.

See `docs/engineering/compiler.md`, `docs/engineering/rendering.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

### UR-084 · Yellow Belt book

Committed · Must · 0.5

Users can author validated locations and produce maintained swimlane and spaghetti maps plus a readable single-page SPPM SVG for Yellow Belt material.

Unlocks the next book level without forcing Yellow Belt visualization and publication requirements into the White Belt deadline.

- [ ] Yellow Belt fixtures cover location identity and optional geometry through source, canonical IR, JSON, and public API, swimlane responsibility lanes, and material and people spaghetti routes with documented partial and strict behavior. The Riverside workflow verifies a single-page SPPM SVG at its intended print size and canonical JSON with stable step IDs.

The 0.5 gate covers Yellow Belt spatial, renderer, and single-page SPPM acceptance. UR-064 covers multi-page publication in 0.6.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `docs/user_guide.md`, `docs/engineering/rendering.md`.

### UR-087 · Analytical continuity

Committed · Must · 0.5

Practitioners can refine a process description and recover the same supported analytical claims at the shared resolution under unchanged evidence, scope and policy.

Changing the description of work must not change the measured experience of a customer.

- [ ] Flat and grouped Wash & Fold agree per order and in aggregate. Both packaging outcomes and correction evidence survive. A combined observation remains usable at its original scope without invented component values or double counting. A changed classification affects value-added time while lead time stays fixed. Demonstrate transfer to Riverside with traceable evidence.

Yellow Belt closure requires the bounded YB-AC1 through YB-AC4 demonstration. General hierarchical analytics and specific syntax remain open.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `.roadmap/issues/backlog/2652e34b-flo-0-5-3-language-decision-sprint.md`, `docs/research/formal_semantics.md`, `.roadmap/issues/backlog/523ce2aa-flo-language-gap-analysis.md`.

## Related work to check

- [Independent node and edge step numbering in SPPM renderer (0.6)](../render-intent-schema-and-multi-view-support/7b2d9e04-independent-node-and-edge-step-numbering-in-sppm.md)
- [Complete swimlane renderer output](../spaghetti-map-enhancement-plan/22101b8f-complete-swimlane-renderer-output.md)
