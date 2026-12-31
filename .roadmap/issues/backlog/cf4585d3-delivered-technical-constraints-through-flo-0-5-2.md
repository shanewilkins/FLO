---
id: cf4585d3
title: Delivered technical constraints through FLO 0.5.2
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

## Delivered technical constraints through FLO 0.5.2

Historical acceptance baseline at migration.
The contributor guide supersedes earlier register and ADR procedures.

### TR-001 · Governance

Implemented · Must · Current

Authority is assigned by domain: requirements govern product scope and release, specs govern semantics and interfaces, schemas govern serialized structure, policies govern safety and project rules, ADRs record rationale, and tests verify behavior.

Verification: A documentation review or automated check identifies the governing domain, repairs the non-authoritative artifact, and prevents planned requirements or rationale from silently changing current runtime contracts.

Governance v2 replaces the former total authority ladder.

See `CONTRIBUTING.md`, `docs/README.md`.

### TR-002 · Governance

Implemented · Must · Current

Changes are classified as scope, contract, implementation, or documentation changes and update only the affected authoritative and executable artifacts defined for that class.

Verification: Change review names the class, lists affected requirement IDs for scope or contract changes, and confirms only domain-relevant artifacts were required.

See `CONTRIBUTING.md`.

### TR-003 · Governance

Implemented · Must · Current

Controlled lifecycle status is required for normative requirement rows and ADRs; ordinary explanatory design notes do not require governance status metadata.

Verification: CI validates requirement states and ADR status values without rejecting ordinary design notes for missing status headers.

The former all-design-document status gate is retired.

See `CONTRIBUTING.md`, `docs/README.md`.

### TR-004 · Governance

Implemented · Must · Current

The user and technical requirement CSVs are normative registers with immutable IDs, controlled release and state fields, acceptance or verification criteria, contract references, and explicit decision records through 1.0 and committed post-1.0 scope.

Verification: Catalog rows use immutable unique IDs, controlled priority/release/state fields, nonblank acceptance or verification criteria, existing contract references, and a decision record for every Proposed row.

Catalog normativity and whole-path coverage through 1.0 are approved.

See `CONTRIBUTING.md`, `.roadmap/issues`.

### TR-005 · Scope

Implemented · Must · Current

Core FLO artifacts must be direct projections, summaries, or lightly enriched views of canonical process semantics; distinct analytical methodologies stay downstream.

Verification: New artifact proposals pass the three-part scope decision test before implementation.

See `docs/engineering/interchange.md`.

### TR-006 · Language

Implemented · Must · Current

The parser requires top-level spec_version and currently accepts version 0.1.

Verification: Parser and conformance fixtures reject missing or unsupported versions deterministically.

See `docs/user_guide.md`.

- Evidence `tests/unit/compiler/test_compiler_import.py::test_compile_requires_spec_version_process_and_steps`

### TR-007 · Composition

Implemented · Must · Current

Include paths resolve relative to the including source, remain within the entry source root, respect deterministic count/depth/byte budgets, merge before the current file, and reject cycles and duplicate step IDs.

Verification: Valid and invalid include fixtures cover relative resolution, containment including symlink escape, resource limits, merge precedence, cycle detection, and duplicate IDs.

See `docs/user_guide.md`, `SECURITY.md`.

- Evidence `tests/unit/adapters/test_adapters_composition.py::test_parse_adapter_rejects_duplicate_step_ids_across_includes`

### TR-008 · Compiler

Implemented · Must · Current

The compiler normalizes process-first authored steps into canonical graph-shaped IR with stable nodes and directed edges.

Verification: Equivalent inputs yield stable schema-aligned output and downstream components consume canonical IR. Strict Pydantic source models own local structure through nested subprocesses; assembly preserves annotations, omissions and scalar identity while rejecting retired fields and overlays.

See `docs/user_guide.md`, `README.md`.

- Evidence `tests/unit/compiler/test_schema_contract.py::test_compile_emits_schema_and_validates`
- Evidence `tests/unit/compiler/test_schema_contract.py::test_schema_accepts_generic_branch_and_route`
- Evidence `tests/unit/compiler/test_source_shape_contract.py::test_compile_rejects_invalid_branch_contract`
- Evidence `tests/unit/test_validate_errors.py::test_validate_ir_rejects_ambiguous_fan_out_from_task`

### TR-009 · Compiler

Implemented · Must · Current

Explicit top-level transitions or edges suppress implicit sequential synthesis.

Verification: A fixture with explicit transitions contains only declared and outcome-derived control flow, without adjacency edges.

See `docs/user_guide.md`.

### TR-010 · Compiler

Implemented · Must · Current

Without explicit transitions or edges, synthesize deterministic adjacency edges between successive non-end steps, except after a step with non-empty outcomes.

Verification: Linear and branching fixtures prove correct edge sets and absence of duplicate implicit branch edges.

See `docs/user_guide.md`.

### TR-011 · Compiler

Implemented · Must · Current

Compile outcome mappings into labeled outgoing canonical edges from the declaring step.

Verification: Branch fixture edge sources, targets, and labels match authored outcomes.

See `docs/user_guide.md`.

### TR-012 · IR schema

Implemented · Must · Current

Compiler output is schema-shaped canonical IR with process, nodes, and edges; preserves authored identity, version, ownership context, lanes, and subprocess membership; and passes schema/flo_ir.json validation.

Verification: Schema projection contains authored process ID, name, version, owner, business units, ordered lanes, and node subprocess_parent values plus required top-level fields, and CI schema validation passes without silent loss.

Current serialized hierarchy is independent of the richer subprocess presentation behavior assigned to Yellow Belt 0.5.

See `README.md`, `docs/user_guide.md`, `docs/engineering/interchange.md`, `schema/flo_ir.json`.

- Evidence `tests/unit/compiler/test_schema_contract.py::test_compile_preserves_first_class_process_context_and_hierarchy`

### TR-013 · IR schema

Implemented · Must · Current

The packaged wheel and source distribution include the generated canonical flo_ir.json runtime schema and resolve it without a source checkout.

Verification: Installed-package smoke tests locate the canonical schema; source and canonical schemas are generated from Pydantic with drift checks and no retired typed-metadata schema.

See `CHANGELOG.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

### TR-014 · Validation

Implemented · Must · Current

Enforce unique node IDs, exactly one start, and at least one end.

Verification: Narrow conformance fixtures pass or fail each invariant with deterministic diagnostics.

See `docs/user_guide.md`.

### TR-015 · Validation

Implemented · Must · Current

Every edge source and target resolves to a declared node.

Verification: Undeclared endpoint fixtures fail before rendering or export.

See `docs/user_guide.md`.

### TR-016 · Validation

Implemented · Must · Current

Every decision has at least two outgoing compiled edges.

Verification: A one-branch decision fixture fails and a two-branch fixture passes.

See `docs/user_guide.md`.

### TR-017 · Validation

Implemented · Must · Current

Every non-start node has a predecessor and every non-end node has a successor.

Verification: Disconnected-entry and dangling-exit fixtures fail independently.

See `docs/user_guide.md`.

### TR-018 · Validation

Implemented · Must · Current

Every node is reachable from start and can reach at least one end.

Verification: Unreachable and no-termination-path fixtures fail with stable diagnostic classes.

See `docs/user_guide.md`.

### TR-019 · Validation

Implemented · Must · Current

Cycles remain valid process structure and are not rejected solely for being cyclic.

Verification: A valid rework loop passes structural validation.

See `docs/user_guide.md`.

### TR-020 · Validation

Implemented · Must · Current

Queue buffer_capacity, when present, is an integer of at least 1; queue_policy is optional under current v0.1 normative semantics.

Verification: Boundary fixtures cover absent policy, capacity 1, zero, negative, and non-integer values.

See `docs/user_guide.md`.

### TR-021 · Validation

Implemented · Must · Current

Work supports cycle_time, wait_time and changeover_time profiles; queue/wait supports waiting profiles or direct work-wait references; control nodes carry no operational fields.

Verification: The independent field-by-kind cross-product covers source and canonical applicability, null declarations, work-only cycle/changeover, waiting references and control-node rejection.

See `docs/user_guide.md`.

### TR-022 · Validation

Implemented · Must · Current

When items are declared, consumes and produces references resolve to declared item IDs.

Verification: Valid and undeclared item-reference fixtures behave deterministically.

See `docs/user_guide.md`.

- Evidence `tests/unit/test_validate_errors_relations_parallel.py::test_validate_ir_rejects_consumes_with_undeclared_item`

### TR-023 · Validation

Implemented · Must · Current

When resources are declared, performed_by and uses references resolve to declared resource IDs.

Verification: Valid and undeclared resource-reference fixtures behave deterministically.

See `docs/user_guide.md`.

- Evidence `tests/unit/test_validate_errors_relations_parallel.py::test_validate_ir_rejects_resource_relations_with_unknown_resource`

### TR-024 · Validation

Implemented · Must · Current

performed_by resolves only to person resources and uses resolves only to equipment resources.

Verification: Kind-mismatch fixtures fail with actionable diagnostics.

See `docs/user_guide.md`.

- Evidence `tests/unit/test_validate_errors_relations_parallel.py::test_validate_ir_rejects_resource_relations_with_wrong_kind`

### TR-025 · Validation

Implemented · Must · Current

Handoff and rework are structured transition relations with explicit typed evidence, independent of lane changes and inferred findings.

Verification: Source and canonical contract tests reject Boolean flags, preserve optional handoff type and complete rework evidence, and distinguish explicit relations from inferred candidates.

See `docs/user_guide.md`.

### TR-026 · Validation

Implemented · Must · Current

parallel_split has at least two outgoing edges and reaches a parallel_join; parallel_join has at least two incoming edges and is reachable from a split.

Verification: Narrow valid and invalid parallel fixtures cover each rule independently.

See `docs/user_guide.md`.

### TR-027 · Metadata

Implemented · Must · Current

Time values use non-negative numeric values and canonical units s, min, hr, or d, with m retained only as a compatibility alias.

Verification: Schema and compiler fixtures cover valid units, alias normalization, negative values, and malformed shapes.

See `docs/user_guide.md`.

### TR-030 · CLI

Implemented · Must · Current

Use separate renderer and exporter registries and reject render-only flags for JSON, items or movement exports.

Verification: CLI tests prove routing separation and usage exit code 1 for invalid combinations.

See `docs/user_guide.md`.

### TR-031 · CLI

Implemented · Must · Current

Map expected failures to exit codes 1, 2, 3, 4, and 5 and unexpected failures to 70; success is 0.

Verification: CLI integration tests cover every error class and output stream.

See `docs/user_guide.md`.

### TR-032 · CLI

Implemented · Must · Current

Write payloads to stdout unless a destination is specified; write diagnostics through the stderr-oriented error path; never contaminate payload stdout with logging or telemetry.

Verification: Pipe tests parse SVG, JSON, and text payloads with verbose/logging enabled and observe diagnostics on stderr.

See `docs/user_guide.md`.

### TR-033 · CLI

Implemented · Must · Current

Input '-' reads stdin and output '-' writes stdout.

Verification: POSIX pipe integration tests cover both directions.

See `docs/user_guide.md`.

### TR-034 · Diagnostics

Implemented · Must · Current

Semantic validation messages carry stable diagnostic-style prefixes suitable for scripting and triage.

Verification: Regression tests assert stable prefixes for representative failures without overfitting full prose.

See `docs/user_guide.md`.

### TR-035 · Rendering

Implemented · Must · Current

The runtime capability matrix and docs/user_guide.md change together.

Verification: A parity test or review gate detects drift between diagram/backend support in code and the human-readable matrix.

See `docs/user_guide.md`, `src/flo/render/capability_matrix.py`.

### TR-036 · Rendering

Implemented · Must · Current

SVG is the only currently supported render backend; unsupported pairs fail early without fallback.

Verification: Capability tests cover every documented diagram and an unsupported backend request with actionable messaging.

See `docs/user_guide.md`.

### TR-037 · Rendering

Implemented · Must · Current

Rework edges are dashed; explicit rework metadata takes precedence over inferred back-edge classification.

Verification: Renderer tests cover explicit true, explicit false or ordinary, inferred back-edge, and conflicting signals.

See `docs/user_guide.md`.

### TR-038 · Flowchart

Implemented · Must · 0.2

Flowchart was retained for 0.1.x compatibility without new renderer investment and removed in 0.2.0.

Verification: The 0.2 release removes the capability, implementation path, CLI choice, tests, and active guidance while retaining migration history.

Removal is confirmed.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

### TR-039 · Swimlane

Implemented · Must · Current

Swimlane groups assigned nodes by lane, places unassigned nodes in a visible fallback surface, and preserves cross-lane transitions without redefining handoff.

Verification: SVG artifact tests cover declared lane order, discovered lanes, unassigned nodes, and cross-lane edges.

See `docs/engineering/rendering.md`.

### TR-040 · Spaghetti

Implemented · Must · Current

Movement inference is an analysis-layer concern; the renderer consumes inferred material and people routes and renders location topology.

Verification: Analysis tests verify movement inference independently of SVG artifact tests. Mixed supported spatial units normalize to metres in a shared derived location index, with tests for both movement channels and canonical input immutability.

See `docs/engineering/rendering.md`.

### TR-041 · Spaghetti

Implemented · Must · Current

Spaghetti channel selection supports material, people, and both, and people mode supports aggregate and worker-level routes.

Verification: Artifact tests verify route inclusion, grouping, labels, and deterministic aggregation counts.

See `docs/user_guide.md`, `docs/engineering/rendering.md`.

### TR-042 · Spaghetti

Implemented · Must · 0.3

Location coordinates and optional rectangle or polygon boundaries drive spatial output; missing spatial metadata follows one documented degradation/error policy.

Verification: Default mode renders only routes with two positioned endpoints, emits a stable stderr warning and visible partial-map notice with sorted omitted IDs and counts, and fails when no complete route remains; strict mode fails on any selected route with missing coordinates. Equivalent mixed-unit and metre coordinates produce identical SVG; homogeneous maps retain their authored scale.

Implemented as deterministic partial rendering by default and strict failure on request; no coordinates or automatic layout are invented.

See `docs/engineering/rendering.md`, `.roadmap/issues/backlog/a184314b-render-platform-migration-plan.md`.

- Evidence `tests/unit/test_render_artifact_backends_spaghetti.py::test_render_artifact_svg_spaghetti_partial_mode_omits_incomplete_routes`
- Evidence `tests/unit/test_render_artifact_backends_spaghetti.py::test_render_artifact_svg_spaghetti_strict_mode_rejects_partial_map`
- Evidence `tests/integration/test_cli_svg_render_options.py::test_run_spaghetti_partial_mode_warns_and_marks_artifact`
- Evidence `tests/integration/test_cli_svg_render_options.py::test_run_spaghetti_strict_spatial_rejects_partial_artifact`

### TR-043 · SPPM

Implemented · Must · Current

SPPM layout preserves canonical process meaning, decision visibility, rich node semantics, and optional metadata-backed annotations.

Verification: Representative artifact tests cover all canonical step kinds, outcomes, queues, handoffs, rework, and metadata omission.

See `docs/engineering/rendering.md`.

### TR-044 · SPPM layout

Implemented · Must · Current

Node centroids align to a rectangular grid; the layout engine produces the alignment instead of renderer-side mutation.

Verification: Geometry tests assert centroid grid intersections across the canonical corpus.

See `docs/engineering/rendering.md`.

### TR-045 · SPPM layout

Implemented · Must · Current

The primary path flows left-to-right on a dominant mainline row or ordered explicit-width wrap rows; rework uses a secondary lower row whose ordinary edge ports follow computed layout order and whose explicit return reconnects to the target's southern port.

Verification: Invariant tests identify mainline and rework paths, assert row and per-edge directed-port semantics, and render an explicit-width rework fixture without a second source.

See `docs/engineering/rendering.md`.

### TR-046 · SPPM layout

Implemented · Must · Current

No node centroid lies left of start or right of stop/end.

Verification: Corpus invariant tests enforce both horizontal boundaries.

See `docs/engineering/rendering.md`.

### TR-047 · SPPM routing

Implemented · Must · Current

Connectors are orthogonal polylines with directed arrowheads and attach through explicit midpoint ports on all four node sides.

Verification: Geometry and SVG tests assert segment orthogonality, port coordinates, and arrow direction.

See `docs/engineering/rendering.md`.

### TR-048 · SPPM layout

Implemented · Must · Current

Layout enforces non-trivial minimum horizontal and vertical node-boundary spacing.

Verification: Dense-corpus invariant tests assert configured minimum clearances.

See `docs/engineering/rendering.md`.

### TR-049 · SPPM regression

Implemented · Must · Current

Geometry- or diagnostic-affecting changes pass the SPPM invariant suite and byte-identical golden baseline drift gate.

Verification: Required commands pass in CI for the canonical corpus.

See `docs/engineering/rendering.md`, `scripts/rendering/check_sppm_baseline_drift.py`, `tests/unit/test_sppm_layout_invariants.py`.

### TR-050 · SPPM regression

Implemented · Must · Current

Generated SPPM golden artifacts are never hand-edited; intentional updates follow regeneration, diff review, clean drift check, and explanatory PR evidence.

Verification: Review tooling records regeneration provenance and PRs changing tests/golden/sppm explain accepted drift.

See `docs/engineering/rendering.md`, `scripts/rendering/build_sppm_baseline_artifacts.py`, `tests/golden/sppm`.

### TR-051 · SPPM strategy

Implemented · Must · Current

The promoted SPPM layout strategy remains frozen for normal work; the strategy matrix runs only for deliberate redesign.

Verification: Routine CI excludes the matrix and validates against the accepted baseline; redesign changes document reopening the freeze.

See `docs/engineering/rendering.md`, `src/flo/render/sppm/strategy.py`.

### TR-065 · Testing

Implemented · Must · Current

Reference fixtures demonstrate realistic models; conformance fixtures are narrow executable assertions for individual rules.

Verification: Tests load source fixtures from examples and avoid duplicating broad YAML blobs or overloading conformance cases.

See `examples/README.md`, `examples/conformance/README.md`.

### TR-072 · Documentation

Implemented · Must · Current

Current user examples do not recommend deprecated surfaces or contradict current capability and architecture decisions; historical and explanatory documents are not policed as current user guidance.

Verification: The strict documentation check validates requirement schemas and references, current user-facing deprecated-surface guidance, schema-copy synchronization, balanced Markdown fences, and high-signal contract drift without requiring status headers on ordinary design notes.

Governance v2 removes the blanket design-status gate and narrows stale-text checks to current guidance.

See `CONTRIBUTING.md`, `scripts/checks/check_docs_governance.py`.

### TR-074 · Render intent

Implemented · Must · Current

Render-intent schema vocabulary matches the maintained public renderer vocabulary or documents an explicit semantic translation.

Verification: Schema, validator, resolver, CLI, and tests agree on diagram names, spaghetti channels, and people-mode values.

Approved vocabulary: diagrams sppm/swimlane/spaghetti/value_stream; channels material/people/both; people modes aggregate/worker. Retire equipment/individual unless separately specified.

See `docs/engineering/interchange.md`, `schema/flo_ir.json`, `src/flo/process/ir/validate_render_intent.py`, `src/flo/render/options.py`.

### TR-075 · Render intent

Implemented · Must · Current

Named render views inherit process render.defaults before applying view-specific deltas.

Verification: Resolver tests prove hard defaults < profile defaults < process defaults < named view < CLI overrides, including partial nested view overrides.

The inheritance contract is approved; the current resolver selects a named view instead of merging it over process defaults.

See `docs/engineering/interchange.md`, `src/flo/app/render_intent.py`.

### TR-088 · Governance

Implemented · Must · Current

Normative authority is domain-specific rather than a total document hierarchy, and contradictions are resolved within the relevant scope, semantics, structure, policy, or verification domain.

Verification: The documentation map and checker point each governed question to one authoritative home and contain no competing total-order hierarchy.

See `CONTRIBUTING.md`, `docs/README.md`.

### TR-089 · Governance

Implemented · Must · Current

Requirement registers use the Governance v2 controlled schemas and immutable IDs; new technical rows default to cross-cutting constraints while existing feature-level IDs remain available for explicit deprecation rather than deletion.

Verification: CI validates exact headers, ID uniqueness, priority and state enums, target release values, nonblank acceptance or verification, and existing contract references.

See `CONTRIBUTING.md`, `.roadmap/issues`, `scripts/checks/check_docs_governance.py`.

### TR-090 · Governance

Implemented · Must · 0.2

The roadmap is a thematic and milestone narrative; item-level release views are derived from Target_Release in the normative registers rather than manually duplicated as a second commitment list.

Verification: A deterministic generated report groups committed requirements by release and CI detects roadmap language that conflicts with the registers.

Release-view generation and generic roadmap claim validation are implemented in the documentation governance gate.

See `CONTRIBUTING.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

### TR-096 · Render styling

Implemented · Must · 0.3

Publication background and typography resolve through one typed style contract using explicit CLI values, named-view intent, process defaults, diagrams.toml defaults, profile defaults, the selected theme, then renderer safety fallbacks; renderer-specific code consumes only resolved values.

Verification: Validation and resolver tests cover supported color syntax, ordered font-family values, bounded positive scale, partial overrides, precedence, deterministic derived text sizes, accessible fallback behavior, and byte-stable SVG output across the 0.3 publication golden corpus.

Approved for the 0.3 book-quality surface without adding per-node font or color overrides.

See `docs/engineering/interchange.md`, `docs/engineering/rendering.md`, `src/flo/app/render_intent.py`.

### TR-097 · Static timing analysis

Implemented · Must · 0.3

Canonical IR timing analysis is unit-aware, typed, deterministic, non-mutating, and distinguishes graph-wide declared totals from path-based modeled lead time.

Verification: Tests cover supported time-unit normalization, category-preserving node totals, complete linear lead time, deterministic branch ranges, missing-data coverage, changeover alias diagnostics, cycle and parallel-flow refusal, path bounds, stable JSON-compatible results, and the maintained wash-and-fold fixture.

The initial 0.1 analysis result assumes one declared changeover exposure per visited step and intentionally defers iteration and parallel elapsed-time policies.

See `docs/engineering/compiler.md`, `docs/user_guide.md`, `src/flo/process/analysis/timing.py`.

### TR-098 · Render theme architecture

Implemented · Must · 0.3

Built-in and configured diagram themes resolve through one typed renderer-neutral registry and immutable resolved-theme contract; maintained renderers consume registered semantic roles through thin adapters and may not own independent theme registries or hard-coded publication styling.

Verification: Contract tests cover the shared role schema, built-in and diagrams.toml registration, one-parent inheritance, partial overrides, cycle and unknown-parent rejection, malformed-value diagnostics, deterministic precedence and merging, compatibility with existing SPPM theme configuration, renderer adapters, accessibility checks, and byte-stable representative goldens across maintained SVG diagram families.

The shared registry supersedes expansion of the SPPM-only theme module; legacy SPPM configuration remains a migration input rather than a second source of theme truth.

See `docs/engineering/rendering.md`, `docs/engineering/interchange.md`, `docs/user_guide.md`.

### TR-105 · Architecture enforcement

Implemented · Must · Ongoing

CI enforces the simplified inward package dependency direction with recursive cycle detection, explicit inner-package prohibitions, cross-package private-import protection, a quarantined optional PM4Py bridge, registered renderer-neutral boundaries, and clean installed-wheel import smoke tests.

Verification: Import Linter reports no sibling cycles through the maintained depth and keeps every declared migration or target contract; policy tests reject cross-package private imports, backend leakage, PM4Py imports outside flo.pm4py_bridge, and PM4Py in core runtime dependencies; PR CI builds a core-only wheel, imports every packaged FLO module, and starts the installed CLI.

The four-package target replaces the superseded ten-layer direction; each migration slice must replace current-tree contracts with target contracts without broad exemptions.

See `docs/engineering/architecture.md`, `pyproject.toml`, `tests/policy/test_private_import_boundaries.py`, `tests/policy/test_optional_pm4py_boundary.py`, `tests/policy/test_renderer_architecture_boundaries.py`, `.github/workflows/ci.yml`, `scripts/release/smoke_installed_imports.py`.

### TR-106 · Canonical IR

Implemented · Must · 0.3

Canonical process semantics, FLO-typed extensions, and opaque annotations have distinct contracts; referenced items, resources, locations, and subprocess membership are explicit typed IR fields rather than conventions inside a generic metadata mapping.

Verification: Source-to-IR-to-JSON round-trip fixtures prove stable typed collections and references; Node exposes subprocess_parent directly; render intent remains a typed extension; unknown metadata round-trips without acquiring semantics; existing accepted serialized field names do not change.

Implemented with one-time compatibility normalization at the IR boundary; canonical consumers read only explicit typed fields.

See `docs/user_guide.md`, `docs/engineering/interchange.md`, `schema/flo_ir.json`.

- Evidence `tests/unit/test_ir_models_serialization.py::test_canonical_fields_roundtrip_without_metadata_shadow_copy`
- Evidence `tests/unit/compiler/test_schema_contract.py::test_compile_preserves_first_class_process_context_and_hierarchy`

### TR-107 · Static structural analysis

Implemented · Must · 0.3

Canonical IR structural analysis produces a versioned immutable result for explicit handoffs, separately labeled cross-lane handoff candidates, explicit rework evidence, topology-derived cycle regions and self-loops with internal and boundary transitions, non-rework start-to-end path lengths, node-kind classification, Lean value-class coverage, and actionable limitations without telemetry or simulation.

Verification: Representative linear, decision, handoff, lane-change, explicit-rework, cyclic, self-loop, parallel, subprocess and classification fixtures prove declaration-order independence, stable JSON, evidence preservation, bounded path enumeration, input immutability and CLI text/JSON access through flo inspect --analysis structure. Exhaustive three-node topology and deep-graph checks verify shared SCC/reachability facts.

Implemented with shared NetworkX MultiDiGraph facts for validation and analysis; only authored relations declare rework. Informational cycle regions replace source-order back-edge warnings; unsupported path/timing limitations remain explicit.

See `docs/engineering/compiler.md`, `docs/user_guide.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `src/flo/process/analysis/structure.py`.

- Evidence `tests/unit/analysis/test_structure.py::test_structure_reports_handoffs_paths_and_step_classification`
- Evidence `tests/unit/analysis/test_structure.py::test_structure_does_not_treat_backward_edge_as_authored_rework`
- Evidence `tests/unit/analysis/test_structure.py::test_path_enumeration_is_bounded`
- Evidence `tests/integration/services/test_cli_click.py::test_cli_inspect_structure_json_from_stdin_is_pure_json`
- Evidence `tests/integration/test_cycle_inspection.py::test_api_and_cli_inspect_expose_same_regions_without_changing_canonical_semantics`
- Evidence `tests/unit/analysis/test_graph_facts.py::test_sccs_match_mutual_reachability_for_every_three_node_digraph`
- Evidence `tests/unit/analysis/test_cycle_regions.py::test_acyclic_edges_against_source_order_do_not_produce_cycle_or_rework_findings`

### TR-108 · Model inspection

Implemented · Must · 0.3

Validated canonical IR and parser-owned source-composition context produce one versioned immutable inspection report covering process identity, composition, entities, lanes, paths, named views, structural diagnostics, and explicitly requested analysis or diagram readiness without promoting provenance or projection advice into process semantics.

Verification: Single-file and composed-entry fixtures prove portable include paths, deterministic summary and entity ordering, stable named-view resolution, validation-before-report behavior, ready/partial/unavailable distinctions, projection-specific missing-data findings, unsupported capability reporting, byte-stable JSON, concise text, stdin and file operation, and input immutability through flo inspect --analysis model.

Implemented with parser-owned portable composition sidecars, canonical-IR analysis, and app-owned capability injection; report JSON does not acquire checkout-specific absolute paths.

See `docs/user_guide.md`, `docs/engineering/compiler.md`, `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `src/flo/process/analysis/inspection.py`.

- Evidence `tests/unit/analysis/test_inspection.py::test_model_inspection_summarizes_context_entities_paths_and_views`
- Evidence `tests/unit/analysis/test_inspection.py::test_model_inspection_distinguishes_missing_and_unsupported_readiness`
- Evidence `tests/unit/core/test_inspect.py::test_inspect_model_json_reports_summary_and_requested_readiness`
- Evidence `tests/integration/services/test_cli_click.py::test_cli_inspect_model_from_stdin_reports_portable_entry`
