---
id: addf28e5
title: Verify user outcomes for stable promotion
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

## Verify user outcomes for stable promotion

Check each criterion against existing implementation and release evidence before opening implementation work.
Record prior delivery separately from outstanding verification.
Proposals require a scope decision before implementation.

### UR-042 · Artifacts

Committed · Must · 1.0

Users receive reproducible direct SVG and JSON artifacts for the same resolved process or process variant, options, version, and supported platform.

Enables trustworthy diffs, releases, and regression review.

- [ ] Representative release-corpus artifacts are byte-stable and enforced by release-blocking tests; resolved family, variant, and process-version identity participates in artifact provenance when applicable.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `docs/research/formal_semantics.md`.

### UR-043 · Runtime

Committed · Must · 1.0

FLO supports Python 3.14 as its documented runtime baseline.

Provides a clear installation and support target.

- [ ] Wheel and source installs run on Python 3.14 and smoke tests pass before 1.0.

See `docs/user_guide.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

### UR-045 · Telemetry

Committed · Must · 1.0

Users can import potentially sensitive trace events, align them to stable concrete FLO model identities, and analyze observed transition, wait, and rework behavior.

Connects designed processes to observed performance.

- [ ] Designed models and observed traces remain separate; the eventual workflow provides validated local-first event import, explicit identity alignment, and aggregate transition, wait, and rework analysis. Accepted variant support must align to an exact concrete process ID and version rather than guess from family identity or dimensions.

Telemetry remains a 1.0 commitment and only becomes a Black Belt or Master Black Belt gate if the accepted belt specification requires it; the approved trust and identity boundaries remain in force.

See `docs/engineering/interchange.md`, `SECURITY.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `docs/research/formal_semantics.md`.

### UR-055 · Exchange

Committed · Must · 1.0

Downstream tools can emit deterministic valid .flo source through a supported writer with stable IDs and semantic round-trip equivalence.

Completes two-way plain-text interchange rather than limiting integrations to JSON consumption.

- [ ] Canonical IR written to .flo parses, validates, and recompiles to equivalent canonical semantics; ordering and formatting are deterministic, accepted family and variant identity survives round trip, and unsupported information is never silently discarded.

Approved for 1.0: the programmatic writer guarantees semantic, not lexical, round-trip fidelity; variant preservation remains subject to the proposed variant ADR and no belt owns it without a ratified specification.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `docs/user_guide.md`, `docs/research/formal_semantics.md`.

### UR-056 · Maintain

Committed · Should · 1.0

Users can format .flo files deterministically in check or write mode without changing meaning or discarding comments.

Keeps text models reviewable and safe to version-control.

- [ ] Formatting is idempotent, preserves comments, supports stdin/check/write workflows, proves canonical semantic equivalence before replacing a file, and preserves accepted process-family manifests and variant composition without reordering their meaning.

Approved for 1.0: comment preservation is mandatory for the formatter even though the programmatic writer is semantic; no belt owns it without a ratified specification.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `docs/research/formal_semantics.md`.

### UR-057 · Exchange

Committed · Must · 1.0

External tools can attach namespaced extension metadata that survives compilation, canonical export, and .flo emission without altering core FLO semantics.

Allows analysis tools to enrich models without forcing their worldview into the language core.

- [ ] The extension namespace contract prevents collisions, preserves unknown namespaced payloads deterministically, and excludes extension data from core meaning unless a later specification promotes it.

The 1.0 extension boundary is not assigned to a belt without an accepted curriculum requirement.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `docs/engineering/interchange.md`.

### UR-060 · Author

Committed · Should · 1.0

Users receive a published FLO source-authoring schema, starter snippets, and basic editor validation distinct from the canonical IR schema.

Provides immediate feedback and completion without requiring a full IDE-specific product.

- [ ] The source schema covers supported authoring syntax including any accepted process-family and variant documents, is versioned with the language, and can be associated with .flo files in common schema-aware editors; maintained snippets validate against it.

Approved for 1.0: basic schema-based editor support precedes any full language server; variant schema details remain subject to the proposed variant ADR.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `docs/user_guide.md`, `docs/research/formal_semantics.md`.

### UR-061 · Maintain

Committed · Must · 1.0

Users can migrate older supported FLO source versions through a dry-run, diffable, non-destructive workflow.

Makes language evolution safe for long-lived process models.

- [ ] Migration reports each transformation and warning, preserves an untouched source unless write mode is explicit, is idempotent, produces source accepted by the target specification, and preserves or explicitly reports any process-family and variant identity transformation.

Migration remains a 1.0 compatibility obligation rather than an assumed Master Black Belt requirement.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `docs/research/formal_semantics.md`.

### UR-075 · Observed event import

Committed · Must · 1.0

Users can import process-event logs from CSV, XES, and OCEL 2 into one validated FLO observed-event representation for model alignment and analysis.

Lets teams use common tabular, case-centric, and object-centric process-mining data without manually rewriting logs or coupling source formats to downstream analysis.

- [ ] Local explicit imports accept documented CSV, XES, and OCEL 2 profiles; normalize supported identities, activities, timestamps, lifecycle values, attributes, and object relationships deterministically; and leave FLO source and canonical designed-process IR unchanged.

The boundary remains approved for 1.0; no import format is assigned to Black Belt or Master Black Belt until an accepted belt specification requires it.

See `docs/engineering/interchange.md`, `SECURITY.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

### UR-076 · Observed event import

Committed · Must · 1.0

Users can see exactly how an imported event log was interpreted and what could not be represented or aligned.

Prevents silent column guessing, lossy object-centric flattening, and false confidence in analyses derived from incomplete mappings.

- [ ] Every import produces deterministic human- and machine-readable diagnostics or a fidelity report covering the selected profile, field and classifier mappings, accepted and rejected records, unsupported constructs, preserved object relationships, and any explicit case-centric projection; strict mode fails on loss or ambiguity selected by the contract.

Approved for any eventual 1.0 import surface; not assigned to a belt without an accepted specification.

See `docs/engineering/interchange.md`, `docs/user_guide.md`, `SECURITY.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

### UR-077 · Process discovery

Committed · Should · 1.0

Users can derive one or more inspectable candidate process models from an observed-event dataset and use the resulting ordinary process IR with FLO renderers and model-analysis tools.

Allows teams to infer likely process structure from operational evidence without creating a separate visualization-only model format.

- [ ] A documented discovery method transforms validated observed-event IR into deterministic candidate canonical process IR for a fixed algorithm version and configuration; every candidate records source-dataset provenance, parameters, evidence or confidence, limitations, and diagnostics; and no candidate silently becomes authored process truth.

The architecture boundary remains approved for 1.0; discovery is not a Master Black Belt gate unless the accepted specification requires it.

See `docs/engineering/interchange.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

### UR-078 · Process conformance

Committed · Must · 1.0

Users can compare observed behavior with a selected canonical process model, understand matches and deviations, and inspect candidate observed variants without altering the reference model.

Supports validation of intended work, identification of unexpected paths, and evidence-based variant analysis.

- [ ] Conformance consumes validated observed-event IR plus an exact process ID and version; reports deterministic fitness and deviation evidence under a documented method; associates findings with stable model and event identities; may emit provenance-bearing candidate variant process IR; and never mutates the reference model or silently promotes observed behavior into canonical source.

The boundary remains approved for 1.0; conformance is not assigned to Black Belt without an accepted specification.

See `docs/engineering/interchange.md`, `docs/research/formal_semantics.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

### UR-081 · Observed frequency

Committed · Must · 1.0

Users can represent branch and rework evidence with distinct affected-work-unit counts, repeated occurrence counts, and explicit denominators.

Prevents affected orders from being confused with correction occurrences and makes displayed frequencies interpretable and auditable.

- [ ] Edge profiles preserve affected work units, occurrences, denominator work units, units, basis, cohort, window, aggregation context, and evidence reference where supplied; compact output includes the denominator; FLO never infers one occurrence per affected work unit or pools incompatible cohorts.

The semantic contract remains approved for 1.0 but is not assigned to a belt without an accepted specification.

See `docs/engineering/compiler.md`, `docs/engineering/interchange.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

## Related work to check

- [Add trace-to-model alignment](../v0-3-telemetry-alignment/4a7e637c-add-trace-to-model-alignment.md)
- [Add trace-derived rework-rate analysis](../v0-3-telemetry-alignment/ec34615d-add-trace-derived-rework-rate-analysis.md)
