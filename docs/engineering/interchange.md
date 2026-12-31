# Data interchange

Use the [schemas](../../schema/) for the exact serialized structure.
These sections describe meaning, ownership and evidence boundaries for released data.
See the [security policy](../../SECURITY.md) before handling event records.

- [FLO Artifact Taxonomy](#flo-artifact-taxonomy)
- [FLO Artifact Scope Policy](#flo-artifact-scope-policy)
- [Process Telemetry Event Contract](#process-telemetry-event-contract)
- [Canonical IR Metadata And Subprocess Hierarchy](#canonical-ir-metadata-and-subprocess-hierarchy)
- [Measurement Profiles And Evidence Provenance](#measurement-profiles-and-evidence-provenance)
- [Observed Events, Discovery, And Conformance](#observed-events-discovery-and-conformance)
- [Render Intent Schema](#render-intent-schema)

## FLO Artifact Taxonomy

### Purpose

Define the artifact classes FLO is expected to produce, which layer owns each
artifact, and which artifacts are canonical versus derived.

See [artifact scope](#flo-artifact-scope-policy) for the boundary with downstream tools.

### Taxonomy Overview

FLO produces five broad artifact families:

1. Canonical model artifacts
2. Standalone presentation artifacts
3. Composed publication artifacts
4. Observed process data and analysis artifacts
5. Test and regression artifacts

These families should remain distinct. A contributor should not treat a test
fixture as the same kind of thing as a user-facing deliverable, and should not
treat a derived image as the canonical model.

### 1. Canonical Model Artifacts

These artifacts represent the process model itself or a direct serialized form
of it.

Examples:

- canonical in-memory IR
- schema-aligned JSON export
- source `.flo` documents and composed source inputs

Ownership:

- language semantics: `docs/user_guide.md`
- serialized structure: `schema/flo_ir.json`
- process-domain and validation behavior: `src/flo/process/`

Canonicality:

- canonical: source `.flo` plus canonical in-memory IR
- canonical serialized form: JSON export aligned to `schema/flo_ir.json`
- derived: any convenience summaries or diagnostics generated from the model

Rule:

- No presentation artifact should be treated as the canonical process model.

### 2. Standalone Presentation Artifacts

These artifacts are user-facing diagram or summary outputs intended to stand on
their own.

Examples:

- deprecated 0.1.x flowchart compatibility render
- swimlane render
- spaghetti map render
- SPPM standalone figure
- item/resource summary
- movement summary

Expected output forms:

- SVG as the preferred standalone vector graphic
- PNG and PDF as derived convenience forms
- DOT only as a historical or externally produced compatibility projection
- plain-text or structured summary exports where the artifact is not graphical

Ownership:

- artifact meaning: `docs/engineering/`
- renderer design and backend strategy: `docs/engineering/`
- implementation: `src/flo/render/` and `src/flo/process/export/`

Canonicality:

- canonical standalone graphic target: SVG
- derived convenience forms: PNG, PDF
- historical compatibility artifact: DOT

Rule:

- Do not restore DOT as a FLO renderer intermediate or primary user-facing
  artifact.

### 3. Composed Publication Artifacts

These artifacts assemble one or more standalone figures into a page-aware
document or publication package.

Examples:

- multi-page SPPM publication output
- future report-ready publication bundles
- publication source emitted for a document compositor
- final publication PDF

Ownership:

- publication planning and contracts: `docs/engineering/rendering.md`
- render-platform layering: `docs/engineering/rendering.md`
- composition implementation: future `src/flo/publish/`

Canonicality:

- canonical composition plan: publication plan and figure-placement model
- canonical page-oriented deliverable: composed PDF or equivalent document
- derived intermediates: compositor-specific source such as Typst input

Rule:

- Publication artifacts are not just oversized diagrams. They are a separate
  artifact family with page furniture, continuation behavior, and composition
  rules.

### 4. Observed Process Data And Analysis Artifacts

These artifacts describe observed executions and conclusions derived from them.
They remain separate from designed source and canonical IR.

Examples:

- trace datasets aligned to `schema/flo_trace.json`
- explicit activity-key mapping inputs
- model-to-trace alignment reports
- aggregate transition, wait, and rework reports

Ownership:

- event semantics: `docs/engineering/interchange.md`
- structural contract: `schema/flo_trace.json`
- trust, persistence, and disclosure: `SECURITY.md`
- future implementation: telemetry import and analysis modules

Canonicality:

- the imported trace is authoritative only for the observations it contains
- alignment and analysis reports are derived artifacts
- neither imported nor derived telemetry silently changes the designed model

Rule:

- Runtime observability spans are not process trace datasets, and process trace
  data is not canonical model truth.

### 5. Test And Regression Artifacts

These artifacts exist to validate behavior, not to serve as end-user outputs.

Examples:

- reference `.flo` fixtures
- conformance fixtures (valid and invalid)
- rendered fixture outputs under `renders/`
- coverage and baseline reports

Ownership:

- fixture taxonomy: `examples/README.md`
- tests and regression harnesses: `tests/`
- supporting scripts: `scripts/`

Canonicality:

- canonical fixture source: files under `examples/`
- derived regression outputs: files under `renders/`, coverage artifacts, and
  report baselines

Rule:

- Test artifacts may anchor regressions, but they do not define product meaning
  unless a normative spec or policy explicitly says so.

### Primary Versus Derived Artifacts

Contributors should use this decision order:

1. Primary model truth: FLO source plus canonical IR
2. Primary normative contracts: policy, specs, schema
3. Primary standalone graphic target: SVG
4. Primary publication deliverable: composed document output
5. Derived convenience or historical outputs: DOT, PNG, backend-specific
   intermediates, baseline render files

### Ownership Matrix

| Artifact family | Primary owner | Typical location |
|---|---|---|
| canonical model semantics | specs + schema | `docs/engineering/`, `schema/` |
| renderer and export behavior | specs + design + code | `docs/engineering/`, `src/flo/render/`, `src/flo/process/export/` |
| publication composition | design + future implementation | `docs/engineering/`, `src/flo/publish/` |
| observed process data and analysis | schema + spec + policy + future implementation | `schema/flo_trace.json`, `docs/engineering/`, `SECURITY.md` |
| fixtures and regression assets | examples + tests + scripts | `examples/`, `tests/`, `renders/`, `scripts/` |

### Repository Placement Guidance

Use these placement rules when adding artifacts or artifact-oriented docs.

- Put normative meaning in `docs/engineering/`.
- Put trust and privacy rules in `SECURITY.md`.
- Put implementation-shaping artifact taxonomy, migration, or composition notes
  in `docs/engineering/`.
- Put user-facing summaries in `README.md` or `docs/user_guide.md`.
- Put canonical example fixtures in `examples/`.
- Put derived regression outputs in `renders/` or other generated artifact
  locations.

### Current Direction

Given the accepted render-platform direction:

- SVG is the intended primary standalone graphics artifact.
- PDF remains a primary composed-publication deliverable.
- DOT is historical compatibility context; it is not part of the active
  renderer platform.
- Typst or similar compositor input should be treated as an intermediate
  composition artifact rather than the end-user deliverable.
- Process trace datasets and derived conformance reports remain separate from
  canonical model artifacts and from runtime observability.

## FLO Artifact Scope Policy

Purpose: define which kinds of artifacts belong in FLO and which should live in
downstream analysis packages such as `lss4py`.

### Core rule

FLO is a structured process description language and projection surface.

An artifact belongs in FLO only if it is a direct projection, summary, or
lightly enriched view of the canonical FLO process model.

An artifact should live in `lss4py` or another downstream analysis package if
it requires a distinct analytical framework, problem-specific scoring model,
causal model, customer-preference model, or other semantics not already part of
the canonical FLO process description.

### FLO-owned artifact classes

These artifact classes fit FLO's scope:

1. Core process projections
   - Direct views of the canonical process model.
    - Examples: swimlane and SPPM.

2. Process-native movement and flow views
   - Views derived from process structure plus declared movement, layout, or
     flow metadata.
   - Examples: spaghetti map, value stream map.

3. Structured process summaries
   - Summaries that remain faithful to declared process entities and metadata.
   - Examples: IPO or SIPOC-style summaries when suppliers, inputs, outputs,
     and customers are explicitly modeled or cleanly derivable.

### Downstream analysis artifact classes

These artifact classes do not belong in FLO's core scope:

1. Causal analysis tools
   - Examples: Ishikawa diagrams, 5 Whys chains, cause-and-effect trees.

2. Prioritization and selection tools
   - Examples: prioritization matrices, effort-impact grids, ranking models.

3. Customer-preference or product-analysis tools
   - Examples: Kano analysis.

4. Problem-framing and improvement-method artifacts
   - Examples: A3 problem-analysis surfaces, CTQ trees, FMEA-style scoring and
     ranking surfaces.

### Decision test

Use this test when deciding whether a new artifact belongs in FLO:

1. Can it be emitted faithfully from the canonical FLO process model and its
   declared metadata?
2. Does it remain primarily a process description or process projection rather
   than a separate analytical method?
3. Can it be specified without introducing a new methodological worldview into
   the core language?

If the answer to any of these is no, the artifact should default to `lss4py`.

### Consequence for new proposals

When proposing a new artifact for FLO, the proposal should explicitly state:

- whether it is a direct process projection, a structured summary, or a derived
  analysis view
- which parts are already present in the canonical process model
- which additional metadata, if any, are required

If the proposal depends on external scoring, causal reasoning, prioritization,
or customer-analysis semantics, it should be treated as out of scope for FLO.

### Format Adapter Boundary

An import or export adapter may live in FLO when it translates a process model
to or from canonical FLO semantics without importing a distinct analytical
methodology into the language core.

Lossy or partial imports must produce an explicit fidelity report that
distinguishes mapped, approximated, ignored, and unsupported constructs. They
must not silently guess unsupported meaning or expand FLO's core semantics only
to mirror the source format.

The first committed BPMN bridge is therefore a post-1.0 one-way importer for a
documented subset. BPMN export and round-trip compatibility are separate future
decisions.

## Process Telemetry Event Contract

Purpose: define the normative semantic contract for observed process events and
their alignment to canonical FLO models.

Lifecycle: accepted as telemetry groundwork. Local trace import, validation,
alignment, and aggregate observed-process analysis are scheduled for 0.5 and
are not part of the 0.4 authoring MVP.

### Authority and ownership

- `schema/flo_trace.json` is the machine-readable structural authority.
- This specification is the semantic authority for field meaning, alignment,
  lifecycle, and conformance behavior.
- The Core Model/IR maintainer is accountable for both authorities. Until that
  role is separately staffed, the project maintainer holds it.
- Privacy handling is independently governed by
  `SECURITY.md`.

Structural and semantic changes require Core Model/IR approval. A change that
also affects collection, persistence, disclosure, or redaction requires a
separate privacy-policy review even when the same person holds both roles.

### Product boundary

Designed FLO models and observed event datasets are separate artifacts.
Importing, validating, or aligning a trace must not silently alter FLO source,
canonical IR, model metadata, or stable identifiers.

Process telemetry is also distinct from FLO runtime observability. The optional
OpenTelemetry spans used to observe CLI and library execution do not define,
populate, or satisfy this process-event contract.

### Dataset envelope

A trace dataset contains:

- `schema_version`: currently `0.1`
- `events`: an ordered JSON array of event objects

An empty event array is structurally valid. Analysis may report that no useful
observations are available.

### Minimum event fields

Every event requires:

- `event_id`: unique, stable identity within the imported dataset
- `process_id`: identity of the designed process being observed
- `case_id`: identity of one observed process instance
- `activity_key`: stable activity identity used for explicit model alignment
- `timestamp`: RFC 3339 date-time including a UTC offset
- `lifecycle`: one of `start`, `complete`, `cancel`, or `fail`

Optional fields are:

- `process_version`: modeled process version when known
- `correlation_id`: cross-system or cross-message correlation identity
- `source`: source-system identity
- `attributes`: untrusted, potentially sensitive source-specific data

`event_id`, `process_id`, `case_id`, `activity_key`, and any supplied optional
identity field must be non-empty. Event IDs must be unique after parsing.

If `process_version` is absent, the import operation must receive an explicit
target model version. FLO must not guess a version from names, timestamps, or
repository state.

### Timestamp and ordering semantics

- Timestamps represent the observed event instant, not import time.
- Parsers must reject timestamps without an explicit UTC offset.
- Implementations may normalize timestamps to UTC internally.
- Deterministic ordering is ascending normalized timestamp followed by
  `event_id` as the stable tie-breaker.
- Equal timestamps are valid and do not imply event equivalence.

### Lifecycle semantics

- `start`: observed commencement of an activity
- `complete`: successful observed completion
- `cancel`: activity stopped without successful completion
- `fail`: activity terminated because of an observed failure

An activity may have only completion-like observations when the source system
does not emit starts. FLO must report which measures are unavailable rather
than synthesizing missing lifecycle events or durations.

### Model alignment

Alignment is explicit and deterministic:

1. An `activity_key` equal to a canonical node ID aligns directly to that node.
2. Any other `activity_key` requires an explicit import mapping to one canonical
   node ID.
3. FLO must not infer alignment from display names, labels, list position, or
   approximate text matching.

One activity key maps to at most one node within a selected model version.
Unknown or ambiguous mappings remain unresolved and appear in the alignment
report. Non-strict alignment may continue with resolved events; strict
alignment fails if any selected event is unresolved.

The alignment report must identify at least:

- target process ID and version
- total, resolved, and unresolved event counts
- unknown activity keys in deterministic order
- duplicate event IDs
- lifecycle or timestamp validation failures

### Release boundary

The 0.5 contract includes:

- structural and semantic validation
- local, explicit trace import
- deterministic model alignment
- conformance fixtures and alignment reports

The 0.5 contract also includes aggregate transition frequency, dwell or wait,
and rework analysis. Those analyses consume aligned observations and must not
feed inferred values back into canonical IR without a separate explicit
export/import action.

### Example

```json
{
  "schema_version": "0.1",
  "events": [
    {
      "event_id": "evt-001",
      "process_id": "order-fulfillment",
      "process_version": "2026.1",
      "case_id": "case-1042",
      "activity_key": "pack-order",
      "timestamp": "2026-08-09T15:04:05Z",
      "lifecycle": "complete",
      "source": "warehouse-system"
    }
  ]
}
```

### Privacy and output handling

All imported fields are potentially sensitive. Collection, persistence,
redaction, logging, reporting, and artifact-disclosure rules are defined in
`SECURITY.md` and the CLI stream contract.

## Canonical IR Metadata And Subprocess Hierarchy

Historical decision · [Canonical IR Metadata And Subprocess Hierarchy](adr/canonical_ir_metadata_and_subprocess_hierarchy.md)

Retain typed metadata and parent–child relationships in the canonical model.
Use the [supported field inventory](../user_guide.md#book-aligned-supported-fields) and the versioned IR schema to identify serialized fields.
A flattened diagram alone cannot recover subprocess ownership.

## Measurement Profiles And Evidence Provenance

FLO will replace scalar time-duration metadata with a measurement-profile
contract before the 1.0 language and IR freeze. A belt release owns that
migration only if its accepted specification requires measurement profiles.

A profile contains:

- a required `basis` identifying whether values are `observed`, `simulated`,
  `estimated`, `planned`, or `target`;
- one or more statistic results;
- an explicit `primary` result for compact presentation;
- an optional explicit `analysis_input` result for modeled static analysis;
- shared sample context, including count, sample unit, cohort, aggregation
  level, and observation window where applicable; and
- an optional stable `evidence_ref` identifying evidence held outside FLO.

Each statistic result contains a `value`, `unit`, and `method`. A result may
also contain method parameters needed to interpret or reproduce it. The core
method vocabulary will include count, sum, minimum, maximum, mean, median,
mode, percentile, and standard deviation. Percentiles use one `percentile`
method plus an explicit percentile parameter rather than separate methods for
P90, P95, or P99. Standard deviation identifies its sample or population
convention. Methods whose definition depends on an algorithm record the
relevant parameters.

Core method identifiers are canonical lowercase strings. Extensions use a
namespaced identifier such as `lss4py:trimmed_mean`. FLO preserves supported
extension results deterministically without treating their methods as core
semantics.

The result representation will support non-scalar values where the method
requires them, such as a multimodal result. A renderer or analyzer that cannot
consume a result shape reports that limitation rather than dropping or
coercing the value.

The profile replaces the current `{value, unit}` duration contract. FLO is
pre-1.0 and will not retain a compatibility interpretation that silently gives
legacy scalar timing a statistical meaning. Migration tooling and release
notes will describe the source rewrite when the new contract is implemented.

### Evidence Boundary

An `evidence_ref` is an opaque stable reference to an external dataset,
worksheet, analysis result, or governed artifact. FLO validates and preserves
the reference but does not fetch, embed, persist, or statistically verify the
referenced evidence.

Observed event IR, imported traces, and row-level analytical data remain
separate artifacts. A producer may explicitly export a measurement profile
for use in an authored process model, but import or analysis never silently
mutates canonical designed-process IR.

Sample count is contextual evidence about the observations supporting a
profile. A `count` statistic is an analytical result and is not assumed to be
identical to sample count. Profiles with equal counts are not assumed to share
the same cohort, sample unit, window, inclusion rules, or aggregation level.

### Missingness

FLO preserves at least these states distinctly:

- a measurement field is omitted;
- a supplied field is invalid;
- a valid profile lacks a requested statistic; and
- a statistic contains a measured numeric zero.

No parser, analyzer, or renderer may replace an omitted or invalid
measurement with zero. Compact renderers may omit unavailable optional
metrics, but machine-readable projections and diagnostics retain the reason.

### Consequences

Positive consequences:

- manually authored and generated models share one measurement contract;
- FLO can render compact summaries now and richer detail later without an IR
  redesign;
- lss4py and other producers can preserve method and provenance explicitly;
- print, interactive, and machine-readable projections consume the same data;
- missing values cannot be mistaken for measured zero; and
- statistical computation remains outside FLO.

Costs:

- source, IR, schema, validation, writer, public API, renderers, static timing,
  fixtures, and documentation require a coordinated breaking migration;
- method parameters and non-scalar results require capability diagnostics;
- evidence references can be unresolved because FLO does not own the evidence
  repository; and
- profile identity and selector validation become part of the language
  contract.

## Observed Events, Discovery, And Conformance

Decision record · [Observed Events, Discovery, And Conformance](adr/observed_event_mining.md)

FLO will use two distinct semantic IR families.

1. `ProcessIR` represents process structure. Authored, discovered, and
   conformance-derived candidate structures use the same validated process IR.
2. `ObservedEventIR` represents observed events, objects, types, attributes,
   temporal object changes, qualified event-to-object relationships, and
   object-to-object relationships.

The existing case-oriented `flo_trace` contract remains a derived `TraceView`
of `ObservedEventIR`. It does not become the universal observed-event model.
Projection requires explicit, recorded parameters and never silently flattens
object-centric relationships.

### Ingestion Boundary

CSV, XES, and OCEL 2 parsers are replaceable inbound adapters. They normalize
into `ObservedEventIR` through typed ports. Downstream projection, alignment,
conformance, and discovery code does not depend on parser-specific types.

The accepted architecture remains a 1.0 concern. Its earlier 0.7/0.8 staging
has been retired by the belt-aligned roadmap: no import format becomes a Black
Belt or Master Black Belt release gate unless the corresponding accepted belt
specification requires it.

CSV uses an explicit or recorded mapping profile. XES uses a documented
semantic profile. FLO does not guess ambiguous columns, classifiers, identity,
timezone, lifecycle, or projection rules.

The parser boundary is local-first, deterministic, resource-bounded, and safe
for untrusted tabular, JSON, XML, and SQLite input. XML external entities and
network resolution are prohibited. Heavy dataframe or process-mining packages
are not core runtime dependencies; advanced implementations may use a later
optional mining dependency group behind the same typed contracts.

Importers expose a streaming/store-oriented port. The initial implementation
may use a bounded in-memory store, but analysis APIs do not assume that an
entire future dataset must fit in memory. A SQLite-backed store may be added
without changing semantic contracts.

### Discovery

Discovery consumes validated `ObservedEventIR` or an explicit `TraceView` and
emits a typed result envelope containing one or more immutable candidate
`ProcessIR` values, provenance, algorithm identity and version, parameters,
projection choices, evidence or confidence, limitations, and diagnostics.

A discovered model is not authored process truth. FLO requires an explicit
accept or export operation before candidate process IR can become `.flo` source
or a declared process-family variant.

Renderers and ordinary model analyzers consume the candidate `ProcessIR`; they
do not import discovery algorithms or input adapters.

### Conformance

Conformance consumes an immutable exact `ProcessIR` plus immutable
`ObservedEventIR` or an explicit `TraceView`. It emits a typed
`ConformanceResult` containing aligned evidence, deviations, measures, stable
model and event references, unresolved evidence, and optional candidate
variant `ProcessIR` values.

Conformance never mutates the reference process or observed dataset. A
renderer-neutral diagram projection may combine process structure with a
conformance result to produce overlays. Renderer implementations do not import
conformance algorithms.

### Variant Terminology

FLO keeps these concepts distinct:

- a trace variant is a distinct observed activity sequence or explicitly
  defined object-centric observational pattern
- a candidate structural variant is inferred process structure that has not
  been accepted as source truth
- a declared process variant is an authored member of an accepted process
  family

Candidate promotion is explicit and preserves provenance. Conformance or
discovery never silently creates or edits declared process-family source.

### Reproducibility

Discovery and conformance results record input identities, projection choices,
configuration, algorithm version, FLO version, and a random seed when
applicable. Deterministic methods use stable ordering and tie-breaking.
Stochastic methods require an explicit or recorded seed. Nondeterminism is not
hidden behind an apparently canonical artifact.

### Consequences

Positive consequences:

- one process IR remains usable by renderers and model-analysis packages
- object-centric input is preserved without contaminating designed-process IR
- format adapters, mining algorithms, and renderers remain replaceable
- inferred structure is auditable and cannot silently become source truth
- large-log storage can evolve without replacing semantic contracts

Costs:

- FLO owns an additional typed observed-event model and projection boundary
- conformance overlays require a renderer-neutral annotation projection
- candidate acceptance and provenance become explicit workflow concepts
- object-centric-native mining remains separate from initial case-projected
  algorithms

## Render Intent Schema

This is the accepted explanatory design contract for source-owned render
intent.
The authoritative structural contract lives in `schema/flo_ir.json` under
`process.render`.
The current first-class placement is implemented; broader multi-page publication
acceptance is tracked separately in the roadmap.

### Purpose

Define a source-level schema for publication and render intent so a single `.flo`
model can produce multiple complementary render perspectives (for example SPPM
and spaghetti) with reproducible defaults.

This document is a design contract for refactoring. It does not change runtime
behavior by itself.

### Goals

- Keep process semantics in core IR and compiler validation.
- Move publication and renderer intent into process context for portability.
- Preserve CLI-driven experimentation and CI overrides.
- Support multiple render modes from one source without duplication.
- Keep `.flo` files easy to author, review, and maintain by humans.

### Non-goals

- Do not force one canonical rendered output per `.flo` file.
- Do not remove existing CLI options immediately.
- Do not entangle execution semantics with presentation semantics.
- Do not require verbose boilerplate metadata for common author workflows.

### Human readability constraints (must-have)

Render intent schema decisions should be filtered through these authoring rules:

1. Make the common case short.
2. Keep nesting shallow where possible.
3. Prefer stable, descriptive keys over compact cryptic abbreviations.
4. Support clear defaults so authors can omit most fields.
5. Keep stable view ids readable and task-oriented (for example `sppm_main`,
   `spaghetti_flow`); use an optional label for display text.
6. Minimize repeated values across views via inheritance from `render.defaults`.
7. Error messages must suggest short, copy-pasteable fixes.

### Authoring ergonomics (recommended)

- Treat `render.defaults` as the preferred place for shared intent.
- Require only per-view deltas under `render.views.<id>`.
- Keep numeric/unit fields human-oriented:
  - page format as named token (`letter`, `a4`, `legal`, `tabloid`),
  - dimensions as familiar values (`800`, `800px`, `8.5in`, `21cm`, `210mm`).
- Treat a bare numeric dimension as pixels for compatibility. New examples
  should include units when physical size matters.
- Avoid schema branches that force duplicated option names in many locations.
- Use the canonical source placement directly; retired source aliases fail.

### Recommended ownership model

1. The process render field owns reusable document intent.
2. CLI owns session-level overrides.
3. Built-in profile defaults fill any missing values.

### Precedence contract

For each resolved render option:

1. Explicit CLI option value
2. View-level source intent (`process.render.views.<view_id>`)
3. Process-level source defaults (`process.render.defaults`)
4. Repository `diagrams.toml` defaults
5. Existing output profile defaults (for example `book`, `print`, `web`)
6. Selected named-theme value
7. Renderer safety fallback

This keeps source reproducible while preserving fast local iteration.
Theme-name selection follows the same ordering. Theme definitions themselves
live in the central registry described by `docs/engineering/rendering.md`; render
intent selects a theme or overrides resolved style properties but does not
define a second theme registry.

### Render intent structure

Render intent should live under the process render field:

```yaml
process:
  id: example
  name: Example
  render:
    defaults:
      diagram: sppm
      publication:
        page_format: letter
        margins:
          top: 48
          right: 48
          bottom: 48
          left: 48
        header:
          enabled: true
        footer:
          enabled: true
      layout:
        wrap: auto
        max_width: 1200
        target_columns: 3

    views:
      sppm_main:
        label: Main Process Map
        diagram: sppm
        publication:
          page_format: letter
          header:
            enabled: true
          footer:
            enabled: true
        layout:
          wrap: auto
          target_columns: 3

      spaghetti_material:
        label: Material Travel
        diagram: spaghetti
        spaghetti:
          channel: material
          people_mode: aggregate
        publication:
          page_format: tabloid
          header:
            enabled: false
          footer:
            enabled: false

```

Human-friendly shorthand guidance:

- If a view shares defaults, do not repeat those fields.
- If only one render perspective is needed, authors may omit `views` entirely
  and rely on `render.defaults`.
- Bundle pages should reference existing view ids rather than restating full
  view configuration per page.

Notes:

- `defaults` applies to all views unless overridden.
- `views` defines named projections for the same underlying process.
- Each view key is a stable machine identifier. `label` is optional display
  text and may change without changing the identifier used by CLI, bundles, or
  automation.
- `diagram` remains optional in `defaults`; if omitted there, each view must set it.
- Shared `publication` and `layout` sections carry cross-renderer intent.
  Renderer-specific options live in a subtree named for the renderer, such as
  `spaghetti`, `sppm`, `swimlane`, or `value_stream`.
- A renderer-specific subtree must agree with the resolved `diagram`; unrelated
  renderer subtrees are rejected or warned according to validation mode.
- Retired metadata placements are rejected rather than normalized.

### 0.3 theming extension

Render defaults and named views may select a registered theme and provide a
small explicit style delta:

```yaml
process:
  render:
    defaults:
      theme: white_belt
      style:
        canvas:
          background: "#fffdf8"
        typography:
          font_family: ["Source Sans 3", "Arial", "sans-serif"]
          scale: 1.05

    views:
      monochrome_print:
        diagram: sppm
        theme: monochrome
```

The source-level `style` block is intentionally limited to the shared typed
contract. It does not permit arbitrary SVG properties or per-node overrides.
New reusable themes are authored once under top-level `[themes.<name>]` in
`diagrams.toml`, may extend one parent, and resolve through the same central
registry as built-ins.

### Accepted vocabulary

After flowchart removal, maintained diagram identifiers are `sppm`,
`swimlane`, `spaghetti`, and `value_stream`.

Spaghetti intent uses:

- channels: `material`, `people`, `both`
- people modes: `aggregate`, `worker`

The schema, validator, resolver, CLI, and tests must retire or explicitly
migrate the stale render-intent-only values `equipment` and `individual`.
Until those layers agree, the accepted contract is an implementation gap rather
than a claim about current runtime behavior.

Orientation belongs to render options rather than diagram identifiers.
Current CLI orientation values are `lr` and `tb`.

Dimensions accept `px`, `in`, `cm`, and `mm`. Bare numeric values remain
compatible and are interpreted as pixels.

### Should intended render modes be in source?

Yes, as optional named views.

Rationale:

- A process usually has multiple legitimate visual perspectives.
- Keeping those perspectives in source improves reproducibility in docs and CI.
- Named views avoid forcing a single renderer worldview.

Important constraint:

- One source must support many views.
- View selection should be explicit (`--view sppm_main`) and overrideable
  (`--diagram spaghetti`), not inferred from file path.

### CLI evolution

Keep current flags. Add only small routing helpers:

- `--view <name>`: select a named source view.
- `--list-views`: print available view ids and diagrams from source metadata.

All existing flags continue to work and override source values.

### Minimal schema keys (phase 1)

Start narrow to reduce risk:

- `render.defaults.diagram`
- `render.defaults.publication.page_format`
- `render.defaults.publication.header.enabled`
- `render.defaults.publication.footer.enabled`
- `render.defaults.layout.wrap`
- `render.defaults.layout.max_width`
- `render.defaults.layout.target_columns`
- `render.views.<id>.diagram`
- `render.views.<id>.label`
- Optional view overrides for the same publication/layout keys

Defer until phase 2 or later:

- Renderer-specific deep subtrees beyond currently supported options
- Pagination policies and multi-page sequencing directives

### Validation rules

- Unknown `render.views` entries are allowed but warned if malformed.
- `render.views.<id>.diagram` must be one of supported diagrams.
- `render.views.<id>.label`, when present, must be non-empty display text.
- `publication.page_format` must be one of known presets.
- Dimension fields accept positive numbers interpreted as pixels or positive
  values with `px`, `in`, `cm`, or `mm` units.
- Count fields such as `target_columns` must be positive integers.
- `header.enabled` and `footer.enabled` are booleans.

Validation usability rules:

- Diagnostics should show the exact failing authored field path.
- Diagnostics should include one valid example snippet.
- For unknown keys (strict mode), diagnostics should suggest closest valid key.

### Current implementation and remaining publication work

First-class process render intent, named view inheritance, CLI overrides and
shared render-option validation are implemented. Source and canonical schemas
are generated; the old typed-metadata schema and source placements are removed.
Source metadata aliases are not migration paths.

Broader multi-page composition and belt-specific publication acceptance remain
separate roadmap obligations. They do not change the current book-aligned source
contract or require a source-language compatibility layer.

### Testing strategy

- Unit tests for resolver precedence and partial overrides.
- Integration tests for:
  - same `.flo` rendered through two named views (SPPM and spaghetti),
  - `--view` selection,
  - CLI override dominance,
  - fallback behavior when no render intent exists.
- Golden artifact tests for representative reference models.
- Authoring ergonomics tests:
  - minimal first-class render example remains valid,
  - single-view defaults-only example remains concise,
  - multi-view example avoids duplicated defaults.

### Compatibility constraints

- Existing `.flo` files without render intent must produce identical outputs.
- Existing CLI contracts and error codes must remain stable.
- Existing build scripts should need no immediate changes.

### Accepted decisions

- `render.views` uses stable machine identifiers with optional display labels.
- Cross-renderer publication and layout intent uses shared sections;
  renderer-specific options use renderer-named subtrees.
- Dimension fields accept `px`, `in`, `cm`, and `mm`; bare numbers remain
  pixel-compatible.
- CLI values override named views, named views merge over process defaults,
  process defaults override profiles, and profiles override renderer defaults.

### Decision summary

Adopt source-level render intent with named multi-view support, keep CLI as
overrides, and complete the phased resolver, schema, validator, and vocabulary
alignment without changing legacy inputs silently.
