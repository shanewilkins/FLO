---
id: a7d24218
title: Review ongoing obligations and scope boundaries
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

## Review ongoing obligations and scope boundaries

Check each criterion against existing implementation and release evidence before opening implementation work.
Record prior delivery separately from outstanding verification.
Proposals require a scope decision before implementation.

### UR-037 · Configuration

Committed · Should · Ongoing

Users can optionally store named multi-view render intent in the FLO source and select a view from the CLI.

Lets one process model reproducibly produce complementary SPPM, swimlane, spaghetti, or value-stream perspectives.

- [ ] Source supports stable view IDs with optional labels, defaults plus named view deltas, shared publication/layout intent, renderer-specific subtrees, unit-bearing dimensions with bare-number pixel compatibility, --view selection, --list-views enumeration, and dominant CLI overrides.

Contract approved: stable machine IDs plus optional labels; shared publication/layout sections with renderer-specific subtrees; px/in/cm/mm dimensions with bare numbers treated as px.

See `docs/engineering/interchange.md`, `schema/flo_ir.json`.

### UR-048 · Scope boundary

Committed · Must · Out of scope

Users are not led to expect workflow execution, task scheduling, orchestration, or runtime simulation from FLO.

Keeps the product focused and avoids unsafe expectation drift.

- [ ] Product documentation and CLI surfaces do not claim or implement these runtime capabilities.

See `README.md`, `docs/manifesto.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

### UR-062 · Import

Committed · Must · Post-1.0

Users can import a documented BPMN subset into .flo with source identities and an explicit fidelity report for mapped, approximated, ignored, and unsupported constructs.

Provides a practical bridge from existing process repositories without importing BPMN complexity into the core language.

- [ ] The importer is one-way, never silently guesses unsupported semantics, preserves applicable BPMN IDs, emits valid .flo, and produces a machine- and human-readable fidelity report; BPMN export and round-trip guarantees are excluded.

Approved: one-way subset import only; no BPMN export or round-trip guarantee in the first feature.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `docs/engineering/interchange.md`.

### UR-063 · Maintain

Committed · Should · Post-1.0

Users can safely rename process entities and update references across composed FLO files with refactoring tooling.

Reduces identity-maintenance mistakes in large plain-text model sets.

- [ ] A dry run lists every affected definition and reference, write mode updates the complete include graph atomically, and validation passes after the refactor.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

### TR-029 · Metadata

Committed · Must · Ongoing

Unknown metadata keys pass through without changing process semantics and emit non-fatal warnings that identify the exact metadata path.

- [ ] CLI and fixture tests prove unknown keys are preserved, warnings are emitted off payload stdout, and known typed keys still validate strictly.

Warning behavior is approved; typed_metadata.md remains draft until implementation and documentation agree.

See `docs/README.md`, `docs/user_guide.md`.

### TR-052 · Publication

Committed · Should · Ongoing

Publication planning uses backend-neutral plan, series, page, canvas, and artifact-slot contracts with named page formats letter, a4, legal, and tabloid.

- [ ] Contract unit tests cover dimensions, margins, regions, series/page identity, and slot references.

See `docs/engineering/rendering.md`.

### TR-055 · Render architecture

Committed · Must · Ongoing

Target rendering separates FLO semantics, layout, SVG emission, and document composition.

- [ ] Package dependencies and interfaces prevent layout, renderer, and compositor responsibility leakage.

The ELK, FLO-owned SVG, and Typst direction is confirmed; Graphviz is deprecated migration code only.

See `docs/engineering/rendering.md`.

### TR-056 · Render architecture

Committed · Must · Ongoing

Use ELK for graph layout/routing where needed, FLO-owned SVG for canonical standalone graphics, and Typst for page-aware composition; Graphviz is not a supported runtime backend.

- [ ] Backend selection and package boundaries reflect the stack without browser, commercial, or Graphviz runtime dependencies.

Graphviz may appear only in clearly historical or migration context.

See `docs/engineering/rendering.md`.

### TR-057 · Render architecture

Committed · Must · Ongoing

Backend-neutral modules do not import SVG or renderer-family-specific modules; renderers do not rerun layout or redefine layout-owned route policy.

- [ ] Import-policy and geometry tests enforce boundary direction and single ownership.

See `docs/engineering/rendering.md`.

### TR-058 · Render architecture

Committed · Must · Ongoing

The layout-to-canvas handoff includes node geometry, edge endpoints, ordered polyline points, and rework semantic flags, with optional annotations and continuation metadata.

- [ ] Contract tests serialize and consume the required fields without backend-specific SVG leakage.

See `docs/engineering/rendering.md`.

### TR-059 · Render architecture

Committed · Should · Ongoing

Use an explicit small in-repo backend selector during migration instead of a runtime plugin registry.

- [ ] Selection is closed, readable, and covered by diagram/backend tests; no dynamic discovery is introduced prematurely.

See `.roadmap/issues/backlog/a184314b-render-platform-migration-plan.md`.

### TR-060 · Render architecture

Committed · Must · Ongoing

Spaghetti uses FLO-owned direct SVG for explicit coordinates; swimlane uses the ELK request/result seam; flowchart receives no new renderer investment.

- [ ] Backend tests prove explicit-spatial spaghetti direct SVG and ELK-request/result swimlane behavior, and active docs contain no Graphviz-first guidance.

The architecture direction is confirmed; stale notes must be aligned.

See `.roadmap/issues/backlog/a184314b-render-platform-migration-plan.md`.

### TR-061 · Render architecture

Committed · Must · Ongoing

Graphviz compatibility transforms may normalize presentation details but must not own or mutate ELK-owned rework path shapes.

- [ ] Compatibility tests assert no rework route-shape mutation while permitting padding/background normalization.

See `docs/engineering/rendering.md`.

### TR-062 · Render intent

Committed · Should · Ongoing

Resolved render options follow CLI, named view intent, process defaults, output profile, then renderer defaults.

- [ ] Resolver unit tests cover complete and partial nested overrides at every precedence level.

Contract approved: stable view IDs with optional labels; shared publication/layout keys plus renderer-specific subtrees; px/in/cm/mm dimensions with bare-number px compatibility.

See `docs/engineering/interchange.md`, `src/flo/app/render_intent.py`.

### TR-063 · Render intent

Committed · Must · Ongoing

Existing FLO files without render intent and existing CLI invocations remain behaviorally identical during rollout.

- [ ] Golden tests compare legacy inputs before and after resolver introduction.

See `docs/engineering/interchange.md`.

### TR-064 · Performance

Committed · Must · Ongoing

Core graph operations remain O(N + E).

- [ ] Algorithm review and performance tests reject superlinear traversal in core validation and canonical graph operations unless explicitly justified outside the core.

See `docs/manifesto.md`.

### TR-087 · BPMN import

Committed · Must · Post-1.0

The first BPMN adapter is one-way, targets a documented subset, preserves usable source IDs, emits .flo through the public writer, and generates a typed fidelity report without expanding core FLO semantics to mirror BPMN.

- [ ] Subset fixtures cover mapped, approximated, ignored, and unsupported constructs; unsupported semantics never pass silently and no BPMN export or round-trip contract exists.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `docs/engineering/interchange.md`.

### TR-113 · Belt release governance

Committed · Must · Ongoing

Release scope from 0.4 through 0.8 follows White, Yellow, Green, Black, and Master Black Belt order; later-belt features do not gate earlier releases, while semantic correctness work may move earlier when required to prevent invalid canonical IR.

- [ ] Requirement release views and roadmap sections identify the belt unlocked by each release; completed early work keeps its historical milestone; every Black Belt and Master Black Belt release gate cites an accepted belt specification before provisional candidates become binding.

The book and renderer are co-equal immediate product concerns, but curriculum linkage controls priority and unratified later-belt scope remains provisional.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `.roadmap/issues`.

### TR-118 · Release architecture integrity

Committed · Must · Ongoing

Every release, including patches, establishes a known-good baseline whose implementation, effective accepted architecture, documented responsibilities, and enforced boundaries agree. Unresolved architectural violations block the next release.

- [ ] Before tagging or publishing, review effective architecture across shipped subsystems, trace representative runtime and consumer paths, close responsibility and dependency violations through refactoring or explicitly accepted architecture changes, and retain executable boundary checks plus review evidence. Record the immutable candidate revision, applicable decisions, finding dispositions, clean-checkout platform and installed-package results, and artifact identities. Functional tests and goldens alone are insufficient; existing exclusions are not waivers. The accepted release is the next cycle baseline.

User requires architecture to be solidified before another release and every release to start from a known-good state with documented architecture and boundaries intact. Effective current architecture is distinguished from future targets. R1–R4 candidate verification and remediation are complete; tests/evidence/white_belt/white_belt_candidate_acceptance.md records the evidence. The eventual release tag remains pending.

See `CONTRIBUTING.md`, `docs/README.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

- Evidence `tests/unit/test_architecture_assessment.py::test_assessment_detects_layout_work_in_svg_emission`
- Evidence `tests/unit/test_architecture_assessment.py::test_assessment_detects_consumer_reconstructing_engine_and_emitter_sequence`
- Evidence `tests/unit/test_architecture_assessment.py::test_representative_render_paths_agree_and_preserve_canonical_ir`
- Evidence `tests/policy/test_render_runtime_dependencies.py::test_no_browser_runtime_in_product_rendering`
- Evidence `tests/policy/test_importlinter_contracts.py::test_neutral_import_contract_rejects_new_module_regressions`
- Evidence `tests/policy/test_importlinter_contracts.py::test_fast_architecture_checks_are_required_local_hooks`
- Evidence `tests/policy/test_renderer_architecture_boundaries.py::test_all_neutral_modules_have_a_dependency_contract`
- Evidence `tests/policy/test_renderer_architecture_boundaries.py::test_neutral_modules_cannot_import_the_render_facade`
- Evidence `tests/unit/test_render_execution.py::test_golden_builder_consumes_one_public_execution`
- Evidence `tests/unit/test_render_execution.py::test_observed_execution_uses_one_engine_call_and_preserves_artifact`
- Evidence `tests/unit/test_render_execution.py::test_observer_mutation_cannot_change_production_geometry`
- Evidence `tests/policy/test_render_execution_contract.py::test_golden_render_dependencies_are_only_public_execution_and_options`
- Evidence `tests/unit/test_elk_policy_ownership.py::test_neutral_engine_does_not_dispatch_on_diagram_names_or_strategy_environment`
- Evidence `tests/unit/test_elk_policy_ownership.py::test_core_runs_only_the_explicit_transform_and_observes_its_result`
- Evidence `tests/unit/test_elk_policy_ownership.py::test_serialized_settings_are_detached_from_the_request`
- Evidence `tests/unit/test_elk_policy_ownership.py::test_diagram_builders_supply_independent_policy`
- Evidence `tests/unit/test_elk_policy_ownership.py::test_auxiliary_edges_are_excluded_by_supplied_identity_not_reserved_prefix`
- Evidence `tests/unit/test_sppm_routed_geometry.py::test_finalization_is_repeatable_and_does_not_modify_engine_geometry`
- Evidence `tests/unit/test_sppm_routed_geometry.py::test_svg_consumes_supplied_positions_routes_canvas_and_correction_membership`
- Evidence `tests/unit/test_sppm_routed_geometry.py::test_execution_captures_geometry_before_svg_emission`
- Evidence `tests/unit/test_sppm_routed_geometry.py::test_visible_lanes_canvas_and_correction_connectors_are_finalized_together`
- Evidence `tests/policy/test_render_execution_contract.py::test_sppm_svg_emitter_has_an_enforced_layout_policy_boundary`
- Evidence `tests/unit/test_sppm_final_scene.py::test_scene_resolves_attachments_all_annotation_kinds_and_occupied_bounds`
- Evidence `tests/unit/test_sppm_final_scene.py::test_emitter_consumes_supplied_scene_even_when_policy_is_disabled`
- Evidence `tests/unit/test_sppm_final_scene.py::test_strict_scene_diagnostics_fail_before_emission`
- Evidence `tests/unit/test_sppm_final_scene.py::test_public_execution_exposes_final_scene_and_viewport_metadata`

## Related work to check

- [Split RenderOptions by concern; separate render-specific from renderer-specific config](../render-intent-schema-and-multi-view-support/5e6b7d3a-split-renderoptions-by-concern-separate-render-specific-from-renderer-specific-config.md)
- [Build bundle orchestration layer for multi-view, multi-artifact rendering](../render-intent-schema-and-multi-view-support/6a2c8f9b-build-bundle-orchestration-layer-for-multi-view-multi-artifact-rendering.md)
- [Build bundle orchestration layer for multi-view, multi-artifact rendering](../render-intent-schema-and-multi-view-support/6a2c8f9b-bundle-orchestration.md)
- [Independent node and edge step numbering in SPPM renderer (0.6)](../render-intent-schema-and-multi-view-support/7b2d9e04-independent-node-and-edge-step-numbering-in-sppm.md)
- [Move render intent vocabulary and validation into Pydantic models (0.6)](../render-intent-schema-and-multi-view-support/a1f0c3e9-move-render-intent-vocabulary-and-validation-into-pydantic.md)
- [Complete swimlane renderer output](../spaghetti-map-enhancement-plan/22101b8f-complete-swimlane-renderer-output.md)
- [Clean up validation serializer and tooling debt](../v0-1-core-completion/c3e08eb2-clean-up-validation-serializer-and-tooling-debt.md)
