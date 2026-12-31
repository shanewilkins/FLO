---
id: 879443ad
title: Verify user outcomes for cross-release milestones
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

## Verify user outcomes for cross-release milestones

Check each criterion against existing implementation and release evidence before opening implementation work.
Record prior delivery separately from outstanding verification.
Proposals require a scope decision before implementation.

### UR-019 · Validation

Committed · Must · 0.4

Validation failures are actionable for people and structured for automation.

Lets people and automation quickly locate and classify defects.

- [ ] Diagnostics provide a stable code, filename, line, column, FLO field path, source excerpt, suggested correction, and include chain where applicable; a machine-readable format preserves the same fields.

See `docs/user_guide.md`.

### UR-024 · Rendering

Committed · Must · 0.4

Users can produce a readable default SPPM SVG from a valid model without selecting renderer internals, while retaining explicit output and advanced-view controls.

Provides the White Belt map as a vector artifact suitable for reports, notebooks, slides, and documentation.

- [ ] A one-command render chooses SPPM for the maintained White Belt default, applies sensible output behavior, emits visible degradation warnings, and supports stdout or an explicit target without payload corruption.

The 0.4 default-render acceptance surface is single-page SPPM; other implemented diagram choices remain explicitly selectable but do not gate White Belt.

See `docs/user_guide.md`, `docs/engineering/interchange.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

### UR-046 · Diagram roadmap

Committed · Must · 0.3; 0.6

Users can render a maintained Green Belt value stream map that distinguishes material and information flow and degrades clearly when one surface is absent.

Supports lean flow analysis beyond control-flow diagrams.

- [ ] The 0.3 release supplies the maintained value_stream SVG implementation and partial-data behavior; 0.6 adds formal Green Belt book fixtures, guidance, and acceptance without requiring stable-tier promotion.

The maintained renderer was implemented early in 0.3; its curriculum acceptance belongs to Green Belt in 0.6 and does not block White or Yellow Belt releases.

See `docs/engineering/rendering.md`, `docs/user_guide.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

- Evidence `tests/unit/test_render_artifact_backends_value_stream.py::test_value_stream_svg_is_deterministic_and_distinguishes_both_flows`
- Evidence `tests/integration/test_cli_svg_render_options.py::test_run_value_stream_partial_export_warns_without_inventing_material`

### UR-049 · Documentation

Committed · Should · 0.4; 1.0

Process-improvement professionals can learn FLO through a task-based quickstart and use a separate complete reference without repository or compiler knowledge.

Reduces onboarding time while preserving detailed guidance.

- [ ] The automated clean-install journey verifies the maintained quickstart for 0.4; a representative first-time user completes the three-to-five-step journey in about ten minutes before 1.0 stable promotion; and the reference covers full syntax, options, and diagnostics without contradictions.

The automated journey gates 0.4 and the maintainer-approved representative-user observation remains required for 1.0 stable promotion.

See `docs/user_guide.md`, `.roadmap/issues/backlog/c83d5966-white-belt-first-run-observation.md`.

### UR-050 · Product milestone

Committed · Must · 0.4

FLO 0.4 unlocks the White Belt book with a complete install, create, validate, single-page SPPM render, size, and exchange journey, distinct from later belt and 1.0 stability milestones.

Keeps the September 15 White Belt deadline focused on semantic correctness and the publication capability the immediate customer needs.

- [ ] The tagged 0.4 release installs through the documented end-user path and its acceptance demonstration covers scaffolded authoring, actionable validation, readable single-page SPPM rendering at requested width and height, canonical export, the supported public Python facade, and deterministic external regeneration of White Belt book artifacts; multi-page and later-belt diagrams are excluded.

0.4 is the tagged and installable White Belt MVP due September 15, 2026; book content lives in its own repository and consumes FLO through released interfaces.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `.roadmap/issues`.

### UR-051 · Install

Committed · Must · 0.4; 1.0

Users can install and run FLO through an end-user path without cloning the repository or configuring a development environment.

Makes the plain-text modeling workflow accessible outside the contributor environment.

- [ ] The 0.4 quickstart uses a documented isolated tool invocation on a supported Python runtime; 1.0 adds fresh-machine, wheel, source-distribution, and cross-platform smoke tests. A self-contained binary is required only if user research shows Python remains a material barrier.

Approved: use a simple tool-install or uvx-style path for 0.4 and keep independent distribution hardening in 1.0 rather than making it a Master Black Belt gate.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `docs/user_guide.md`.

### UR-052 · Create

Committed · Must · 0.4

Users can create a valid starter model from built-in templates for linear flow, decisions, handoffs, and rework, with assisted stable-ID generation.

Removes blank-file anxiety while keeping identity explicit and portable.

- [ ] A scaffold command lists and creates the White Belt starter templates, generates explicit collision-free IDs, previews its target, and refuses to overwrite an existing file without explicit confirmation. Any already-implemented value-stream template remains available as early groundwork but does not gate 0.4.

Approved: IDs remain explicit in saved source but normal users receive generation and management assistance; Green Belt value-stream acceptance belongs to 0.6.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

### UR-054 · Exchange

Committed · Must · 0.4; 1.0

Downstream tools can use a supported public Python API to parse, validate, compile, inspect, and export FLO models without private imports or CLI-text scraping.

Makes FLO a dependable language boundary for lss4py and other analysis tools.

- [ ] A documented facade covers the supported pipeline, returns typed results and structured diagnostics, has compatibility tests in 0.4, and is stable at 1.0.

Approved: the supported integration surface includes Python API, canonical JSON, CLI, and the source writer; the freeze is independent of an unratified belt scope.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `docs/user_guide.md`.

### UR-058 · Share

Committed · Should · 0.5; 0.6; 1.0

Users can create a shareable review bundle containing selected visuals, canonical JSON, model identity and version, provenance, and warnings in one operation.

Supports review meetings and downstream handoff without manual artifact assembly.

- [ ] A deterministic manifest identifies source version, FLO version, selected views, generated files, and non-fatal warnings; when a process family is used it also records exact family, variant, concrete process, and process-version identity; every referenced artifact exists and is reproducible.

Standalone multi-view bundles start in 0.5. Acceptance for multi-page artifacts follows SPPM publication in 0.6. Later identity hardening belongs to 1.0.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `docs/engineering/rendering.md`, `docs/research/formal_semantics.md`.

### UR-059 · Share

Committed · Must · 0.4; 1.0

The stable SPPM visual is accessible and understandable in color-safe, monochrome, print, and common color-vision conditions.

Makes process models usable across reports, workshops, and organizational accessibility needs.

- [ ] Automated SPPM fixtures verify non-color semantic cues, contrast, legible text, monochrome output, and accessible metadata for 0.4; accessibility-specialist and practitioner reviews remain required before 1.0 stable promotion.

Swimlane and spaghetti remain maintained Yellow Belt material and value_stream remains maintained Green Belt material; the maintainer approved external review as follow-up evidence for 1.0 rather than a 0.4 tag gate.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `docs/user_guide.md`, `.roadmap/issues/backlog/defd69ce-diagram-accessibility-and-practitioner-review-protocol.md`.

### UR-064 · Publication

Committed · Must · 0.6

Users can produce deterministic multi-page SPPM publications with continuation anchors, stable step references, and child maps.

Makes long processes usable as standalone review and work-instruction documents.

- [ ] A long model produces page-aware output with stable references, deterministic warnings, strict-mode failures when hard limits cannot be met, and child-map context across the publication series.

On 2026-11-30 the maintainer moved multi-page SPPM acceptance from 0.5 to 0.6. The Riverside deadline uses a sized single-page SPPM SVG and canonical JSON.

See `docs/engineering/rendering.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

### UR-070 · Render geometry

Committed · Should · 0.4; 0.5; 0.6; 1.0

Users can request exact or bounded output width and height for single-page SPPM and later control page orientation, margins, scaling, and overflow for supported publications.

Makes one semantic map usable in 8.5-by-11-inch PDF publication and responsive HTML without trial-and-error geometry tuning.

- [ ] In 0.4, single-page SPPM width and height requests in px, in, cm, or mm resolve deterministically for fixed PDF and scalable HTML use. The renderer reflows before scaling, preserves aspect ratio and the legibility floor, exposes natural and final bounds, and fails actionably if the requested box still cannot hold readable content. It never silently clips or crushes the map. In 0.5, verify named page formats, orientation, and margins. Verify explicit pagination in 0.6.

White Belt requires sized single-page SPPM for US Letter PDF and HTML in 0.4. The default is reflow then fail below the legibility floor; expansion or unrestricted scaling requires an explicit option.

See `docs/engineering/rendering.md`, `docs/engineering/interchange.md`.

### UR-082 · Measurement missingness

Committed · Must · 0.4; 1.0

Users can distinguish omitted, invalid, unavailable, and measured-zero timing values in validation, analysis, machine output, and maintained diagrams.

Prevents missing evidence from becoming a false zero-duration claim during authoring or rendering.

- [ ] Focused fixtures prove absent queue wait is not normalized to zero; valid zero remains present; malformed timing produces diagnostics; unavailable requested statistics retain a reason; compact views may omit unavailable optional metrics but never display them as measured zero.

Approved as a 0.4 correctness and renderer-stabilization obligation independent of the later profile implementation.

See `docs/engineering/interchange.md`, `docs/user_guide.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

- Evidence `tests/integration/test_timing_correctness.py::test_invalid_timing_is_rejected_before_analysis_export_or_render`
- Evidence `tests/integration/test_timing_correctness.py::test_omitted_and_measured_zero_survive_export_inspection_and_svg`
- Evidence `tests/integration/test_timing_correctness.py::test_valid_cyclic_zero_timing_is_unavailable_rather_than_missing`
- Evidence `tests/unit/analysis/test_timing_states.py::test_invalid_optional_timing_cannot_produce_complete_lead_time`
- Evidence `tests/unit/analysis/test_timing_states.py::test_numeric_overflow_does_not_crash_or_report_partial_lead_time`
- Evidence `tests/unit/render/sppm/test_metadata.py::test_invalid_timing_accessors_never_invent_zero`

### UR-083 · Product milestone

Committed · Must · 0.4; 0.5; 0.6; 0.7; 0.8

Pre-1.0 releases unlock the modern process-improvement book in belt order: White Belt in 0.4, Yellow Belt in 0.5, Green Belt in 0.6, Black Belt in 0.7, and Master Black Belt in 0.8.

Makes the immediate book customer the explicit source of release priority while keeping the language and renderer co-equal.

- [ ] Each release view identifies the accepted book outcome and only the language, validation, exchange, and rendering work required to unlock that belt; later-belt features do not block earlier releases; completed early work keeps its historical implementation milestone.

Belt sequence accepted September 2026; Black Belt and Master Black Belt feature scope remains provisional until their specifications are ratified.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `.roadmap/issues`.

### UR-085 · Belt specification

Committed · Must · 0.7; 0.8

Black Belt and Master Black Belt features become release-blocking only after their book, language, and rendering specifications are accepted.

Prevents unverified assumptions about later curricula from displacing earlier belt delivery.

- [ ] The 0.7 and 0.8 release gates cite accepted belt specifications before implementation commitments are promoted from provisional candidates; architecture decisions may be retained earlier without implying curriculum scope.

Measurement, telemetry, conformance, variants, object-centric events, and discovery are candidates rather than inferred belt requirements until ratified.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `.roadmap/issues`.

### UR-086 · Diagnostic delivery

Committed · Must · 0.4

Users receive consistent actionable warnings and errors across commands and Python integrations while successful operations with incomplete optional data remain usable.

Existing source, analysis, and rendering diagnostics have different delivery paths; missing timing can be visible as a question mark without a corresponding command warning.

- [ ] Next-sprint delivery provides concise default stderr warnings and complete structured details without contaminating artifact stdout. Missing applicable timing, including optional fields shown as ?, is aggregated into one nonfatal timing warning per operation; measured zero is not missing. Warning-only commands retain exit 0 and Python operations retain successful values and success status. Existing fatal errors and strict geometry behavior retain their exit codes; geometry strictness does not promote missing timing to an error.

Committed 2026-10-23 and implemented with local regression verification 2026-10-25. CLI/API/artifact reports and aggregated timing warnings are covered; no patch version assigned or release published.

See `docs/user_guide.md`, `docs/engineering/compiler.md`, `docs/engineering/rendering.md`.

## Related work to check

- [Split RenderOptions by concern; separate render-specific from renderer-specific config](../render-intent-schema-and-multi-view-support/5e6b7d3a-split-renderoptions-by-concern-separate-render-specific-from-renderer-specific-config.md)
- [Build bundle orchestration layer for multi-view, multi-artifact rendering](../render-intent-schema-and-multi-view-support/6a2c8f9b-build-bundle-orchestration-layer-for-multi-view-multi-artifact-rendering.md)
- [Build bundle orchestration layer for multi-view, multi-artifact rendering](../render-intent-schema-and-multi-view-support/6a2c8f9b-bundle-orchestration.md)
- [Independent node and edge step numbering in SPPM renderer (0.6)](../render-intent-schema-and-multi-view-support/7b2d9e04-independent-node-and-edge-step-numbering-in-sppm.md)
- [Move render intent vocabulary and validation into Pydantic models (0.6)](../render-intent-schema-and-multi-view-support/a1f0c3e9-move-render-intent-vocabulary-and-validation-into-pydantic.md)
- [Complete swimlane renderer output](../spaghetti-map-enhancement-plan/22101b8f-complete-swimlane-renderer-output.md)
- [Advanced compiler wiring for sequential decisions and rework](../v0-1-core-completion/5a46cd99-advanced-compiler-wiring-for-sequential-decisions-and-rework.md)
