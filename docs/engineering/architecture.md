# Software architecture

Follow a request from the application through source validation and semantic processing to presentation.
The [rendering contract](rendering.md) covers diagram-specific boundaries.

- [Simplified Package Architecture And PM4Py Boundary](#simplified-package-architecture-and-pm4py-boundary)
- [Pydantic Source And Render Inputs](#pydantic-source-and-render-inputs)
- [Architecture validation: White Belt candidate](#architecture-validation-white-belt-candidate)

## Rewrite target

The [Rust compiler decision](adr/rust_compiler.md) applies to the new implementation.
The table describes planned boundaries within one Cargo workspace.
Create each crate when its first consumer needs it.

| Crate | Owns | Workspace dependencies |
|---|---|---|
| `flo-core` | Semantic types, shared values and operations independent of YAML and Python | None |
| `flo-compiler` | Reading, syntax, binding, checking and diagnostics | `flo-core` |
| `flo-conformance` | Histories, visit evidence, conformance checks and bounded witnesses | `flo-core` |
| `flo-exchange` | Private projections, archives, replay and one-way migration | `flo-core`, `flo-compiler`, `flo-conformance` |
| `flo-python` | Private PyO3 bindings | `flo-core`, `flo-compiler`, `flo-conformance`, `flo-exchange` |
| `flo-cli` | Later native command handling, filesystem access and presentation | `flo-compiler`, `flo-core` |

The first five crates now build in the workspace.
The conformance tests use the compiler to load fixtures.
The conformance library has no parser dependency.
The [history and identity notes](compiler.md#private-histories-and-identity) describe the interface between the semantic model and the checker.
The released Python architecture below remains in effect during the trial.

## Simplified Package Architecture And PM4Py Boundary

Decision record · [Simplified Package Architecture And PM4Py Boundary](adr/simplified_package_architecture.md)

FLO organizes its implementation around four substantive internal packages plus two leaf modules:

- `flo.process`: stable process-domain contracts, including canonical ProcessIR,
  ObservedEventIR, semantic validation, static process analysis, schema
  projection, and serialization
- `flo.source`: `.flo` and YAML parsing, include resolution, source diagnostics,
  and compilation into `flo.process` values
- `flo.render`: renderer-neutral projection, layout, SVG generation,
  publication composition, and themes, separated internally where useful but
  retained as one top-level subsystem
- `flo.app`: CLI commands, configuration, use-case orchestration, file I/O,
  logging, and telemetry
- `flo.errors`: architecture-neutral error contracts
- `flo.pm4py_bridge`: the single optional PM4Py integration boundary

No additional top-level package is introduced merely to represent a conceptual
layer. A new package requires demonstrated independent ownership, dependency,
or release pressure that cannot be expressed clearly as a module within one of
these packages.

### Import Direction

```mermaid
flowchart TB
    User[CLI or Python caller] --> App["flo.app<br/>composition and runtime"]

    App --> Source["flo.source<br/>parse and compile"]
    App --> Process["flo.process<br/>process and observation IRs"]
    App --> Render["flo.render<br/>layout and publication"]
    App -. mining command only .-> Bridge["flo.pm4py_bridge<br/>optional adapter"]

    Source --> Process
    Render --> Process
    Bridge --> Process
    Bridge --> PM4Py["PM4Py<br/>parsing and mining engine"]

    App --> Errors["flo.errors"]
    Source --> Errors
    Process --> Errors
    Render --> Errors
    Bridge --> Errors

    classDef inner fill:#e8f5e9,stroke:#2e7d32,color:#1b1b1b;
    classDef outer fill:#e3f2fd,stroke:#1565c0,color:#1b1b1b;
    classDef optional fill:#fff3e0,stroke:#ef6c00,color:#1b1b1b;
    class Process,Errors inner;
    class App,Source,Render outer;
    class Bridge,PM4Py optional;
```

Arrows mean "may import." Absence of an arrow means the import is forbidden.
In particular:

- `process` imports none of `source`, `render`, `app`, or `pm4py_bridge`
- `source` and `render` are peers and do not import one another
- `render` never imports PM4Py or mining implementations
- `pm4py_bridge` imports `process` and PM4Py, but not `source`, `render`, or `app`
- `app` is the composition root and is the only package that coordinates all
  product capabilities

### PM4Py Ownership Boundary

PM4Py owns supported event-log decoding and mining algorithms. FLO owns:

- explicit CSV mapping and other user-facing import choices
- stable ProcessIR and ObservedEventIR contracts
- normalization from PM4Py values into those contracts
- deterministic identity, provenance, diagnostics, and reproducibility data
- Lean-specific semantics and static analysis
- conversion of supported mining results into candidate ProcessIR
- deterministic diagrams and publication artifacts

PM4Py DataFrames, EventLog values, OCEL values, Petri nets, process trees, and
algorithm result dictionaries do not cross the bridge. Every conversion that
can lose meaning returns explicit fidelity diagnostics and may refuse an
unsupported conversion. Discovery never silently promotes a candidate into
authored process truth.

PM4Py is an optional dependency group and is imported lazily by the bridge.
Installing core FLO must not install PM4Py, pandas, or other mining dependencies.
FLO will not introduce a generic mining-provider framework before a second real
provider requires one.

Before model-based conformance is implemented, FLO must define the supported
formal conversion of decisions, parallel flow, subprocesses, rework, and other
language semantics into PM4Py model types. An unsupported or ambiguous semantic
conversion fails explicitly rather than using a visually similar graph.

### Enforcement

CI enforces both the migration state and the target state:

1. Import Linter keeps recursive sibling-cycle detection enabled.
2. Each target package receives explicit forbidden-import contracts in the same
   change that creates it; a move is not complete while its inward dependencies
   are enforced only by convention.
3. The private-import policy forbids importing another top-level package's
   underscore-prefixed implementation modules.
4. An AST policy test permits direct `pm4py` imports only from
   `flo.pm4py_bridge` and rejects PM4Py as a core runtime dependency.
5. The ordinary clean-wheel smoke job installs core FLO without mining
   dependencies, imports every core module, and starts the CLI.
6. A future mining job installs the optional dependency group and runs bridge
   normalization, fidelity, discovery, and conformance contract tests.
7. Existing renderer-neutral and layout-to-SVG boundary tests remain in force
   inside the consolidated `render` package.
8. `flo.errors` and `flo.diagnostics` are leaf contracts: neither may depend,
   directly or indirectly, on a product subsystem or the public API facade.
9. `[tool.flo_architecture.interfaces]` declares exact modules available across
   subsystem boundaries. Descendants are not implicitly exposed, and wildcard
   imports and private symbols remain forbidden. These are internal integration
   contracts, not additions to the supported external Python API. The root
   `flo`/`flo.api` facade is for callers; subsystems cannot import back through it.
   The fast architecture gate and release assessment enforce this manifest.

During migration, current-package Import Linter contracts remain active. They
are replaced, not broadly exempted, as modules move. Compatibility facades are
allowed only for documented public imports and may not become dependencies of
new internal code.

## Pydantic Source And Render Inputs

Historical decision · [Pydantic Source And Render Inputs](adr/pydantic_source_and_render_inputs.md)

Pydantic models in `flo.source.models` own strict authored shapes for process
identity/context, recursive steps and attrs, explicit transitions, named target
shorthand, and effective branch configuration. The compiler validates these
shapes before normalization. Normalization and IR assembly trust that boundary;
their superseded structural guards are removed.

Include composition uses a partial source model: validate shapes for fields
present in each fragment before merging, without requiring standalone process
identity or a complete flow. The composed document then passes the full source
model and domain validators. Both child spellings require a subprocess owner.
Known collection shapes are checked at all supported placements rather than
silently selecting around malformed legacy input.

Canonical and legacy collections compose additively across supported placements;
duplicate IDs remain errors, not an inheritance/override feature. Explicit
language versions must be supported and agree; fragments may omit them.
Unknown metadata retains its existing overlay behavior. Composition privately
tracks authored container origins so post-merge diagnostics can recover the
original file, indices, excerpts, and include chain without adding provenance
to canonical IR or exchange.

The validated models do not replace the authored mapping passed to assembly.
This preserves omitted keys, integer/string version identity, unknown metadata,
child spelling, boolean outcome names, and existing attrs-overlay precedence.
Effective branch and named-target shapes are validated after that overlay is
selected. Source-specific identity uniqueness and route ownership remain
explicit, as do canonical IR reference, graph, timing, and quantity semantics.

Model errors adapt to compiler-compatible failures carrying a typed location.
Diagnostics traverse YAML nodes to locate nested authored paths and retain
existing error codes and suggestions. Model-library validation dumps are not
exposed as the public error format. Existing enrichment remains available for
non-model producers; this does not implement common diagnostic delivery.

`flo.render.options.RenderInput` is the single model used by application input
validation and `RenderOptions.from_mapping`. It derives fields, types, and
defaults from the immutable dataclass, adds boundary parsers, and applies a
declarative alias table plus existing profile/projection/footer policy. A small
reflection step avoids maintaining a second field/default catalog. The model
stays in the render package so renderer consumers do not depend on application
code. Themes retain their dedicated semantic resolver.

Application validation retains only authored options and normalized positive
integers; model defaults do not become CLI overrides ahead of source render
intent resolution. Render mappings resolve profiles, dimensions, and derived
pixel bounds after the final input selection.

### Authority and compatibility

The core language and CLI specifications remain normative. Source models are
the implementation owner for structural checks; they are not a replacement
public source format or a new canonical schema. Published IR JSON Schemas and
schema projection are unchanged. Existing conformance/schema tests and the
release corpus guard agreement through source-to-IR-to-export/render paths.

Internal IR, geometry, and analysis dataclasses remain appropriate. This change
does not expand Pint beyond the accepted spatial trial, add inferred units,
reinterpret duration aliases, or move graph/domain rules into model callbacks.

### Validation

Regression coverage includes both child spellings, nested attrs locations,
process identity errors, annotation/omission/scalar preservation, effective
branch overlay, names resembling validation internals, and CLI/render alias and
invalid-value parity. Full-suite coverage, architecture/import checks, golden
artifact checks, and distribution import smoke checks remain the applicable
verification surfaces.

## Architecture validation: White Belt candidate

Historical White Belt assessment, 24 October 2026.

### Current disposition

| Finding | Disposition | Enforced boundary |
| --- | --- | --- |
| AF-001: placement during SVG emission | Closed by R3a/R3b | RoutedGeometry and FinalScene precede emission; SVG modules cannot depend transitively on layout, attachment, or annotation policy; supplied-scene and disabled-policy tests verify actual consumption |
| AF-002: SPPM policy in neutral core | Closed by R2 | Neutral execution consumes explicit settings/transform; all core modules are scanned; independent-diagram and environment invariance tests pass |
| AF-003: duplicated golden pipeline | Closed by R1 | Golden generation calls public execution once; consumer imports and call-through tests prohibit rebuilding stages |

The [machine evidence](../../tests/evidence/white_belt/architecture_validation_evidence.json) describes its recorded
candidate, with runtime/configuration/decision hashes and actual stage observations.
The [candidate acceptance record](../../tests/evidence/white_belt/white_belt_candidate_acceptance.md) records matching clean Linux/macOS installed-platform results and artifact identities.

### Effective architecture review

The accepted decisions are the [four-package architecture](architecture.md#simplified-package-architecture-and-pm4py-boundary),
[render stack](rendering.md#render-stack-direction), [renderer boundaries](rendering.md#renderer-architecture-boundaries),
[SPPM design](rendering.md#sppm-renderer-design), and [layout finalization clarification](rendering.md#flo-owned-layout-finalization-and-svg-consumption).
The later sections explicitly marked Proposed in the target architecture remain future sketches.

| Subsystem | Current implementation and review |
| --- | --- |
| process | Canonical IR, validation, duration/timing analysis, export contracts. Inward dependency and private-module checks pass. Timing preserves measured zero versus unknown; canonical IR is unchanged by rendering. |
| source | Parse/compile adapters and source diagnostics depend inward on process/leaf contracts, never rendering or application. Semantic fixtures protect normalization and diagnostics. |
| render | Four independent diagram packages, one registry, neutral layout/viewport/contracts, SVG artifacts and separate Typst composition. No Graphviz or browser product runtime. |
| app and public API | Compose source/domain/render operations and own CLI delivery. Root API is a facade, not a fifth substantive package. Repeated validation composition is nonblocking debt with parity tests, not a boundary waiver. |
| optional mining | PM4Py is absent from core/runtime requirements; optional integration remains deliberately deferred, not a current obligation to create a bridge. |
| diagnostic delivery | Existing source/analysis/render diagnostics remain explicit. Unified delivery is separately committed next-sprint TR-117, not falsely claimed by this refactor. |
| publication | Page planning and Typst composition remain separate from figure layout. Full multi-page/child-map acceptance is deferred to its belt gate. |

Broad Any annotations, mutable diagnostic metadata, and existing size/complexity
exclusions were reviewed as debt rather than assumed architecture violations.
None authorizes violating ownership or data flow. Removed core/edge length
exemptions were retired, not transferred to extracted files.

### Production stage contract

1. Public rendering calls one `render_execution` sequence, preserving the existing
   artifact and artifact/contract return APIs.
2. The registry invokes diagram-owned option preparation. SPPM converts requested
   width to its wrap budget in `sppm.layout_options`, not in neutral viewport code.
3. SPPM projects/measures/builds an ELK request. Neutral execution serializes its
   supplied settings, runs the engine, normalizes coordinates, and invokes only
   the explicitly supplied diagram transformation.
4. `finalize_sppm_geometry` produces immutable routed node/edge/lane/canvas/group
   mappings without changing the engine result.
5. `finalize_sppm_scene` produces attached connector points, labels/callouts/tokens,
   annotation boxes and text baselines, occupied annotation bounds, diagnostic
   outcomes, publication band positions, natural SVG dimensions, and content origin.
6. `sppm.svg` / `edge_svg` serialize supplied geometry with paint and typography.
   Node primitives format glyphs/card internals inside supplied bounds; they do not
   move process nodes or run inter-element placement/collision policy.
7. Shared viewport resolution applies generic requested dimensions, expansion,
   scaling, and the documented 0.75 safe-fit floor. Numeric results are explicit in
   artifact metadata; optional capture exposes engine, routed, and final scene stages.

Explicit layout-only and precomputed-route helpers are named intermediate stages.
Page-local publication figures call the diagram pipeline with planner-owned figure
options. Private `edges.py` route/token adapters serve stage-level tests and are
excluded from the production emitter's enforced dependency tree.

### Executable evidence

- Twelve Import Linter contracts enforce package direction, renderer independence,
  neutral-core independence, acyclic packages, pure-emitter dependencies, and
  shared error/diagnostic leaf contracts.
- Policy tests require classification of new render modules and prevent contract
  exemptions/removal. Fresh-package tests exercise real bad imports.
- The fast gate and release assessment enforce exact subsystem interface modules,
  exhaustive SPPM responsibility classification, and public rendering interfaces
  for script/example consumers. Intermediate-tool exceptions are narrow and
  documented; stale exceptions fail. Static imports and qualified module uses
  are checked, while dynamic runtime indirection still requires review.
- Source responsibility probes cover all neutral modules and current emitters.
  They detect known policy symbols, tags, reserved IDs, and environment keys;
  semantic review remains necessary for arbitrarily hidden policy.
- Supplied-scene tests alter connector points, annotation positions, bounds, and
  group membership, then disable policy functions while emitting. Output consumes
  the supplied values. Strict diagnostics fail during finalization.
- All 13 cases / 26 golden files retain byte parity. Independent SVG shape,
  attachment, orthogonality, overlap, annotation, lane, canvas, accessible-name,
  theme/non-color, and physical-unit/fit checks remain separate from goldens.
- Three representative inputs exercise Python, actual CLI, golden generation,
  installed CLI, repeated output, and full IR preservation. The trace observes
  calls during actual emission instead of assuming zero from a scene object.
- Browser consumer checks measure actual glyph bounds and fit scale over the
  release corpus on Linux/macOS; JSON and wheel/trace identities are retained.
