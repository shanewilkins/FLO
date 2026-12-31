---
id: 569975c2
title: Delivered user outcomes through FLO 0.5.2
priority: medium
status: closed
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

## Delivered user outcomes through FLO 0.5.2

Historical acceptance baseline at migration.
The contributor guide supersedes earlier register and ADR procedures.

### UR-001 · Authoring

Implemented · Must · Current

Users can describe ordinary organizational processes in a minimal, declarative, human-authorable FLO file without learning graph, IR, renderer-configuration, or execution concepts.

Keeps process models readable, portable, and versionable.

Verification: A valid minimal source can express a named process with stable step IDs, start, work, and end steps; advanced metadata remains optional and the model compiles without scripting constructs.

See `docs/user_guide.md`, `docs/manifesto.md`.

### UR-002 · Authoring

Implemented · Must · Current

Every FLO source declares a supported spec_version; the current supported value is 0.1.

Makes language evolution and migration explicit.

Verification: Missing or unsupported spec_version is rejected with an actionable diagnostic.

See `docs/user_guide.md`.

- Evidence `tests/unit/compiler/test_compiler_import.py::test_compile_requires_spec_version_process_and_steps`
- Evidence `tests/unit/test_core.py::test_run_content_empty_is_rejected`

### UR-003 · Authoring

Implemented · Must · Current

Users assign stable, unique IDs to steps and process entities.

Allows reliable references, diffs, diagnostics, and telemetry alignment.

Verification: Duplicate step IDs are rejected and IDs survive compilation into canonical IR.

See `docs/user_guide.md`.

- Evidence `tests/unit/compiler/test_source_shape_contract.py::test_compile_rejects_duplicate_ids_across_subprocess_hierarchy`

### UR-004 · Authoring

Implemented · Must · Current

Users can author ordinary control flow as an ordered steps list without writing every edge.

Reduces ceremony for common linear processes.

Verification: When no explicit transitions or edges exist, adjacent non-end steps are connected deterministically, except branching steps with outcomes.

See `docs/user_guide.md`.

### UR-005 · Authoring

Implemented · Must · Current

Users can define labeled decision branches locally with outcomes.

Makes branching readable near the decision that owns it.

Verification: Outcome labels compile to outgoing edges and every decision has at least two outgoing compiled edges.

See `docs/user_guide.md`.

### UR-006 · Authoring

Implemented · Must · Current

Advanced users can author explicit transitions or edges for non-local control flow.

Supports complex models without making graph-first authoring the default.

Verification: An explicit transition list takes precedence over implicit sequential synthesis and supports labels, handoff, rework, edge type, and metadata.

See `docs/user_guide.md`.

### UR-007 · Authoring

Implemented · Must · Current

Users can compose large models from relative include files.

Allows maintainable modular process models.

Verification: Includes load relative to the current file, remain inside the source trust root, respect deterministic resource limits, merge before the entry file, and reject cycles and duplicate step IDs.

See `docs/user_guide.md`, `SECURITY.md`.

### UR-008 · Process model

Implemented · Must · Current

Users can give a process stable identity, a display name, version information, ownership context, and metadata.

Preserves business context around the process definition.

Verification: Canonical IR retains explicit process ID, display name, version, ownership context, and supplied metadata through canonical export; process version is not dropped or conflated with FLO spec_version.

Authored integer and string process.version values are preserved as first-class canonical IR identity and emitted by supported JSON export without conflation with spec_version.

See `README.md`, `docs/user_guide.md`.

- Evidence `tests/unit/compiler/test_schema_contract.py::test_compile_preserves_first_class_process_context_and_hierarchy`
- Evidence `tests/unit/test_ir_models_serialization.py::test_process_context_roundtrips_through_internal_shape`

### UR-009 · Process model

Implemented · Must · Current

Users can declare typed items that flow through a process, with material and information as canonical kinds.

Supports mixed physical and information flows.

Verification: Canonical items validate by ID and kind and are referenceable through consumes and produces.

See `docs/user_guide.md`.

- Evidence `tests/unit/ir/test_canonical_entity_contract.py::test_canonical_entity_requires_identity_name_and_kind`
- Evidence `tests/unit/test_validate_errors_relations_parallel.py::test_validate_ir_rejects_consumes_with_undeclared_item`

### UR-010 · Process model

Implemented · Must · Current

Users can declare typed resources, with person and equipment as canonical kinds.

Makes performers and enabling equipment explicit.

Verification: Resources validate by ID and kind and are referenceable through performed_by and uses.

See `docs/user_guide.md`.

- Evidence `tests/unit/ir/test_canonical_entity_contract.py::test_canonical_entity_requires_identity_name_and_kind`
- Evidence `tests/unit/test_validate_errors_relations_parallel.py::test_validate_ir_rejects_resource_relations_with_unknown_resource`

### UR-011 · Process model

Implemented · Must · Current

Users can declare first-class locations and optional spatial metadata.

Enables movement and facility-layout analysis without changing core control flow.

Verification: Steps can reference declared locations and locations may carry coordinates, units, kinds, and optional area boundaries.

See `docs/user_guide.md`.

### UR-012 · Process model

Implemented · Must · Current

Users can relate steps to items, people, equipment, and locations with canonical relations.

Describes what work transforms, who performs it, what enables it, and where it occurs.

Verification: consumes, produces, performed_by, uses, and location references validate against declared entities and compatible kinds.

See `docs/user_guide.md`.

- Evidence `tests/unit/test_validate_errors_relations_parallel.py::test_validate_ir_rejects_resource_relations_with_wrong_kind`

### UR-013 · Process model

Implemented · Must · Current

Users can model work and control points with start, end, task, system_task, queue, wait, decision, subprocess, parallel_split, and parallel_join step kinds.

Covers the current process-first vocabulary without BPMN-scale complexity.

Verification: Each canonical step kind parses, compiles, validates, and is preserved for projections; nested subprocess membership survives canonical JSON export independently of future presentation choices.

See `docs/user_guide.md`, `docs/engineering/interchange.md`.

### UR-014 · Timing

Implemented · Must · Current

Users model queue delay separately from active work and setup or changeover time.

Preserves Lean diagnostic meaning and points to the right improvement method.

Verification: Work steps and queue/wait states support waiting profiles; queue/wait may project a direct work wait reference. Active processing and setup belong only on work kinds, and references do not duplicate elapsed contributions.

See `docs/user_guide.md`.

### UR-015 · Control flow

Implemented · Must · Current

Users can represent cycles and rework explicitly without making rework a step kind.

Models real iterative processes while keeping rework semantics visible.

Verification: Cycles are valid; rework is an edge relation and rework edges remain distinguishable in outputs.

See `docs/user_guide.md`.

### UR-016 · Control flow

Implemented · Must · Current

Users can mark a transition as a handoff independently of lane changes and rework.

Captures responsibility or custody transfer explicitly.

Verification: handoff accepts a structured relation object with optional type and extensions, may coexist with structured rework, and remains distinct from inferred lane-change candidates.

See `docs/user_guide.md`.

### UR-017 · Control flow

Implemented · Must · Current

Users can model true concurrent paths with explicit parallel split and join steps.

Distinguishes all-of concurrency from ordinary one-of branching.

Verification: Splits have at least two outgoing edges and reach a join; joins have at least two incoming edges and are reachable from a split.

See `docs/user_guide.md`.

### UR-018 · Validation

Implemented · Must · Current

Users can validate a model without rendering or exporting it.

Supports fast authoring feedback and CI checks.

Verification: flo validate parses, compiles, and reports structural and semantic failures with the documented exit class.

See `docs/user_guide.md`.

### UR-020 · Compilation

Implemented · Must · Current

Equivalent supported source forms compile deterministically to one canonical graph-shaped IR.

Creates a stable basis for rendering, analysis, and downstream integration.

Verification: Repeated compilation of equivalent input yields schema-aligned nodes and edges with stable IDs and no guessed ambiguous semantics.

See `README.md`, `docs/user_guide.md`.

### UR-021 · Export

Implemented · Must · Current

Users can export canonical schema-shaped JSON.

Provides a machine-readable integration artifact.

Verification: flo export emits JSON conforming to schema/flo_ir.json and preserves process, node, and edge structure.

See `README.md`, `docs/user_guide.md`.

### UR-022 · Export

Implemented · Should · Current

Users can export human-readable item and resource summaries.

Supports operational review without parsing JSON.

Verification: The items export returns a readable summary from canonical process items and resources.

See `README.md`, `docs/user_guide.md`.

### UR-023 · Export

Implemented · Should · Current

Users can export inferred movement summaries.

Supports operational movement analysis outside a diagram.

Verification: The movement export returns material and/or people movement information derived from canonical semantics.

See `README.md`, `docs/user_guide.md`.

### UR-025 · Rendering

Implemented · Must · Current

Users can select swimlane, spaghetti, or SPPM diagram semantics where supported.

Provides views for responsibility, movement, and rich process mapping.

Verification: Each listed diagram supports the documented current SVG backend pairing and preserves its normative semantics.

Flowchart was available only through 0.1.x and is removed in 0.2.0.

See `docs/user_guide.md`, `docs/engineering/rendering.md`.

### UR-026 · Rendering

Implemented · Must · 0.2

Users are guided to maintained diagram surfaces after flowchart direct SVG rendering was removed in 0.2.0.

Avoids investing in a removed output surface.

Verification: Current docs list swimlane and SPPM as maintained alternatives and no current quick workflow recommends flowchart.

Removal confirmed; active guidance must not present flowchart as a supported renderer.

See `README.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `docs/user_guide.md`.

### UR-027 · Swimlane

Implemented · Must · Current

Users can organize process steps by responsibility lane while keeping unassigned steps visible.

Makes ownership and cross-responsibility flow understandable even with partial metadata.

Verification: Assigned nodes are grouped by lane, unassigned nodes remain renderable, and cross-lane edges remain understandable.

See `docs/engineering/rendering.md`.

### UR-028 · Spaghetti

Implemented · Must · Current

Users can visualize material movement, people movement, or both.

Supports focused waste and travel-path analysis.

Verification: Channel selection produces the requested movement surface from canonical item, resource, and location semantics.

See `docs/engineering/rendering.md`, `docs/user_guide.md`.

### UR-029 · Spaghetti

Implemented · Should · Current

Users can aggregate people movement by location pair or inspect worker-level movement when identity data exists.

Balances overview and staffing-specific analysis.

Verification: Aggregate mode combines routes; worker mode distinguishes available worker identities and degrades predictably when identity is absent.

See `docs/user_guide.md`, `docs/engineering/rendering.md`.

### UR-030 · Spaghetti

Implemented · Must · Current

Spaghetti maps use declared locations and optional spatial boundaries, with predictable degradation when spatial metadata is incomplete.

Allows useful maps before perfect facility data exists.

Verification: Known coordinates and boundaries are honored; incomplete positions or performer metadata produce usable output or actionable diagnostics rather than silent corruption.

See `docs/engineering/rendering.md`, `docs/user_guide.md`.

### UR-031 · SPPM

Implemented · Must · Current

Users can render a rich process map with Lean value class, timing, performer, queue, decision, and rework information.

Supports operational communication, work instruction, review, and continuous improvement.

Verification: SPPM preserves process semantics and visibly distinguishes value class, decisions, queues, outcomes, and rework where data exists.

See `docs/engineering/rendering.md`, `docs/user_guide.md`.

### UR-032 · SPPM

Implemented · Should · Current

Users can choose built-in or configured SPPM themes, including print and monochrome treatments.

Supports screen, print, and organization-specific presentation needs.

Verification: Known themes resolve deterministically; malformed or missing custom themes fall back to the built-in default with readable output.

See `docs/user_guide.md`.

### UR-033 · SPPM

Implemented · Should · Current

Users can control orientation, wrapping, fit, spacing, label density, truncation, numbering, and output profile through intent-oriented options.

Makes dense maps readable without exposing raw geometry knobs.

Verification: Documented controls validate before render, combine deterministically, and produce repeatable SVG.

See `docs/user_guide.md`, `docs/engineering/rendering.md`.

### UR-035 · Publication

Implemented · Must · 0.2

Users can produce deterministic standalone SPPM SVG artifacts with publication context.

Makes process maps usable as self-contained review and work-instruction artifacts before multi-page publication ships.

Verification: The single-page SPPM publication plan supplies enabled header and footer content, named page-format geometry, and deterministic context rows; the SVG renderer emits those bands without changing the process layout or requiring pagination.

Standalone publication context shipped in 0.2. Multi-page publication acceptance is scheduled for 0.6.

See `docs/engineering/rendering.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

### UR-036 · Configuration

Implemented · Should · Current

Users can apply SPPM profile and diagrams.toml defaults while explicit CLI flags retain highest precedence.

Makes repeatable rendering configurable without losing one-off overrides.

Verification: Resolution order is CLI, explicit config keys, preset overrides, then built-in defaults for current configuration surfaces.

See `docs/user_guide.md`.

### UR-038 · CLI

Implemented · Must · Current

Users can read a model from stdin and write payloads to stdout using '-' paths.

Supports POSIX pipelines and automation.

Verification: Input '-' reads stdin; output '-' writes stdout; payloads remain parse-safe.

See `docs/user_guide.md`.

### UR-039 · CLI

Implemented · Must · Current

Users and automation can rely on stable exit-code meanings for success, usage, parse, compile, validation, render, and internal errors.

Makes CI integration predictable.

Verification: Exit codes 0, 1, 2, 3, 4, 5, and 70 map to the documented classes.

See `docs/user_guide.md`.

### UR-040 · CLI

Implemented · Must · Current

Unsupported diagram/backend requests fail early with an actionable usage error instead of silently switching backends.

Prevents surprising or misleading artifacts.

Verification: The error includes requested diagram, requested backend, and supported backends and returns exit code 1 before dispatch.

See `docs/user_guide.md`.

### UR-041 · CLI

Implemented · Must · Current

Render-only options are rejected when a non-render export is requested.

Prevents meaningless option combinations and ambiguous output.

Verification: JSON, items and movement export combined with render-only flags returns usage exit code 1.

See `docs/user_guide.md`.

### UR-044 · Analytics

Implemented · Should · 0.3

Users can obtain static analysis for handoffs, rework, path length, and step classification without telemetry.

Delivers improvement insight from the designed process alone.

Verification: Analysis outputs have a stable schema, representative fixtures, and actionable diagnostics.

Implemented through flo inspect --analysis structure with deterministic text and JSON reports; inference signals remain distinct from authored semantics.

See `docs/engineering/compiler.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

- Evidence `tests/unit/analysis/test_structure.py::test_structure_reports_handoffs_paths_and_step_classification`
- Evidence `tests/unit/core/test_inspect.py::test_inspect_structure_json_is_stable_and_machine_readable`

### UR-047 · Artifact conversion

Implemented · Could · Current

Users can derive raster or PDF convenience graphics from canonical SVG using external tooling until FLO owns those paths.

Supports consumers that cannot embed SVG without making raster/PDF the canonical diagram truth.

Verification: Documentation clearly states FLO emits SVG directly and conversion is external; derived artifacts preserve visual fidelity.

See `docs/user_guide.md`, `docs/engineering/interchange.md`.

### UR-053 · Understand

Implemented · Should · 0.3; 1.0

Users can inspect a model's process summary, includes, entities, paths, available views, and data missing for a requested analysis or diagram.

Lets authors understand model completeness before tuning a render or interpreting an analysis.

Verification: A stable inspect report works for a single file or composed entry model and distinguishes invalid data, absent optional data, and projection-specific readiness advice; accepted family support also enumerates variants, dimensions, concrete identities, versions, and source composition.

The 0.3 single-process report is implemented; any process-family extension remains a 1.0 concern unless a ratified belt specification requires it.

See `docs/user_guide.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `docs/engineering/interchange.md`, `docs/research/formal_semantics.md`.

- Evidence `tests/unit/analysis/test_inspection.py::test_model_inspection_summarizes_context_entities_paths_and_views`
- Evidence `tests/integration/services/test_cli_click.py::test_cli_inspect_model_reports_portable_composition`

### UR-071 · White Belt book

Implemented · Must · 0.3

Users can build a correct book-sized wash-and-fold process image deterministically from maintained FLO source.

Unlocks the White Belt process-mapping material without relying on a broken historical Graphviz asset or a manually edited diagram.

Verification: A dedicated White Belt wash-and-fold corpus case uses the maintained explicit-queue process semantics and produces a legible compact SVG with coherent sequence routing, no clipped or overlapping content, and no broken row-boundary connectors; a documented clean-checkout command regenerates the artifact byte-identically; the SPPM drift gate protects its SVG and normalized layout; and the book-consumed asset is copied or verified from that generated artifact without hand editing.

Implemented as the washnfold_white_belt book-profile corpus case with four deterministic LR continuation rows; placement-core node packing; explicit boundary corridors; overlap and orthogonality invariants; byte-stable SVG and layout goldens; and a generated-only book asset copy/check command.

See `docs/engineering/rendering.md`, `examples/conformance/sppm_corpus.json`, `scripts/rendering/build_sppm_baseline_artifacts.py`, `scripts/rendering/check_sppm_baseline_drift.py`, `scripts/rendering/build_white_belt_book_artifact.py`, `docs/user_guide.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

### UR-072 · Publication styling

Implemented · Should · 0.3

Users can choose a deterministic publication background color, font family, and typography scale through named themes, profiles, reusable render intent, and explicit overrides.

Provides meaningful book and report customization without exposing per-element styling complexity.

Verification: Supported SVG publication views accept a validated canvas background, an ordered font-family value, and a bounded typography scale; the settings follow the standard render-intent precedence; apply consistently to header, body, footer, and derived text sizes; preserve legibility; and produce byte-identical output for identical resolved input.

The publication-quality styling surface shipped in 0.3. White Belt single-page physical geometry belongs to 0.4. Multi-page composition belongs to 0.6.

See `docs/engineering/interchange.md`, `docs/engineering/rendering.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

### UR-073 · Analyze

Implemented · Must · 0.3

Users can inspect declared cycle, queue-wait, setup or changeover, and modeled lead time without FLO silently combining incompatible paths or inventing missing measurements.

Makes Lean timing summaries trustworthy enough to support current-state and future-state comparison.

Verification: Validated canonical IR produces unit-normalized node contributions, declared graph totals, deterministic acyclic path summaries, a single modeled lead time only for one complete path, and min/max path values for complete alternatives; missing timing, cycles, parallel flow, ambiguous aliases, and bounded-path limits produce explicit diagnostics.

The canonical-IR engine is exposed through flo inspect as concise text or deterministic JSON and supplies derived SPPM publication-footer timing without renderer-side arithmetic.

See `docs/engineering/compiler.md`, `docs/user_guide.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

### UR-074 · Diagram theming

Implemented · Should · 0.3

Users can select, create, and centrally adjust named themes that apply shared publication styling and semantic visual roles consistently across maintained SVG diagrams.

Lets teams create recognizable book, print, screen, and organization-specific diagram systems without editing renderer code or repeating style values in every process.

Verification: A top-level diagrams.toml theme registry supports built-in and user-defined names, one-parent inheritance with partial overrides, shared canvas and typography settings, semantic color roles, registered renderer extensions, profile/render-intent/CLI selection, actionable validation diagnostics, accessible fallbacks, and byte-identical output for identical resolved inputs; per-node arbitrary styling is not required.

Approved as a shared cross-diagram theme system; migrate the existing SPPM-only registry through a compatibility adapter rather than creating parallel theme mechanisms.

See `docs/engineering/rendering.md`, `docs/engineering/interchange.md`, `docs/user_guide.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.
