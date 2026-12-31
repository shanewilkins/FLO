---
id: 2c8612c5
title: Verify technical constraints for stable promotion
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

## Verify technical constraints for stable promotion

Check each criterion against existing implementation and release evidence before opening implementation work.
Record prior delivery separately from outstanding verification.
Proposals require a scope decision before implementation.

### TR-028 · Metadata

Committed · Must · 1.0

Canonical source uses items, resources, consumes, produces, performed_by, and uses; legacy aliases remain compatibility-only and are removed or migrated before 1.0.

- [ ] New docs and fixtures contain canonical names; compatibility fixtures are isolated and deprecation paths documented.

See `docs/user_guide.md`, `docs/language_specification.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

### TR-067 · Reproducibility

Committed · Must · 1.0

Direct SVG and JSON are byte-stable for identical resolved canonical input, including concrete variant identity when applicable, options, renderer version, and supported CI platform.

- [ ] Release-blocking determinism tests regenerate representative single-process and accepted process-variant outputs and compare bytes.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `docs/research/formal_semantics.md`.

### TR-068 · Packaging

Committed · Must · 1.0

Python 3.14 wheel and source-distribution installation smoke tests are release gates.

- [ ] Fresh-environment wheel and sdist installs can validate, export JSON, and render a supported SVG fixture.

Distribution hardening remains a 1.0 gate rather than an assumed Master Black Belt requirement.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

### TR-069 · Telemetry

Committed · Must · 1.0

Define a minimum trace-event schema with identity, timestamp, lifecycle, and correlation semantics, plus model-to-trace alignment fixtures.

- [ ] schema/flo_trace.json and its packaged copy stay identical; semantic conformance fixtures validate required identity fields, timestamp and lifecycle rules, unique event IDs, explicit activity-key alignment without name guessing, and exact concrete process ID and version selection when accepted variants are present.

The schema and semantic contract remain useful 1.0 groundwork; operational trace work is assigned to a belt only if its accepted specification requires it.

See `schema/flo_trace.json`, `src/flo/process/schema/flo_trace.json`, `docs/engineering/interchange.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `docs/research/formal_semantics.md`.

### TR-070 · Privacy

Committed · Must · 1.0

Treat telemetry input as potentially sensitive and document trust boundaries, data minimization, and redaction guidance before 1.0.

- [ ] Tests prove no default network egress, no raw attributes in logs or ordinary artifacts, explicit persistence destinations, allowlisted report fields, and redaction or pseudonymization before persistence.

The privacy policy remains current groundwork; telemetry-specific enforcement begins with the eventual 1.0 operational import boundary and is not assigned to a belt without an accepted specification.

See `SECURITY.md`, `docs/engineering/interchange.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `docs/user_guide.md`.

### TR-080 · Source writer

Committed · Must · 1.0

A deterministic .flo writer serializes supported canonical semantics with stable ordering and proves parse-write-parse semantic equivalence.

- [ ] Round-trip corpus tests compare canonical IR semantics, stable process and variant identities, detect unsupported loss before writing, and produce byte-stable output on the supported platform.

The source writer remains a 1.0 commitment and is assigned to a belt only if its accepted specification requires it.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `docs/user_guide.md`, `docs/research/formal_semantics.md`.

### TR-081 · Formatter

Committed · Should · 1.0

The .flo formatter is idempotent, comment-preserving, semantically safe, and supports check, stdin, stdout, and explicit write modes.

- [ ] Comment-bearing fixtures retain comment content and attachment, accepted process-family manifests preserve composition meaning, repeated formatting is byte-stable, and write mode replaces a file only after semantic equivalence validation.

The formatter remains a 1.0 commitment and is not an assumed Black Belt feature.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `docs/research/formal_semantics.md`.

### TR-082 · Extensions

Committed · Must · 1.0

Namespaced extension metadata has a collision-resistant structural contract, deterministic preservation rules, and no implicit core-language semantics.

- [ ] Schema, compiler, writer, and JSON round-trip fixtures preserve registered and unknown namespaces without promoting or interpreting payloads.

The extension boundary remains a 1.0 commitment and is not assigned to a belt without an accepted specification.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `docs/engineering/interchange.md`.

### TR-085 · Editor support

Committed · Should · 1.0

A versioned source-authoring schema is distinct from canonical IR schemas and remains synchronized with accepted .flo authoring syntax and maintained snippets.

- [ ] Valid and invalid source fixtures including any accepted family and variant documents are checked against the authoring schema where representable, editor-association instructions work, and schema limitations are documented rather than silently diverging.

Editor support remains a 1.0 obligation rather than an assumed Master Black Belt feature.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `docs/user_guide.md`, `docs/research/formal_semantics.md`.

### TR-086 · Migration

Committed · Must · 1.0

Specification migration is implemented as explicit version-to-version transformations with dry-run reporting, idempotence, source preservation, and target-version validation.

- [ ] Migration corpus tests cover every supported source version, repeated application, process-family and variant identity preservation or explicit loss reporting, warning and loss cases, and non-destructive failure behavior.

Migration remains a 1.0 compatibility obligation rather than an assumed Master Black Belt feature.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `docs/research/formal_semantics.md`.

### TR-099 · Observed event architecture

Committed · Must · 1.0

CSV, XES, and OCEL 2 normalize through a typed observed-event import boundary; the optional PM4Py bridge may delegate supported decoding to PM4Py but format-specific and PM4Py types do not cross into FLO process, render, source, or application contracts.

- [ ] Import-boundary tests prove dependency direction, equivalent supported semantics normalize identically across formats, only flo.pm4py_bridge imports PM4Py, PM4Py is absent from core runtime dependencies, and one supported decoder can change or be omitted without changing common process and analysis contracts.

Approved 1.0 boundary remains unchanged; no observed-event format is assigned to a belt without an accepted specification.

See `docs/engineering/interchange.md`, `SECURITY.md`, `docs/engineering/architecture.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

### TR-100 · OCEL 2 semantics

Committed · Must · 1.0

The observed-event representation preserves OCEL 2 event, object, object-type, event-type, and event-to-object relationships until a user requests an explicit deterministic projection; a case-oriented trace is a derived view rather than an implicit flattening.

- [ ] OCEL 2 conformance fixtures prove relationship preservation, stable identity, deterministic ordering, qualifier handling, explicit projection parameters, collision-free normalization, and fidelity diagnostics for unsupported or lossy constructs; CSV and XES continue to use the same downstream alignment boundary.

Approved for the eventual 1.0 event boundary; OCEL 2 is not assigned to Black Belt or Master Black Belt without an accepted specification.

See `docs/engineering/interchange.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

### TR-101 · Observed event import safety

Committed · Must · 1.0

Event-log ingestion is deterministic, local-first, resource-bounded, and secure against untrusted tabular and XML input; format interpretation and normalization never depend on locale, wall-clock time, input traversal order, or network resolution.

- [ ] Tests cover explicit or recorded CSV dialect and encoding, timestamp and timezone handling, stable ordering and diagnostics, duplicate identities, bounded input limits, disabled XML external entities and network access, malformed and adversarial fixtures, no raw attributes in logs, and no persistence without an explicit destination.

Approved for any eventual 1.0 event import surface; not assigned to a belt without an accepted specification.

See `SECURITY.md`, `docs/engineering/interchange.md`, `docs/user_guide.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

### TR-102 · Process discovery architecture

Committed · Must · 1.0

Discovery algorithms consume only validated observed-event contracts and emit immutable candidate process IR through a typed result envelope; renderers and model analyzers consume the ordinary process IR rather than importing discovery implementations or source-format adapters.

- [ ] Import-policy and contract tests prove discovery depends inward on observed-event contracts and canonical process-IR constructors, renderer and model-analysis packages remain discovery-agnostic, candidates pass ordinary IR validation, and provenance plus discovery diagnostics remain outside process graph semantics unless explicitly represented by an approved metadata contract.

Approved 1.0 boundary: use one process-model IR for authored and inferred structures; discovery is not a Master Black Belt gate without an accepted specification.

See `docs/engineering/interchange.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

### TR-103 · Process conformance architecture

Committed · Must · 1.0

Conformance consumes an immutable canonical process IR and immutable observed-event IR and emits a typed conformance result containing aligned evidence, deviations, measures, and optional candidate variant process IR without mutating either input.

- [ ] Contract tests prove exact model identity selection, stable event and node references, deterministic findings, input immutability, explicit unresolved evidence, candidate variant validation, and explicit promotion into any accepted process-family representation; render-specific overlays are derived from the conformance result through renderer-neutral diagram projections.

Approved for 1.0: conformance results are analysis artifacts; conformance is not assigned to Black Belt without an accepted specification.

See `docs/engineering/interchange.md`, `docs/research/formal_semantics.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

### TR-104 · Mining reproducibility

Committed · Must · 1.0

Process discovery and conformance methods are versioned, configuration-explicit, deterministic where the method permits, and reproducible from recorded input identities, projection choices, parameters, algorithm version, FLO version, and random seed when applicable.

- [ ] Representative fixtures reproduce byte-stable normalized candidate IR and result data for deterministic methods; stochastic methods require an explicit or recorded seed and stable tie-breaking; reports identify algorithm and configuration; upgrades do not silently reinterpret stored results.

Approved for any eventual 1.0 mining surface; not assigned to a belt without an accepted specification.

See `docs/engineering/interchange.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

### TR-110 · Measurement profile contract

Committed · Must · 1.0

One typed producer-neutral measurement-profile contract spans source, canonical IR, schema, validation, writer, public Python API, and deterministic interchange while external evidence and statistical computation remain outside FLO.

- [ ] Conformance fixtures cover core methods, parameterized percentiles and standard deviation, namespaced extensions, scalar and supported non-scalar results, required basis, shared sample context, opaque evidence references, stable result selection, byte-identical JSON, semantic source round trip, and rejection of ambiguous or duplicate selectors.

The initial book-aligned timing profile contract is implemented and verified locally; the 1.0 producer/writer and broader interoperability obligation remains committed. See docs/user_guide.md#book-aligned-contract.

See `docs/engineering/interchange.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

### TR-111 · Measurement projection

Committed · Must · 1.0

Compact, detail, machine, and modeled-static-analysis consumers use explicit profile selectors and renderer-neutral typed projections; presentation choice never silently controls analysis choice.

- [ ] Tests prove primary and analysis-input selectors are independent; compact labels identify methods; machine output is lossless; print has a non-interactive detail equivalent; unsupported result shapes diagnose; static timing consumes only an explicit numeric dimensionally compatible selection and never labels arithmetic over node summaries as an empirical end-to-end statistic.

Primary presentation, analysis_input selection and lossless exchange/inspection are implemented; the richer detailed-publication projection remains committed for 1.0.

See `docs/engineering/compiler.md`, `docs/engineering/rendering.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

### TR-112 · Observed frequency contract

Committed · Must · 1.0

Branch and rework frequency uses a typed edge profile that distinguishes affected work units, traversal or correction occurrences, and denominator work units with complete sample and evidence context.

- [ ] Fixtures cover one and repeated occurrences per work unit, missing denominators, incompatible cohorts, explicit units, trace-derived export without process mutation, deterministic compact denominator labels, lossless machine output, and migration from free-form count, rate, and frequency annotations.

The approved semantic boundary remains intact for 1.0 but is not assigned to a belt without an accepted specification.

See `docs/engineering/compiler.md`, `docs/engineering/interchange.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

## Related work to check

- [Split RenderOptions by concern; separate render-specific from renderer-specific config](../render-intent-schema-and-multi-view-support/5e6b7d3a-split-renderoptions-by-concern-separate-render-specific-from-renderer-specific-config.md)
- [Independent node and edge step numbering in SPPM renderer (0.6)](../render-intent-schema-and-multi-view-support/7b2d9e04-independent-node-and-edge-step-numbering-in-sppm.md)
- [Move render intent vocabulary and validation into Pydantic models (0.6)](../render-intent-schema-and-multi-view-support/a1f0c3e9-move-render-intent-vocabulary-and-validation-into-pydantic.md)
- [Complete swimlane renderer output](../spaghetti-map-enhancement-plan/22101b8f-complete-swimlane-renderer-output.md)
- [Add analysis-oriented diagnostics and reports](../v0-2-static-analytics/7b6badf5-add-analysis-oriented-diagnostics-and-reports.md)
- [Promote analysis typed annotations](../v0-2-static-analytics/d3baa2d2-promote-analysis-typed-annotations.md)
- [Define minimal telemetry event schema](../v0-3-telemetry-alignment/08be4d4e-define-minimal-telemetry-event-schema.md)
- [Add trace-to-model alignment](../v0-3-telemetry-alignment/4a7e637c-add-trace-to-model-alignment.md)
- [Add trace-derived rework-rate analysis](../v0-3-telemetry-alignment/ec34615d-add-trace-derived-rework-rate-analysis.md)
