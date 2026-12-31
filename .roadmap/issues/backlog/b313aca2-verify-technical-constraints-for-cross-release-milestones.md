---
id: b313aca2
title: Verify technical constraints for cross-release milestones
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

## Verify technical constraints for cross-release milestones

Check each criterion against existing implementation and release evidence before opening implementation work.
Record prior delivery separately from outstanding verification.
Proposals require a scope decision before implementation.

### TR-053 · Publication

Committed · Must · 0.4; 0.6

Non-strict publication fallback emits an explicit warning; strict publication fails rather than silently switching modes.

- [ ] Tests cover single-page geometry fallback and hard-failure behavior for White Belt in 0.4. The multi-page acceptance suite verifies deterministic warnings and strict failures in 0.6.

Single-page fallback and strictness remain part of the 0.4 contract. Multi-page acceptance follows UR-064 in 0.6.

See `docs/engineering/rendering.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

### TR-054 · Publication

Committed · Must · 0.6

Stable visible step references derive from node_id and remain consistent across parent maps, child maps, pages, continuation labels, and diagnostics.

- [ ] Multi-page and child-map fixtures retain identical reference tokens across rerenders for 0.6 publication acceptance.

Cross-page and publication-series child-map references follow UR-064 in 0.6.

See `docs/engineering/rendering.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

### TR-066 · Testing

Committed · Must · 0.4; 1.0

The stable SPPM renderer provides representative deterministic artifacts, release-blocking regressions, actionable degradation diagnostics, and visual invariants for overlap, clipping, endpoints, routing, and lane containment.

- [ ] Renderer-tier gates pass for the single-page White Belt SPPM release corpus in 0.4; later publication extensions add their own gates without reopening accepted single-page invariants.

Swimlane and spaghetti remain maintained Yellow Belt material and value_stream remains maintained Green Belt material; no stable-tier promotion is planned for them.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

- Evidence `tests/unit/test_sppm_final_geometry.py::test_release_corpus_final_svg_geometry`
- Evidence `tests/unit/test_sppm_final_geometry.py::test_final_geometry_gate_detects_broken_svg`
- Evidence `tests/unit/test_sppm_final_geometry.py::test_shared_end_remains_mainline_when_correction_has_no_return_edge`
- Evidence `tests/unit/test_sppm_accessible_semantics.py::test_value_classes_and_control_flow_have_visible_noncolor_cues`

### TR-071 · Value stream map

Committed · Must · 0.3; 0.6

The maintained Green Belt value_stream renderer supports both material and information flows, clearly distinguishes them, and renders partial data without implying absent data exists.

- [ ] The 0.3 change supplies capability-matrix support, implementation, dual-flow and partial-data tests, deterministic SVG fixtures, and user documentation; 0.6 adds formal Green Belt book acceptance and release fixtures.

The maintained implementation arrived early in 0.3; formal curriculum acceptance belongs to Green Belt 0.6 without stable-tier promotion.

See `docs/engineering/rendering.md`, `docs/user_guide.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `CONTRIBUTING.md`.

- Evidence `tests/unit/analysis/test_value_stream.py::test_value_stream_projection_separates_item_kinds_and_reuses_timing`
- Evidence `tests/unit/test_render_artifact_backends_value_stream.py::test_value_stream_svg_marks_information_only_output_as_partial`
- Evidence `tests/unit/test_render_artifact_backends_value_stream.py::test_value_stream_svg_marks_material_only_output_as_partial`
- Evidence `tests/unit/test_render_artifact_backends_value_stream.py::test_value_stream_svg_discloses_missing_optional_metrics`
- Evidence `tests/integration/test_cli_svg_render_options.py::test_run_value_stream_svg_export_emits_dual_flow_surface`

### TR-073 · Product milestone

Committed · Must · 0.4; 0.5; 0.6; 0.7; 0.8

The roadmap defines 0.4 as the White Belt MVP and sequences Yellow, Green, Black, and Master Black Belt delivery through 0.5, 0.6, 0.7, and 0.8 independently from the 1.0 compatibility freeze.

- [ ] Release views expose each belt's accepted gate; later-belt presentation features do not block earlier releases; semantic correctness work may move earlier when needed to keep canonical IR valid; completed early work retains its historical milestone.

The book is an immediate co-equal customer of the language and renderer; 0.4 targets White Belt delivery by September 15, 2026.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `.roadmap/issues`.

### TR-076 · Usability

Committed · Must · 0.4; 1.0

The White Belt journey covers end-user installation, scaffold creation, validation, readable default SPPM rendering, canonical export, and public API use through automated 0.4 evidence and observed 1.0 evidence.

- [ ] A fresh-environment smoke test gates 0.4 by exercising every command and the public facade; a representative process-improvement professional completes the documented three-to-five-step journey in about ten minutes without repository knowledge before 1.0 stable promotion.

The automated journey gates 0.4; on September 9 2026 the maintainer approved the representative-user observation as follow-up evidence for 1.0 stable promotion.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `docs/user_guide.md`, `.roadmap/issues/backlog/c83d5966-white-belt-first-run-observation.md`.

### TR-077 · Diagnostics

Committed · Must · 0.4; 1.0

Parser, include, compiler, and validator diagnostics use one structured model with stable code, severity, file, line, column, field path, excerpt, suggestion, and include-chain fields where applicable.

- [ ] Human stderr and machine-readable diagnostics use the same typed records. Conformance fixtures assert locations, redaction and stable codes. Paths include nested steps, entity groups and evidence fields; YAML marks and include chains survive without exposing model-library union markers.

The diagnostic model supports White Belt correctness in 0.4 and freezes at 1.0 rather than at an unratified belt milestone.

See `docs/user_guide.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

### TR-078 · Packaging

Committed · Must · 0.4; 1.0

FLO provides a tagged installable 0.4 distribution and hardens wheel, source-distribution, and supported-platform installation for 1.0 without requiring a source checkout.

- [ ] A clean isolated environment installs the tagged 0.4 artifact and runs version, scaffold, validate, single-page SPPM render, canonical export, and public Python facade workflows; binary packaging is added only if user evidence requires it.

The White Belt finish line includes a tag and installable package; independent cross-platform distribution hardening remains a 1.0 gate.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `pyproject.toml`, `scripts/release/check_wb_journey.py`.

### TR-079 · Public API

Committed · Must · 0.4; 1.0

A versioned public Python facade exposes parse, validate, compile, inspect, export, and diagnostic result contracts without requiring imports from private implementation modules.

- [ ] API compatibility tests exercise lss4py-style use, public import paths, typed results, documented exception-free diagnostic handling, and any accepted typed process-family list/select/all result contracts; the surface freezes at 1.0.

The White Belt integration facade ships in 0.4; later API freeze is independent of unratified belt scope.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `docs/user_guide.md`, `docs/research/formal_semantics.md`.

### TR-083 · Sharing

Committed · Should · 0.5; 0.6; 1.0

Review bundles use a deterministic manifest that records model identity, source and FLO versions, requested views, artifact hashes or identities, provenance, and warnings.

- [ ] Bundle fixtures validate every manifest reference, prevent undeclared files, reproduce identical direct artifacts for identical supported inputs, and record exact family, variant, concrete process, and process-version identity when applicable.

Standalone multi-view bundles start in 0.5. Multi-page bundle provenance is verified with SPPM publication in 0.6. Later identity hardening belongs to 1.0.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `docs/engineering/rendering.md`, `docs/research/formal_semantics.md`.

### TR-084 · Accessibility

Committed · Must · 0.4; 1.0

Stable SPPM renderer gates include contrast, non-color semantic encoding, monochrome legibility, text readability, and accessible metadata where the artifact format supports it.

- [ ] Automated checks and reference fixtures gate SPPM in 0.4; documented accessibility-specialist and practitioner review evidence gates 1.0 stable promotion.

Swimlane and spaghetti remain maintained Yellow Belt material and value_stream remains maintained Green Belt material; on September 9 2026 the maintainer approved external review as follow-up evidence for 1.0.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `docs/user_guide.md`, `.roadmap/issues/backlog/defd69ce-diagram-accessibility-and-practitioner-review-protocol.md`.

### TR-095 · Render geometry

Committed · Must · 0.4; 0.5; 0.6; 1.0

Render and publication geometry resolution uses one typed, unit-aware contract for exact and bounded width and height, page orientation, margins, scale or fit behavior, and overflow handling across CLI, named views, process defaults, profiles, and renderer defaults.

- [ ] The 0.4 gate covers single-page SPPM width-only, height-only, and width-and-height requests. Units normalize deterministically, layout reflows before scaling, natural and final bounds are inspectable, and the renderer preserves aspect ratio and a tested legibility floor. The default fails actionably when readable content cannot fit, explicit expand or scale choices remain available, and output never silently clips. The 0.5 gate adds named-page, orientation, and margin cases. The 0.6 gate adds explicit pagination.

White Belt requires deterministic single-page SPPM geometry for US Letter PDF and scalable HTML; reflow-then-fail is the default safe policy.

See `docs/engineering/rendering.md`, `docs/engineering/interchange.md`, `docs/user_guide.md`.

### TR-109 · Measurement missingness

Committed · Must · 0.4; 1.0

Parsing, canonical IR, validation, analysis, and rendering preserve omitted, invalid, unavailable, and measured-zero timing as distinct states and no accessor or projection supplies zero as a missing-data default.

- [ ] Unit, integration, schema, and renderer tests cover absent fields, null or malformed input, unavailable selected results, valid integer and floating-point zero, diagnostics, deterministic JSON, compact omission, and visible detail semantics without truthiness-based loss.

Approved for immediate 0.4 stabilization; the current queue wait accessor and SPPM content path must stop conflating absence with zero.

See `docs/engineering/interchange.md`, `docs/user_guide.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

- Evidence `tests/integration/test_timing_correctness.py::test_invalid_timing_is_rejected_before_analysis_export_or_render`
- Evidence `tests/integration/test_timing_correctness.py::test_omitted_and_measured_zero_survive_export_inspection_and_svg`
- Evidence `tests/integration/test_timing_correctness.py::test_valid_cyclic_zero_timing_is_unavailable_rather_than_missing`
- Evidence `tests/unit/analysis/test_timing_states.py::test_invalid_optional_timing_cannot_produce_complete_lead_time`
- Evidence `tests/unit/analysis/test_timing_states.py::test_numeric_overflow_does_not_crash_or_report_partial_lead_time`
- Evidence `tests/unit/render/sppm/test_metadata.py::test_invalid_timing_accessors_never_invent_zero`

### TR-114 · White Belt release gate

Committed · Must · 0.4

FLO 0.4 accepts only semantically valid White Belt process source, emits schema-valid canonical IR, and produces deterministic readable single-page SPPM SVG at explicitly requested width and height without silent clipping or unreadable forced scaling.

- [ ] Focused compiler, schema, validation, JSON, public API, geometry, visual-invariant, installed-package, and external-consumer tests cover decisions, queues, rework, handoffs, subprocesses, parallelism, items, resources, timing, and locations. Invalid identities, references, graph structure, and timing fail with actionable diagnostics; requested px, in, cm, and mm bounds reflow deterministically and fail below the legibility floor by default.

This is the tagged and installable September 15, 2026 release gate. Multi-page, child-map, swimlane, spaghetti, and value-stream-map belt acceptance are excluded.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `docs/user_guide.md`, `docs/engineering/rendering.md`.

- Evidence `tests/integration/test_semantic_contract.py::test_semantic_failures_stop_api_and_cli_consumers`
- Evidence `tests/integration/test_semantic_contract.py::test_valid_context_references_and_timing_survive_export`
- Evidence `tests/integration/test_semantic_contract.py::test_control_boundaries_cannot_own_work_or_queue_timing`
- Evidence `tests/integration/test_semantic_contract.py::test_typed_numeric_evidence_must_be_finite`
- Evidence `tests/unit/test_conformance_examples.py::test_conformance_valid_examples_pass_validation`
- Evidence `tests/unit/test_conformance_examples.py::test_invalid_conformance_examples_fail_public_api`

### TR-116 · Green Belt release gate

Committed · Must · 0.6

FLO 0.6 completes formal book acceptance for maintained value-stream maps with explicit material and information flow and honest partial-data semantics.

- [ ] Green Belt corpus and book fixtures validate source-to-IR meaning, distinct material and information rendering, incomplete-data diagnostics, deterministic SVG, and maintained documentation without requiring stable-tier promotion.

The renderer was implemented early in 0.3; 0.6 owns curriculum acceptance and supporting book evidence.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `docs/engineering/rendering.md`, `docs/user_guide.md`.

### TR-117 · Diagnostic delivery

Committed · Must · 0.4

An operation-level diagnostic contract adapts existing source, analysis, and rendering records and applies consistent severity, deterministic aggregation, deduplication, and visibility without coupling domain producers to CLI logging.

- [ ] CLI, Python API, and artifact tests preserve codes, severity, stage, source/field/entity context, repair guidance, and producer-specific details where applicable. Equivalent findings are ordered deterministically and emitted once at the user boundary. Warning-only results remain successful; fatal error mappings and selective strictness remain compatible. Fixtures cover missing optional timing, integer/floating-point zero, invalid values, unavailable analysis, render degradation, disabled footers, and clean parseable stdout. Existing privacy and source-disclosure constraints apply to every diagnostic destination.

Committed 2026-10-23 and implemented with local regression verification 2026-10-25. Existing producer types are adapted into a versioned report; structured stderr syntax and compatibility are specified in the CLI contract. Release acceptance remains separate.

See `docs/user_guide.md`, `docs/engineering/compiler.md`, `SECURITY.md`.

## Related work to check

- [Split RenderOptions by concern; separate render-specific from renderer-specific config](../render-intent-schema-and-multi-view-support/5e6b7d3a-split-renderoptions-by-concern-separate-render-specific-from-renderer-specific-config.md)
- [Build bundle orchestration layer for multi-view, multi-artifact rendering](../render-intent-schema-and-multi-view-support/6a2c8f9b-build-bundle-orchestration-layer-for-multi-view-multi-artifact-rendering.md)
- [Build bundle orchestration layer for multi-view, multi-artifact rendering](../render-intent-schema-and-multi-view-support/6a2c8f9b-bundle-orchestration.md)
- [Independent node and edge step numbering in SPPM renderer (0.6)](../render-intent-schema-and-multi-view-support/7b2d9e04-independent-node-and-edge-step-numbering-in-sppm.md)
- [Complete swimlane renderer output](../spaghetti-map-enhancement-plan/22101b8f-complete-swimlane-renderer-output.md)
- [Add facility boundary and area context](../spaghetti-map-enhancement-plan/22341a80-add-facility-boundary-and-area-context.md)
- [Advanced compiler wiring for sequential decisions and rework](../v0-1-core-completion/5a46cd99-advanced-compiler-wiring-for-sequential-decisions-and-rework.md)
