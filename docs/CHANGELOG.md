# Changelog

## 0.5.2

- Remove the Node.js runtime from ELK layout. Local SVG rendering now runs the
  bundled ELK engine only through QuickJS-NG; `FLO_ELK_RUNTIME` and the
  `node_command` option of `run_elkjs_layout` are removed. QuickJS-NG is
  loosened to `>=0.18.0.2,<0.19`.
- Remove Node.js and npm from builds and CI. The pinned elkjs 0.12.1 bundle,
  worker, and license are committed under `src/flo/render/layout_core/vendor/`,
  so sdists and wheels build from a clean checkout without network access.
  `scripts/release/vendor_elkjs.py` verifies them against recorded sha256 digests, and
  `--fetch` refreshes them for deliberate upgrades. `package.json`,
  `package-lock.json`, and the npm Dependabot ecosystem are removed.
- Reject render-intent values that the runtime silently coerced or never
  accepted. `equipment`, `individual`, `manual`, and `visible` are no longer
  accepted, and `layout.wrap: none` is rejected. Canonical values are
  `both`, `aggregate`, `off`, and `node`/`edge`. Documented aliases remain
  accepted.
- SPPM `edge_numbering` is folded into the single step-numbering mode.
  Setting both `node_numbering` and `edge_numbering` is an error.
- Restore the vendored elkjs 0.12.1 bundle to its pinned digests. Exclude
  `src/flo/render/layout_core/vendor/` from the trailing-whitespace hook so
  commits no longer rewrite the minified files.

## 0.5.1

- Support validation on Pydantic 2.12 and lower the NetworkX minimum to 3.6
  for Pyodide consumers such as `mpi-lms`. Source and canonical JSON payloads
  retain their entity group fields. Consumers that reference group or collection
  `$defs` directly in the generated schemas must use the new names
  (`ItemGroup`, `ResourceGroup`, `LocationGroup`, `ItemCollection`,
  `ResourceCollection`, and `LocationCollection`).
- Add `flo bundle` for review artifacts and `flo export --export measurements`
  for a printable HTML measurement report.
- Use `mpi-theme>=0.2` for the `mpi-lms` palette and Linux Libertine font stack.
- Align the book Wash n' Fold reference fixture's readiness notification step
  with the book's value-added (`VA`) classification.
- Treat omitted or null `analysis_input` on display-only timing profiles as
  intentionally unselected, without invalid-duration warnings. Keep those values
  out of modeled totals and retain incomplete-timing diagnostics.
- Preserve declared lane names in swimlane SVGs, fit long task labels within
  their nodes, and keep transition labels away from the canvas edges.

## 0.5.0

### 0.5.0 contract boundary

- Identify the breaking book-aligned candidate as 0.5.0, distinct from published
  0.4.3. Keep the source language marker `0.1`; see the
  [migration guide](howto/migrate_to_0_5.md) for source/export consumer changes.
- Reject nonfinite and nonportable JSON evidence in every measurement result
  and parameter, including unselected statistics. Strict JSON encoding provides
  a final defense; valid structured statistics retain their authored values.
- Accept waiting references to all supported nonblank step IDs, including
  Unicode, spaces and dots. Report malformed references at the authored `ref`
  field rather than a missing profile `basis`.
- Label processing and setup as P/T and S/T in inspection and value-stream
  output, matching SPPM and the book; machine field names remain unchanged.
- Centralize the existing MPI palette with producer-version provenance, a
  conformance command and a single MPI role source for the legacy SPPM adapter.

- Close semantic data-loss gaps: reject either nested-child spelling on
  non-subprocess steps, validate present include-fragment shapes before merging,
  enforce supported agreeing language versions, and compose canonical and
  legacy collections additively across supported placements. Reject malformed
  legacy collections instead of discarding them. Retain originating-file
  diagnostic context after composition; unknown metadata keeps overlay semantics.
- Enforce waiting-measurement identity and additive queue projections (`E1509`,
  `E1510`) with relative tolerance `1e-9`, absolute tolerance `0`. Deduplicate
  per path; uncovered projections warn and withhold complete elapsed totals.
  Include explicit holds in timing coverage without making missing measurements
  fatal. Preserve measured zero and warning-only success.
- Preserve recursively grouped items and canonical work waiting in value-stream
  maps. Retain authored queue waiting separately from counted contributions,
  and show explicit holds without inventing missing durations.

- Validate measured resource canonical pairs through the shared Pint registry.
  Keep FLO source/JSON syntax, supported units, authored quantities, and count
  rules unchanged, but intentionally reject incompatible dimensions (`E1222`),
  unequal canonical amounts (`E1223`, relative tolerance `1e-9`, absolute
  tolerance `0`), and non-representable canonical conversions (`E1224`).
  New failures preserve authored collection/group field paths and repair guidance
  through CLI/API reports. Correct inconsistent canonical pairs or omit both
  optional canonical fields; no density or mass-to-volume conversion is inferred.

- Route scalar duration normalization and inspect/SPPM/value-stream presentation
  conversions through the existing lazy Pint registry. Replace the handwritten
  duration factor table with explicit supported aliases, keeping duration `m`
  as minutes and spatial `m` as metres. Preserve authored quantities, measured
  zero, missing/invalid timing states, diagnostics, and display policies;
  resource quantities and supported language syntax are unchanged.

- Deliver existing source, analysis, and render findings through one deterministic
  operation report preserving codes, severity, field paths, source context, and
  producer evidence. Show actionable warnings on stderr by default; add
  `--diagnostics-format json` without mixing diagnostics into artifact stdout.
  Retain legacy source JSON diagnostics, render metadata, and `run_content`
  tuples while exposing reports to Python and artifact consumers.
- Aggregate missing applicable processing, queue waiting, pre-task waiting, and
  setup timing into one `timing-incomplete` warning per operation, independent of
  footer visibility. Keep measured zero valid, warning-only operations successful,
  and existing fatal errors and strict geometry exit codes unchanged.

- Replace handwritten source shape checks with strict Pydantic models for
  process context, recursive steps, explicit transitions, branch configuration,
  and named targets. Preserve authored values, annotations, omissions, compiler
  codes, and canonical schema output; retain explicit identity and graph rules.
  Locate nested structural failures using typed paths and YAML source marks.
- Share one Pydantic render input model between CLI/configuration validation and
  `RenderOptions.from_mapping`, deriving field types/defaults from the immutable
  dataclass. Replace repetitive alias parsers with declarative normalization and
  remove duplicate assembly guards after source validation.

- Consolidate CLI/configuration validation in one Pydantic model, replacing
  duplicate numeric validators and TOML flattening functions. Validate effective
  values after selecting a preset and applying overrides, retain field-path
  usage errors, and accept lossless integer conversions while rejecting booleans
  and fractional values.
- Use Pint to normalize mixed supported spatial units to metres in the location
  index shared by movement analysis and spaghetti rendering. Preserve authored
  canonical quantities and homogeneous-map scale; keep unsupported or non-finite
  coordinates unavailable instead of inferring misleading distances.

## 0.4.3

- Finalize routed geometry and complete SPPM scenes before SVG emission. Enforce
  package direction, diagram policy ownership, and emitter boundaries with import
  contracts, responsibility checks, and stage-consumption tests.

- Keep shared completion nodes on the mainline, rebuild shifted correction routes
  without interpolated zigzags, and keep return corridors clear of work cards.
  Resolve labels and continuation tokens against occupied geometry, respecting
  usable space beside polygon tips. Gate final SVG endpoints, orthogonality,
  canvas containment, node collisions, and annotation collisions independently
  of the layout model; the release corpus now has no render warning allowances.
- Show declared work-card value classes as text in all densities and remove
  tinted SPPM colors from the monochrome theme. Add CLI acceptance for equivalent
  px/in/cm/mm geometry, deterministic output, unreadable-fit failure, and expansion.

- Align public API validation and inspection with CLI schema checks. Reject
  malformed metadata, null transitions, discarded hierarchy declarations,
  unresolved declared context references, boolean queue capacities, misplaced
  work timing, and non-finite typed numeric evidence before validated consumers
  produce output. Extend conformance coverage through API and canonical export.

- Show `?` for missing applicable SPPM timing values and missing timing-footer
  categories so unmeasured durations remain visibly distinct from measured zero.
  Reserve local correction clearance for straight branch and return connectors
  as metric labels grow, without repacking mainline rows.

- Preserve scalar timing states throughout validation, exchange, analysis, and
  SPPM: reject non-finite/invalid durations with source repair guidance, retain
  measured zero waits and setups, convert wait units correctly, and refuse
  complete lead-time claims for invalid optional timing or numeric overflow.
  Show valid partial timing evidence alongside unavailable lead time.

- Align local correction endpoints with their mainline anchors when spacing
  permits, preserve orthogonal bends, and style internal correction connectors
  with the same dotted rework color and arrowhead as the branch and return.

- Place simple wrapped SPPM corrections above or below their departure/rejoin
  row using a bounded deterministic route comparison, retain complex branches
  on the outside fallback row, and route skipped rows through outside gutters.

- Label SPPM processing, waiting, and setup durations as `P/T`, `W/T`, and
  `S/T`, and use Processing Time and Setup Time in publication footers.
  Existing source fields and timing calculations remain compatible.

## 0.4.2

- Allow adjacent queue and work waits to remain independent when they declare
  distinct measurement identities, while retaining `E1505` for ambiguous
  unlinked measurements.
- Render an explicit transition `label` in preference to its machine-readable
  decision `outcome` when both are present.
- Keep labeled rework returns readable by preferring a horizontal corridor for
  label placement instead of a longer vertical segment through mainline nodes.
- Derive ordinary rework-row edge ports from each edge's computed layout order
  instead of forcing every rework row to flow in one direction.
- Route SPPM rework branches independently of their rendered captions so labels
  cannot introduce connector detours, and give decision diamonds a moderately
  taller aspect ratio for clearer branch attachment.
- Attach explicit rework returns to the southern port of their reintegration
  target, including the visible bottom tip of triangular queue symbols.
- Honor an explicit SPPM `layout_width` ahead of profile width and column hints,
  and use it to wrap a rework graph while keeping its secondary path below all
  wrapped mainline rows.

## 0.4.1 - 2026-09-15

- Correct decision, branch-point, outcome, route, and explicit rework semantics so ambiguous fan-out and contradictory edge declarations fail with actionable diagnostics.
- Preserve worksheet waiting evidence as work-node `wait_before`, accept task source `wait_time` as a compatibility alias, and link promoted queue projections through measurement identities without double counting.
- Add the built-in `mpi-lms` theme with Source Sans 3 typography, approved semantic colors, neutral task borders, accessible SVG metadata, and a dedicated dashed rework role with matching arrowheads.
- Add controlled branch, waiting, and MPI-LMS reference fixtures; update canonical schemas and documentation; and regenerate deterministic SPPM and White Belt artifacts.

## 0.4.0 - 2026-09-09

- Define the 0.4 release as the tagged, installable White Belt book gate:
  complete White Belt language semantics, canonical JSON and public Python API,
  and readable single-page SPPM as the default render journey. Add exact
  unit-aware SVG sizing for US Letter and HTML use, deterministic width-driven
  reflow, aspect-preserving safe fit with a `0.75` legibility floor, and
  explicit error, expansion, scaling, or later publication overflow choices.
- Align the requirements registers and belt roadmap so multi-page SPPM,
  swimlane, and spaghetti acceptance belongs to Yellow Belt 0.5; value-stream
  acceptance belongs to Green Belt 0.6; and unratified Black and Master Black
  Belt features do not block earlier releases.
- Allow valid multi-outcome and cyclic White Belt processes to use SPPM's
  deterministic partition ordering without conflicting ELK terminal-layer
  constraints, while retaining terminal anchoring for safe single-start,
  single-end maps so accepted layouts remain stable.
- Correct the installation and publication guidance for the Node.js runtime
  dependency and GitHub trusted-publishing workflow, add MIT package metadata,
  and include SPPM golden drift in the aggregate local release gate.

## 0.3.0 - 2026-08-30

- Split SPPM, swimlane, spaghetti, and value stream into independent renderer
  packages; give ELK-backed renderers owned request builders and presentation
  policy, derive capabilities from the executable registry, remove global SCC
  preprocessing and legacy flat renderer modules, and enforce the dependency
  direction with Import Linter and policy tests.
- Add the maintained `value_stream` direct-SVG renderer with typed
  analysis projection, distinct information and material surfaces, declared
  timing annotations, external-boundary flows, and honest partial-data notices.
- Add deterministic model inspection covering composition, entities, paths,
  named views, diagnostics, and requested analysis or diagram readiness.
- Render spatially complete spaghetti routes by default when other routes lack
  coordinates, with stable warnings and visible partial notices; add strict
  all-routes-positioned mode.
- Preserve authored integer or string `process.version` values through canonical
  IR, internal serialization, schema projection, validation, and JSON export.
- Activate deterministic direct-SVG row wrapping for linear LR SPPM sequences,
  with explicit inter-row corridor routing and shape-aware connector attachment.
  Add the book-profile White Belt wash-and-fold golden case and a build/check
  command for copying its generated SVG into the book without hand editing.
- Improve direct-SVG SPPM legibility with inverted split-tone queue triangles,
  shallower colored title caps, and slightly larger task-card body text.
- Add a compact book-profile decision golden with a diamond, labeled true/false
  branches, deterministic convergence, and branch-geometry invariants.
- Add the initial typed static timing-analysis engine with unit-normalized node
  contributions, complete linear lead time, deterministic branch ranges, and
  explicit diagnostics for incomplete, cyclic, parallel, or ambiguous models;
  expose it through `flo inspect` as concise text or deterministic JSON, feed
  it into SPPM publication footers, and label declared task changeover as `C/O`
  on work-step shapes.
- Implement deterministic publication background and font family/scale controls
  through one typed cross-diagram theme registry, with inheritance, semantic
  roles, render-intent and CLI precedence, legacy SPPM adaptation, validation,
  accessibility checks, and configured-theme regression goldens.
- Add `flo new --template simple-process` with readable stable-ID generation
  and non-overwriting file creation.
- Route explicit CLI commands through command-specific Click help and emit
  concise source-aware validation diagnostics with file, line, column, field
  path, and source excerpt where the current validator identifies a node.
- Vendor the pinned `elkjs` runtime and license into distribution artifacts,
  and require a clean-wheel scaffold, validate, render, and export rehearsal
  before publication.
- Add the Yellow Belt visual acceptance corpus for linear, decision,
  three-lane handoff, and rework-loop maps. Keep SPPM independent of invisible
  business-lane hierarchy and place unassigned swimlane boundaries in process
  order.

## 0.2.0 - 2026-08-09

- Breaking (pre-1.0): remove the deprecated flowchart renderer from the CLI,
  capability matrix, implementation, tests, and current user guidance.
- Consolidate maintained direct-SVG renderer support around SPPM, swimlane, and
  spaghetti maps.
- Add deterministic standalone SPPM publication context, including named page
  formats and SVG header and footer bands without multi-page composition.
- Align stored render-intent validation with the maintained renderer vocabulary
  and retain `lr` and `tb` as the only supported layout orientation values.
- Document strict coordinate-required spaghetti rendering as the current 0.2
  behavior, with deterministic partial rendering committed for 0.3.
- Add release-view governance checks and strengthen deterministic SPPM
  invariant and golden-artifact regression coverage.

## 0.1.2 - 2026-04-28

- Wrapped SPPM SVG boundary routing hardening:
  - Keep DOT route metadata deterministic, then postprocess only wrapped LR
    boundary doglegs in SVG output to enforce the intended path shape
    (right, down, left, centered top-entry drop).
  - This interception is intentionally narrow to address Graphviz orthogonal
    routing behavior that can otherwise produce mid-box or side-biased
    boundary landings despite deterministic DOT hints.

- Breaking (pre-1.0): standardize renderer wrap-planning API to a single
  canonical entrypoint and contract:
  - `build_wrap_plan(nodes, options, planner=...)`
  - `WrapPlan`
  - Legacy public builders removed in favor of explicit planner strategy
    selection (`chunked` or `placement`).

- Document renderer policy decisions and contracts for pre-1.0:
  - shared autoformat controls across diagram styles,
  - rework classification precedence,
  - dashed styling for all rework edges,
  - readability-first alignment/packing policy,
  - composite behavior for cross-lane rework edges.
- Breaking (pre-1.0): migrate autoformat CLI controls from SPPM-specific names
  to shared layout names:
  - `--sppm-wrap-layout` -> `--layout-wrap`
  - `--sppm-max-width-px` -> `--layout-max-width-px`
  - `--sppm-target-columns` -> `--layout-target-columns`

- Add SPPM design note for layout-width, row wrapping, label density/text controls,
  and output profile presets in `docs/design/renderers/sppm_layout_enhancement.md`.
- Implement Phase 1 foundations:
  - New shared CLI/render option plumbing for autoformat width controls and
    orientation-aware wrap mode (`--layout-wrap`, `--layout-max-width-px`,
    `--layout-target-columns`) alongside SPPM-specific label density, text
    policies, and output profile controls.
  - DOT-only validation for shared layout flags and SPPM render flags.
  - SPPM label density modes (`full`, `compact`, `teaching`) and text handling controls
    (wrap strategy, truncation policy, per-field max lengths) in the DOT renderer.
  - Optional SPPM step numbering in node headers or edge xlabels.
  - Enforce positive-integer validation for SPPM numeric render controls with
    explicit usage errors before rendering.
- Implement shared orientation-aware wrapping:
  - Add deterministic wrap planner that chunks linear sequence renderers when
    `--layout-wrap auto` exceeds target thresholds.
  - Apply wrapped connector hints for LR (snake down rows) and TB (snake right columns)
    with boundary edge routing hints in DOT output.
  - Extend shared wrap coverage to SPPM, flowchart, and swimlane renderers.
  - Add hardening tests before Phase D: real-fixture LR/TB wrap checks, wrap-off
    regression, width-threshold-only activation, tiny-width chunk floor behavior,
    and deterministic node numbering under minor branching.
- Implement SPPM Phase D preset/config defaults:
  - Add built-in output profile defaults (`book`, `web`, `print`, `slide`) with
    explicit-flag override precedence.
  - Add optional `diagrams.toml` loading for `[sppm]` and `[sppm.presets.<profile>]`
    defaults (source-directory or cwd lookup) merged with CLI options.
  - Add tests for profile defaults and config precedence (CLI overrides config).

## 0.1.1 - 2026-04-21

- Fix distribution packaging to include runtime JSON schema assets in wheel and sdist:
  `flo/schema/flo_ir.json` and `flo/schema/flo_types.json`.

- Update runtime schema resolution to prefer packaged schema files under the
  installed `flo` package while retaining fallback lookup for legacy/source-tree
  layouts.

## 0.1.0 - 2026-04-21

- Add `--render-to <file>` convenience flag: renders DOT output directly to an
  image file (PNG, SVG, PDF, EPS, PS) via the system Graphviz `dot` binary,
  avoiding the need for a manual pipe. Reports a clear error if Graphviz is not
  installed. When `--render-to` is used, nothing is written to stdout.

- Add SPPM (Standard Process Performance Map) diagram renderer (`--diagram sppm`):
  color-coded nodes by `value_class` (VA/RNVA/NVA), cycle time and worker labels,
  wait time as edge labels, rounded-rectangle start/end nodes, left-to-right layout.

- Add `ProcessValueClass` enum (`VA`, `RNVA`, `NVA`, `unknown`) to
  `flo.compiler.ir.enums`; validation now rejects invalid `value_class` values
  with error `E1320`.

- Add SPPM color themes (`--sppm-theme default|print|monochrome`) backed by
  `SppmTheme` / `SppmNodeStyle` dataclasses in `_sppm_themes.py`; themes are
  resolved via `resolve_sppm_theme()` and decoupled from the renderer.

- Add `examples/reference/washnfold.flo` — Wash n' Fold process reference example
  with full `value_class`, `cycle_time`, `wait_time`, and `workers` annotations.

- Remove the temporary IR->schema translator: the compiler now emits the
  schema-shaped canonical IR directly. CI and the runtime enforce the
  JSON Schema contract (`schema/flo_ir.json`) and will fail on
  non-conforming output.

- Enforce schema-shaped IR across the pipeline: added `ensure_schema_aligned`
  and updated `scripts/checks/validate_ir_schema.py` to fail when examples are not
  schema-aligned.

- Tests and CI updates: refactored tests to rely on the canonical IR output,
  tightened telemetry tests, cleaned the `vulture` whitelist, and updated
  CI to validate example IRs against the schema.

- Remove the `Hello world!` placeholder output from the core/main paths;
  the program now returns the rendered DOT text (or an empty string for
  empty input) which simplifies the CLI and test expectations.
