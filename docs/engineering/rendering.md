# Rendering

Start with the diagram contracts to determine what each view must preserve.
The layout sections explain how each backend meets those requirements.
Check [supported outputs](../user_guide.md) before choosing a backend.

- [Renderer Architecture Boundaries](#renderer-architecture-boundaries)
- [Render Platform Target Architecture](#render-platform-target-architecture)
- [Publication Model](#publication-model)
- [Process Map](#process-map)
- [Render Themes](#render-themes)
- [Spaghetti Map](#spaghetti-map)
- [Standard Process Procedure Map (SPPM)](#standard-process-procedure-map-sppm)
- [Swimlane](#swimlane)
- [Value Stream Map](#value-stream-map)
- [Render Geometry And Overflow](#render-geometry-and-overflow)
- [FLO-owned layout finalization and SVG consumption](#flo-owned-layout-finalization-and-svg-consumption)
- [Render Stack Direction](#render-stack-direction)
- [Layout To Canvas Boundary Contract (ELK/SVG)](#layout-to-canvas-boundary-contract-elksvg)
- [Spaghetti Renderer Design](#spaghetti-renderer-design)
- [SPPM Renderer Design](#sppm-renderer-design)
- [SPPM Publication and Feature Completeness Design](#sppm-publication-and-feature-completeness-design)
- [Swimlane Renderer Design](#swimlane-renderer-design)
- [Value Stream Renderer Design](#value-stream-renderer-design)

## Renderer Architecture Boundaries

Each diagram owns its projection and policy. The shared platform handles layout execution and SVG infrastructure.

Design note · [Renderer Architecture Boundaries](design/boundaries.md)

## Render Platform Target Architecture

The platform separates diagram preparation, layout, final geometry and emission. Proposed extensions in the design note remain subject to review.

Design note · [Render Platform Target Architecture](design/render_platform_target_architecture.md)

## Publication Model

Publication places rendered views and document elements on a page while preserving the canonical process model.

Design note · [Publication Model](design/publication_model.md)

## Process Map

Purpose: define the shared normative semantics for FLO's rich process-map
family.

### Intent

A process map is FLO's rich process-graph visualization family.

It presents the canonical process graph with a broader visual and semantic
surface than a minimal control-flow diagram. A process map may add richer shapes,
annotations, continuation conventions, and analytics-oriented adornments, but
it still derives its meaning from the same underlying process structure.

In the current specification set, `sppm` and `swimlane` are process-map
variants.

### Required inputs

A process map is derived from canonical FLO process structure:

- first-class process identity and context
- nodes and edges
- decision outcomes and rework semantics
- optional subprocess relationships
- optional lane assignments when a variant needs them
- optional approved derived analysis or explicit display extensions when a variant supports it

Explicit presentation extensions may refine rendering, but it does not replace
the canonical process graph as the semantic source.

### Normative characteristics

A process map in FLO must satisfy the following characteristics:

1. Process-graph preservation
   - The diagram represents the canonical FLO process graph rather than an
     alternate model.

2. Rich node-kind visibility
   - The visual treatment must preserve distinctions between meaningful node
    kinds and support a broader shape vocabulary than a minimal control-flow diagram when
     the variant requires it.
   - This includes accepted control-flow kinds such as `decision`, `queue`,
     `wait`, `subprocess`, `parallel_split`, and `parallel_join`.

3. Explicit branching and rework visibility
   - Directed edges, outcomes, and rework-oriented flow must remain legible so
     the reader can understand process logic, not just local sequencing.
   - Handoff-bearing transitions should remain readable as distinct semantic
     relations when the variant surfaces them.

4. Variant-specific structural grouping
   - A process-map variant may organize the same process graph by lanes,
     sections, continuation surfaces, or similar grouping devices, but these
     devices must not change process meaning.

5. Analytics-compatible annotation surface
   - Approved analysis or summary information may be shown as annotations when
     the variant supports it, but those annotations must not redefine the core
     process semantics.

6. Optional subprocess projection
   - Subprocess expansion, collapse, or related projection choices may change
     presentation density but must not change underlying process meaning.

### Non-goals

A process map is not:

- a simulation output
- a facility layout map
- a free-form reporting canvas for arbitrary KPIs
- a substitute for the canonical IR or core-language semantics

### Relationship to other documents

- Shared rich process-map semantics are defined here.
- Variant-specific meaning belongs in [SPPM](#standard-process-procedure-map-sppm) and [swimlane](#swimlane).
- Core process semantics belong in [the user guide](../user_guide.md#flo-core-language).
- Implementation strategy belongs in `docs/engineering/`.

## Render Themes

Status: implemented for FLO 0.3.

### Purpose

A render theme is a named, reusable presentation policy for maintained FLO
diagrams. Themes let a team establish book, screen, print, or organizational
presentation choices in one place without embedding arbitrary style overrides
in individual process steps.

The current runtime resolves maintained SVG presentation through this shared
contract. Existing `sppm_theme` and `sppm_themes` inputs remain supported as a
compatibility adapter into the central registry.

### User-facing home

Repository or project themes live in one top-level `themes` section of
`diagrams.toml`. Built-in themes use the same typed shape. A theme may extend
exactly one named parent and provide only the values it changes.

```toml
[themes.white_belt]
extends = "default"

[themes.white_belt.canvas]
background = "#fffdf8"

[themes.white_belt.typography]
font_family = ["Source Sans 3", "Arial", "sans-serif"]
scale = 1.05

[themes.white_belt.roles.queue]
fill = "#ffb74d"
border = "#e65100"
title_text = "#0f172a"
detail_text = "#475569"
```

Theme selection is available through profiles, process render defaults, named
views, and an explicit CLI override. The CLI remains the highest-precedence
session override.

`mpi-lms` is the built-in MPI publication and LMS color theme.
It uses Linux Libertine with system fallbacks, a neutral canvas and white process
surface, narrow teal/ochre/red task accents for VA/RNVA/NVA, an information-blue
decision role, neutral queues, and explicit muted-red rework connectors.

#### MPI palette ownership

FLO reads the color tokens and configured serif family from the installed
`mpi-theme>=0.2` package. FLO maps them to process-map and movement-map roles,
and the legacy SPPM adapter uses the same resolved roles. When upgrading the
locked version, review the theme and diagram goldens for visual changes.

SVGs declare the family and fallback stack. The viewer uses Linux Libertine
when the font is available locally. The installed `mpi-theme` package includes
the OpenType fonts under `mpi_theme/assets/vendor/fonts/linux-libertine`.

```bash
uv run flo render process.flo --diagram sppm --theme mpi-lms --export svg
```

SPPM SVG output includes the selected theme name and complete resolved token set
in the `flo-theme-tokens` metadata element for deterministic downstream
inspection and customization.

The maintained approval model is
`examples/reference/mpi_lms_theme_specimen.flo`.
It covers RNVA, VA, queue, decision, NVA correction, ordinary flow, and an
explicit rework return.

Repository defaults use `[render]`, while reusable themes use `[themes]`:

```toml
[render]
theme = "white_belt"

[render.style.canvas]
background = "#fffdf8"

[render.style.typography]
font_family = ["Source Sans 3", "Arial", "sans-serif"]
scale = 1.05
```

The equivalent explicit CLI controls are `--theme`, `--background-color`,
`--font-family`, and `--typography-scale`. Font families on the CLI are a
comma-separated ordered list. The supported scale range is `0.75` through
`1.5`.

### Shared typed contract

The central theme contract contains:

- `canvas.background`
- `typography.font_family`: a non-empty ordered fallback list
- `typography.scale`: a bounded positive multiplier
- shared publication and diagram roles for primary and secondary text,
  connectors, rules, and neutral surfaces
- process-semantic roles for `va`, `rnva`, `nva`, `unknown`, `decision`,
  `queue`, `start_end`, and `rework`, each with typed fill, border, title-text, and
  detail-text colors
- registered renderer extensions for genuinely renderer-specific roles

Registered renderer extensions include spaghetti route, boundary, and location
roles plus value-stream information and material route roles. Renderer
extensions remain part of the central schema and registry. A
renderer may adapt resolved semantic roles to its shapes, but it may not create
an independent theme registry or require users to edit renderer source.

### Resolution and precedence

Theme resolution occurs in two stages.

1. Resolve the selected theme name using explicit CLI selection, named-view
   intent, process render defaults, `diagrams.toml` defaults, profile defaults,
   then the built-in default.
2. Resolve the selected theme and its single-parent inheritance, then apply
   explicit style-property overrides using CLI, named view, process defaults,
   `diagrams.toml`, profile, resolved theme, then renderer safety fallbacks.

Every merge is field-wise and deterministic. Theme inheritance cycles, unknown
parents, invalid colors, empty font lists, out-of-range scales, and unregistered
roles produce usage-stage diagnostics that identify the configuration path. New shared-theme configuration does not
silently discard malformed values.

### Cross-diagram behavior

Maintained SVG diagrams consume the same resolved canvas and typography values.
Semantic roles apply where the diagram presents the corresponding concept. A
theme does not force every renderer to use every role, and it does not change
process semantics, layout topology, or analysis results.

The same resolved input, theme registry, theme selection, and explicit
overrides must produce byte-identical supported SVG output on the supported
platform.

### Accessibility and safety

Built-in themes must preserve readable contrast and must include print and
monochrome treatments. Theme validation reports contrast risks where FLO can
evaluate them. Shape, label, line style, and other non-color semantics remain
available so color is never the only carrier of process meaning.

### Non-goals for 0.3

- per-node arbitrary colors or fonts
- a graphical theme editor
- multiple-inheritance or conditional themes
- downloadable theme packages or remote registries
- exact physical geometry or multi-page composition

## Spaghetti Map

Purpose: define what a spaghetti map means in FLO and which behavior is part of
its normative contract.

### Intent

A spaghetti map is FLO's movement-visualization diagram.

It shows how materials, people, or both move across physical or logical
locations associated with a process. Its primary use is operational analysis,
layout review, and waste identification rather than step-by-step work
instruction.

### Required inputs

A spaghetti map depends on two layers of information:

1. Canonical FLO process structure for inferring movement paths.
2. Declared locations with first-class spatial coordinates for positioning movement-route endpoints.

If spatial evidence is incomplete, FLO follows the deterministic partial or
strict policy below. It never invents coordinates.

### Normative characteristics

A spaghetti map in FLO must satisfy the following characteristics:

1. Movement-oriented representation
   - The diagram represents inferred movement between locations, not the full
     control-flow graph.

2. Channel-aware rendering
   - FLO must support movement views for material, people, or both.
   - Shared routes may be drawn with separate strokes to distinguish their
     channels. Stroke offsets leave the underlying locations and inferred
     distances unchanged.
   - These views are derived from canonical `consumes` and `produces`,
     `performed_by`, and location semantics without reading retired relation aliases.

3. Location-based topology
   - Nodes represent locations or movement-relevant places, not arbitrary FLO
     step shapes.

4. Analysis/rendering separation
   - Movement inference belongs to analysis semantics; the renderer visualizes
     that inferred movement surface.

5. Graceful degradation
   - Default mode renders complete positioned routes and identifies omitted
     data explicitly.
   - Strict mode rejects any selected route with an unpositioned endpoint.
   - Absent performer-specific evidence degrades predictably according to the
     selected aggregation mode.

### Coordinate units

Positioned locations use the supported spatial units `mm`, `cm`, `m`, `in`, and
`ft`; an omitted unit defaults to `m`. Coordinates share an origin and axis
orientation. Unit conversion does not align independently defined coordinate
frames.

Movement analysis and rendering consume the same derived location index. When
positioned locations mix supported units, this index converts both axes to
metres before distance calculation or SVG projection. Homogeneous maps retain
their authored unit and scale. Optional boundary coordinates are expressed in
the resulting map coordinate unit. Canonical source/IR/JSON quantities retain
their authored values and units.

Inferred distances are straight-line Euclidean distances in the derived index
unit. Missing, invalid, or non-finite coordinates provide no inferred distance;
a non-finite calculated distance is unavailable. Unsupported units on directly
supplied unvalidated input do not acquire support through the unit library.

### Missing-spatial behavior

#### Default partial mode

- A route is renderable only when both endpoint locations have numeric spatial
  coordinates.
- FLO renders all renderable selected routes and omits selected routes with one
  or two unpositioned endpoints.
- An incomplete result emits the stable `spaghetti-missing-spatial` warning to
  `stderr`.
- The warning lists missing location IDs in sorted order and reports omitted
  location and route counts.
- The SVG includes a visible `Partial map` notice with the omitted counts so a
  detached artifact cannot be mistaken for complete spatial evidence.
- If no selected route remains renderable, FLO fails with a render error and
  emits no misleading empty map.

#### Strict mode

Strict mode fails before artifact emission if any selected route has an
unpositioned endpoint. Diagnostics use the same stable code and deterministic
location ordering as partial mode.

#### Prohibited fallback

The implementation must not synthesize coordinates, approximately place
missing locations, or invoke automatic graph layout for a spaghetti map.
Such placement would imply spatial evidence the model does not contain.

### Non-goals

A spaghetti map is not:

- a publication-first work instruction document
- a canonical serialization of process structure
- a simulation of travel time by itself
- a substitute for facility CAD or detailed layout engineering

### Relationship to other documents

- Diagram meaning is defined here.
- Renderer structure and implementation boundaries belong in
  `docs/engineering/rendering.md`.
- Movement analysis behavior belongs in the analysis implementation and any
  future movement-analysis spec.
- Core process semantics belong in `docs/user_guide.md`.

## Standard Process Procedure Map (SPPM)

Purpose: define what an SPPM means in FLO and which behavior is considered
part of the normative diagram contract.

### Intent

An SPPM is FLO's default rich process-map variant.

It presents a process as a structured, reader-friendly diagram intended for
operational communication, work instruction, review, and continuous-improvement
analysis. Compared with a minimal flowchart, an SPPM favors richer process
objects, denser but controlled annotation, and stronger legibility rules for
complex maps.

Declared work-card value classes also appear as `Class: VA`, `Class: RNVA`, or
`Class: NVA` text in every density mode, so their meaning survives color removal.
Unknown or omitted classes are not guessed. The monochrome theme uses neutral
grays for SPPM shapes, text, connectors, and annotations.

### Required inputs

An SPPM depends on:

1. The rich process-map semantics defined in [the process map contract](#process-map).
2. Optional supplied evidence profiles and derived analysis metrics.
3. Optional explicit presentation extensions that refines, but does not replace, the
  underlying canonical process graph.

### Normative characteristics

An SPPM in FLO must satisfy the following characteristics:

1. Process-map-first representation
   - The diagram represents the canonical process graph and richer process-map
     semantics, not an alternate model.

2. Rich process-object vocabulary
   - The diagram may use a broader shape and annotation vocabulary than a
     minimal flowchart when needed to express approved FLO process-map
     semantics and LSS-oriented analysis surfaces.

3. Legible structured layout
   - The layout should prioritize readable node labels, stable routing, and
     intelligible continuation handling for dense maps.

4. Explicit decision visibility
   - Decision points and their outcomes must remain visually distinguishable so
     branching logic is clear to a reader.

5. Optional metrics as annotations
   - Summary metrics may be shown when supplied or derivable from approved FLO
     analysis surfaces, but the SPPM does not redefine process semantics.
   - Work-step cards show declared active processing as `P/T` and declared setup
     or changeover as the distinct `S/T` metric. Queue shapes show declared
     queue delay as `W/T`. Declared zero processing, waiting, and setup durations
     remain visible in full and compact metric projections. Wait labels normalize
     supported duration units to minutes; missing units are never inferred.
     Missing applicable metrics display `P/T: ?`, `W/T: ?`, or `S/T: ?`
     without an invented unit or value. Queues display only their applicable
     waiting metric. Full and compact views show all three work-step metrics;
     teaching view retains its single primary metric. Compact cards group missing
     metrics on a separate line to preserve readability and width. Missing categories in an
     existing timing footer display `?`, while unavailable derived lead time is
     labeled `Unavailable` with analysis diagnostics. Valid partial timing evidence may
     still appear in the footer without implying complete lead time.
   - When timing is declared for the complete visible process, the publication
     footer consumes the typed static timing result for cycle, waiting,
     changeover, and lead time. It must not independently sum raw evidence independently.
   - One complete path may show one lead time. Complete alternatives show a
     lead-time range. Incomplete, cyclic, or parallel timing shows an unavailable
     lead time and directs the reader to `flo inspect` diagnostics.
   - A partial projection does not reuse whole-process timing totals. If no
     timing is declared, FLO does not add an empty timing footer. Explicit
     footer metrics may replace generated rows with the same label.

6. Publication composition is adjacent, not defining
   - Headers, footers, captions, and other page furniture may accompany an
     SPPM in publication workflows, but those surfaces are not the core
     defining semantic difference between SPPM and other process-map variants.

7. Rectangular-grid centroid alignment
   - Node shape centroids must align to intersections of a rectangular layout
     grid.
   - The layout engine should be configured to produce this alignment directly,
     not inferred from renderer-side geometry mutation.

8. Mainline and rework row semantics
   - An unwrapped primary path from start to stop must flow left-to-right on
     one dominant mainline row.
   - A linear LR process may be split into ordered publication rows. Every row
     flows left-to-right, and each row boundary uses an explicit orthogonal
     bottom-to-top continuation corridor without changing canonical graph
     order. Branching or rework graphs are not automatically row-wrapped from a
     profile hint, but an explicit requested artifact width opts them into
     width-constrained wrapping.
   - Unwrapped rework paths use a secondary row below the mainline. Explicitly
     width-wrapped maps use the deterministic local placement policy below.
     Internal correction edges follow computed row order and share the dotted
     rework style while retaining their ordinary graph semantics. A return
     from below attaches to the target's southern port (the bottom tip for a
     queue); a return from above attaches to its northern port.

9. Start/end horizontal boundary contract
   - On an unwrapped dominant row, no node may be placed to the left of the
     start node centroid or to the right of the stop/end node centroid.
   - On a wrapped linear map, the start and stop bound their respective first
     and last continuation rows; global horizontal bounds do not imply process
     order across rows.

10. Orthogonal edge routing
  SPPM connectors must route as orthogonal polylines (horizontal/vertical
  segments), with arrowheads preserving directed process flow. Rework captions
  are placed after routing and must not act as layout obstacles that introduce
  connector detours.

11. Port-based connector attachment
  Connectors must originate and terminate at explicit node ports. Each node
  must expose top, right, bottom, and left ports positioned at the midpoint of
  the corresponding boundary edge. Connector attachment should prefer
  semantically appropriate sides (for example, left-to-right chains use
  right-to-left attachments, while rework branch and return connectors use
  the sides appropriate to their declared endpoints).

12. Decision geometry
  Decision nodes use a moderately upright diamond whose height is at least 57%
  of its width. Content may expand the shape, but the default must not collapse
  into a shallow lozenge that obscures top and bottom branch attachment.

13. Minimum spacing contract
  Layout must enforce non-trivial minimum horizontal and vertical separation
  between node boundaries to preserve readability under dense annotations.

### Non-goals

An SPPM is not:

- a simulation output
- a facility layout map
- a process mining timeline
- a free-form reporting canvas for arbitrary KPIs
- a minimal flowchart

### Regression And Stability Gates

The canonical SPPM corpus manifest is
`examples/conformance/sppm_corpus.json`. Accepted normalized layout and SVG
artifacts live under `tests/golden/sppm/` and must never be hand-edited.
The `washnfold_white_belt` case is the release-blocking book-profile artifact
for the White Belt material. `scripts/rendering/build_white_belt_book_artifact.py` is the
only supported copy/check path for the book-consumed `washnfold.svg`.
The `simple_decision_book` case is the compact book-profile acceptance artifact
for a decision diamond with two labeled, spatially distinct branches.

Every change that can affect SPPM geometry or diagnostics must pass:

- the SPPM layout-invariant suite
- byte-identical baseline regeneration and drift comparison
- focused determinism tests for ordering and accepted strategy behavior

The promoted production layout strategy remains frozen for ordinary
correctness work. The historical strategy matrix is run only for a deliberate
redesign, and reopening the strategy requires an explicit accepted decision.

An intentional golden update must regenerate artifacts, review every diff,
rerun the drift check, and explain the accepted change and review evidence.
Generated artifacts are never edited by hand.

The executable commands and corpus procedures live with
`scripts/rendering/check_sppm_baseline_drift.py`,
`scripts/rendering/build_sppm_baseline_artifacts.py`, and
`tests/unit/test_sppm_layout_invariants.py`.

### Relationship to other documents

- Diagram meaning is defined here.
- Shared rich process-map semantics belong in [the process map contract](#process-map).
- Renderer decomposition and refactor boundaries belong in
  `docs/engineering/rendering.md`.
- Structural IR contract belongs in `schema/flo_ir.json`.
- Core process semantics belong in `docs/user_guide.md`.

### Deterministic local rework placement

For explicitly sized, wrapped left-to-right maps, mainline row membership is
fixed before rework placement. An isolated linear correction with exactly one
departure and one rejoin on the same mainline row has two candidates: directly
above or directly below that row. The first and last correction nodes align with the departure and rejoin
columns when node widths and a minimum 24px local correction gap permit
straight vertical connectors. When necessary, the rejoin column and later
nodes on that row move right once to reserve this clearance, preserving row
membership. Natural row bounds may extend rightward to retain alignment;
final artifact geometry still honors the requested size. Otherwise the correction row is packed between those columns and
connectors retain orthogonal bends; simplification must not turn those bends
into diagonal shortcuts. Internal connectors between correction nodes share
the dotted rework color and arrowhead without acquiring branch/return semantics.

Candidates are ranked lexicographically by connector/node and reserved-caption
collisions, connector crossings, bends, and Manhattan route length. An exact
tie selects below. Each correction connector reserves the same 240px by 24px
caption envelope regardless of caption wording or presence. Labels do not
classify branches or select their side. Branches are processed in mainline
order, with source and target IDs breaking ties. Each branch is scored exactly
twice; placement never repacks the mainline or repeats until convergence.

If neither candidate is collision-free, retain the outside fallback row.
Shared correction paths, nested cycles, and rejoins on a different mainline
row also retain that fallback. Independent eligible chains may receive
separate local rows. Ports follow the selected relative positions: upward
connectors leave north and enter south; downward connectors leave south and
enter north. Connections skipping a row use an outside gutter, with the
shorter route selected and a left-gutter tie-break, rather than traversing
intervening nodes. Existing placement remains in use for other orientations
and diagrams without explicit width-driven rework wrapping.

## Swimlane

Purpose: define what a swimlane diagram means in FLO and which behavior is part
of its normative contract.

### Intent

A swimlane diagram is FLO's lane-organized rich process map.

It presents the canonical process graph using the richer process-map semantics
defined in [the process map contract](#process-map), while organizing the same process objects into
lanes so a reader can understand complex handoffs across roles, departments,
systems, or other responsibility surfaces.

### Required inputs

A swimlane diagram depends on:

1. The rich process-map semantics defined in [the process map contract](#process-map).
2. Lane assignments when present.
3. Optional subprocess relationships and render intent.

When lane assignments are incomplete, FLO may still render the process, but the
responsibility view becomes partial rather than disappearing entirely.

Render the swimlane from the same validated `.flo` source used for SPPM and
canonical JSON. For the Riverside Yellow Belt responsibility exercise in
Chapter 23, use the print theme and top-to-bottom flow:

```sh
flo render riverside-intake.flo --diagram swimlane --orientation tb \
  --theme print --layout-fit fit-strict --render-to riverside-intake-swimlane.svg
```

### Normative characteristics

A swimlane diagram in FLO must satisfy the following characteristics:

1. Process-map preservation
   - The diagram still represents the canonical process graph and richer
     process-map objects rather than a separate lane-only abstraction.

2. Lane-based grouping
   - Nodes with lane assignments must be organized by lane so responsibility
     boundaries are visible.
   - Labels use declared lane names where supplied. Work labels wrap within
     their node shapes so a reader can follow the route between tasks.
   - Process sequence runs along the lanes. In left-to-right orientation,
     ownership is shown in stacked rows. In top-to-bottom orientation,
     ownership is shown in side-by-side columns. A handoff crosses the
     boundary between the responsible lanes.

3. Usable handling of unlaned nodes
   - Nodes without lane assignments must remain renderable even when they do
     not belong to a lane grouping.

4. Cross-lane flow visibility
   - Edges that cross lane boundaries must remain understandable as transitions
     between responsibility surfaces.
   - Cross-lane flow is useful evidence for handoff analysis, but lane changes
     do not redefine the underlying handoff semantics owned by the core
     language.

5. Rich process-map affordances remain available
   - Lane organization must not force the diagram back down to minimal
     flowchart semantics; richer shapes, annotations, and approved
     analytics-oriented adornments remain part of the supported semantic
     surface.

6. Optional subprocess projection
   - Subprocess expansion or collapse may change presentation density but must
     not change process meaning.

### Non-goals

A swimlane diagram is not:

- a minimal flowchart with lane bands added on top
- a movement-analysis map
- a guarantee of organizational correctness beyond the declared lanes
- a substitute for core semantic validation

### Relationship to other documents

- Diagram meaning is defined here.
- Shared rich process-map semantics belong in [the process map contract](#process-map).
- Renderer structure and lane-rendering boundaries belong in
  `docs/engineering/rendering.md`.
- Core process semantics belong in `docs/user_guide.md`.

## Value Stream Map

Purpose: define what a lean-style value stream map means in FLO and which
behavior is part of its normative contract.

Lifecycle: implemented in 0.3 as the maintained `value_stream` SVG renderer;
stable-tier style, accessibility, and release-corpus promotion is required by
0.5.

### Intent

A value stream map is FLO's lean-oriented flow visualization for showing how
work, information, and material move through a process system.

Unlike a plain flowchart, a value stream map is not only about control-flow
order. It is intended to help a reader understand the relationship between
process steps, information signals, material movement, waiting, and overall
flow efficiency.

### Required inputs

A value stream map depends on:

1. Canonical FLO process structure.
2. Declared information-item relations when information movement is to be
   shown explicitly.
3. Declared material-item relations when material movement is to be shown
   explicitly.
4. Optional timing, queue, inventory, or summary metrics when lean analysis
   annotations are desired.

When one of the two flow surfaces is incomplete, FLO may still render a partial
value stream map, but it should make the omission clear rather than silently
pretending the missing surface does not exist.

### Normative characteristics

A value stream map in FLO must satisfy the following characteristics:

1. Dual-flow representation
   - The diagram must support representation of both information flow and
     material flow within the same map.

2. Process-anchored meaning
   - Information and material flows must remain anchored to the canonical FLO
     process model rather than becoming an unrelated diagram.

3. Distinguishable flow surfaces
   - Information flow and material flow must remain visually or structurally
     distinguishable so a reader can tell which surface is being shown.

4. Lean-analysis orientation
   - The diagram may surface waiting, inventory, queue, lead-time, processing
     time, or related lean annotations when supplied or derivable from approved
     analysis inputs.

5. Graceful partial rendering
   - If only information flow or only material flow is available, the map may
     render a partial view, but it should preserve the distinction between what
     is known and what is absent.

### Non-goals

A value stream map is not:

- merely a restyled flowchart
- a facility-layout or travel-path diagram
- a publication-first work instruction surface
- a standalone simulation of throughput or scheduling behavior

### 0.3 delivery contract

The 0.3 release adds the value-stream-map surface as one coherent capability:

- public diagram identifier: `value_stream`
- render backend: direct SVG over the accepted ELK/FLO-owned-SVG platform where
  layout is required
- capability-matrix entry and early unsupported-pair diagnostics
- deterministic fixtures for full dual-flow, information-only,
  material-only, and missing-optional-metric models
- user documentation covering inputs, partial-data diagnostics, and the
  distinction from spaghetti and control-flow views

The renderer enters the maintained tier in 0.3 and must meet the stable-tier
style, accessibility, and release-corpus gates in 0.5. Implementation, tests,
capability declarations, and user-facing
documentation ship together; the normative contract does not treat a schema
placeholder alone as delivery.

### Projection rules

The backend-neutral projection uses validated canonical IR only. Items whose
kind is `information` or `material` are separated into their corresponding
surface. For each declared consumer, the projection chooses the nearest
producer that can reach it through canonical process edges. A consumer with no
reachable producer is connected to the external input boundary; a producer
with no reachable consumer is connected to the external output boundary.
Flat and recursively grouped canonical item collections have identical flow
meaning; group names and labels are not fabricated item IDs.

The projection does not infer item flow from control flow alone and does not
coerce unknown item kinds into either surface. Canonical work, queue,
subprocess, system-task, explicit hold, and decision nodes anchor the map.
Cards present named `primary` results, resolving queue/hold references without
copying evidence. The analytical timeline uses `analysis_input`; absent
analytical timing remains visibly absent. Work, queues and holds use `wait_time`. Cards retain declared waiting even when analysis
deduplicates its contribution. A known zero is shown as zero, not as absent.
Incomplete path evidence never becomes a complete timeline lead-time claim.

An absent information or material surface produces a stable
`value-stream-*-absent` diagnostic, a `value-stream-partial` CLI warning, and a
visible partial-map notice in the artifact.

### Relationship to other documents

- Diagram meaning is defined here.
- Core process semantics belong in `docs/user_guide.md`.
- Spaghetti-map semantics belong in `docs/engineering/rendering.md` when the
  concern is physical movement path visualization.
- Future implementation or renderer-boundary notes should live in
  `docs/engineering/`.
- Release ownership and tier gates live in `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`.

## Render Geometry And Overflow

Decision record · [Render Geometry And Overflow](adr/render_geometry_overflow.md)

Geometry resolves through one renderer-neutral contract with positive `px`,
`in`, `cm`, and `mm` dimensions normalized at 96 px per inch using deterministic
half-up rounding.

- A request with both width and height declares an exact canvas.
- A request with one dimension derives the other from the natural artifact
  aspect ratio.
- A named publication page format supplies exact page bounds and margins.
- A natural render with no requested dimensions keeps renderer-owned bounds.

For single-page SPPM, requested geometry first becomes an orientation-aware
reflow constraint. If the reflowed diagram does not fit exact requested bounds,
the default `safe-fit` policy preserves aspect ratio and fits it only when the
resulting scale is at least `0.75`. A smaller scale emits no artifact and reports
the natural geometry, requested geometry, required scale, and legibility floor.
FLO never silently clips or paginates process content.

Users select an alternative behavior explicitly:

- `error` rejects any remaining overflow after reflow without scaling.
- `expand` is supported for standalone SVG only and enlarges the final canvas
  to contain the natural diagram at its original scale.
- `scale` fits supported standalone SVG output within the requested bounds and
  reports the applied scale. This explicit choice may go below the safe-fit
  legibility floor.
- `paginate` is supported only by composed publication outputs, initially SPPM
  via Typst.
  It preserves publication scale and creates a page series with stable step
  references and continuation anchors.

All resolved geometry, selected policy, derived dimensions, and applied scale
are inspectable in the artifact or publication provenance.

### Consequences

Exact dimensions are reliable for automation and publication because safe
reflow and fitting are deterministic and unreadable output is an actionable
failure by default.
Standalone SVG consumers may deliberately choose `expand` when natural-size
readability matters more than a fixed canvas.
Scaling and pagination remain visible author choices rather than renderer
heuristics.

The implementation must retain current wrapping controls as layout inputs, not
reinterpret them as overflow policy.

### Alternatives Rejected

#### Unbounded silent scale-to-fit

Rejected because it can make labels and semantic marks unreadable. Default
safe-fit is bounded by the documented legibility floor; smaller scaling requires
an explicit `scale` choice.

#### Silent pagination

Rejected because page boundaries, continuation context, and reading order are
part of publication meaning.

#### Visible SVG overflow outside an unchanged canvas

Rejected because embedding hosts may clip it and because it violates an exact
canvas request.

## FLO-owned layout finalization and SVG consumption

Decision record · [FLO-owned layout finalization and SVG consumption](adr/render_layout_finalization.md)

FLO retains ELK as an algorithmic layout engine and its four substantive packages.
No engine replacement, browser runtime, new top-level package, or general layout
plugin framework is introduced by this decision.

1. A diagram renderer owns its projection, measurements, semantic routing policy,
   wrapping, and annotation conventions. SPPM-specific correction placement and
   spacing belong to SPPM-owned layout policy, not a nominally neutral ELK adapter.
2. Renderer-neutral layout infrastructure owns engine protocol/execution,
   coordinate normalization, shared contracts, and genuinely reusable geometry
   mechanisms. It may execute injected diagram policy; it does not define it.
3. One production rendering orchestration path owns the order of geometry
   preparation, projection/measurement, engine execution, diagram finalization,
   viewport resolution, and emission. CLI and direct Python rendering use it;
   golden and diagnostic tools must consume it with explicit resolved options.
   Tooling may observe stage inputs/results, not assemble a competing sequence.
4. Before shape emission, FLO produces an inspectable finalized geometry value
   containing node and visible-lane bounds, routed edges and shape attachments,
   label/callout/token placements, occupied bounds, and diagnostics. Artifact
   viewport, fit, and scale remain explicit in the rendering result. Engine output
   is an intermediate value, not this final contract.
5. SVG shape emission consumes that finalized geometry. It may format coordinates,
   serialize paths/text, and apply paint and typography tokens. It must not choose
   placement, reroute edges, clip attachments, infer correction membership, or
   run collision-avoidance policy. Painting a supplied viewport transform is
   distinct from deciding diagram layout.
6. Publication planning remains adjacent to standalone figure rendering. Typst
   composes pages and references figures; it does not place or route process nodes.
   Headers/footers on standalone SVGs do not imply full paginated acceptance.

The finalized value's exact name and module layout are implementation choices
for the bounded remediation slices. It must expose what SVG emission actually
uses, preserve source IR, and support deterministic stage inspection without a
second rendering implementation. Explicit supported precomputed-layout entrypoints
must identify their stage and cannot masquerade as complete artifact rendering.

### Effective obligations and migration

This clarification is effective for acceptance of the next release under TR-118.
It preserves the existing responsibility split rather than granting permission
for scattered repairs. R1 implements shared execution and R2 restores diagram
policy ownership, closing AF-003 and AF-002. R3a implements the routed-geometry
stage before SVG. R3b completes attachments/annotations and closes AF-001.
Clean-candidate acceptance remains required in [the validation report](architecture.md#architecture-validation-white-belt-candidate).

Migration must preserve semantic identities, graph meaning, diagnostics, and
reviewed public output. A stage should move with its tests and ownership checks;
file extraction alone does not close a finding. Keep independent final-SVG checks
alongside finalized-geometry checks. No new source language or public CLI options
are required to implement this decision.

A browser may be used as a test consumer for font/legibility acceptance, consistent
with existing CI. The accepted no-browser-runtime constraint continues to prohibit
making product rendering depend on a browser.

## Render Stack Direction

Decision record · [Render Stack Direction](adr/render_stack_elk_svg_typst.md)

FLO will adopt the following target render stack:

- ELK for graph layout and routing where diagram families need algorithmic
  placement
- FLO-owned SVG emission as the canonical standalone graphics path
- Typst as the publication compositor for page-aware document output

Graphviz was accepted only as a temporary migration backend. It is now
deprecated and absent from the active renderer path.

### Decision Details

#### Why ELK

ELK is a better fit than Graphviz for explicit layout constraints, ports,
hierarchy, and routed edge geometry.

ELK is chosen as a layout engine, not as a publication or rendering engine.

#### Why FLO-owned SVG

SVG is the best canonical graphics artifact for FLO because it:

- embeds cleanly in notebooks, slides, reports, and web-adjacent contexts
- preserves vector fidelity
- can be converted to PNG or PDF when needed
- keeps diagram semantics and styling under FLO control

#### Why Typst

Typst is chosen for document composition because FLO needs a true page model in
publication mode but should not build a full compositor itself.

Typst is responsible for page composition, not graph layout.

### Explicitly Rejected Alternatives

#### Stay Graphviz-first

Rejected as the target architecture.

Reason:

- acceptable as an interim backend
- not acceptable as the long-term center for routing plus publication
- continues the current postprocess and workaround trend

#### Emit LaTeX instead of DOT

Rejected as the primary diagram backend.

Reason:

- LaTeX is a document system, not a strong general graph layout engine
- TikZ/PGF would make diagram generation harder, not cleaner
- it would worsen standalone embeddable graphics workflows

LaTeX-like document systems may still be considered later as publication
consumers, but not as FLO's primary renderer backend.

#### Browser-native rendering

Rejected due to the explicit no-browser-runtime constraint.

#### Commercial diagram engines

Rejected due to the explicit no-commercial-licensing constraint.

### Consequences

Positive consequences:

- clearer ownership boundaries between semantics, layout, rendering, and pages
- better long-term routing control than Graphviz
- standalone graphics remain first-class rather than side effects of document
  generation
- true publication output can evolve without turning FLO into LaTeX-by-hand

Negative consequences:

- FLO still owns meaningful rendering work, especially SVG emission
- migration will take multiple phases
- some diagram families will temporarily straddle Graphviz and the new stack

### Implementation Posture

The migration should be incremental.

- Preserve user-visible behavior while extracting backend-neutral contracts.
- Move diagram families independently rather than attempting a flag day.
- Treat spaghetti and SPPM differently from flowchart/swimlane when their
  semantics demand it.

### Follow-On Documents

- [Renderer migration work](../../.roadmap/issues/backlog/a184314b-render-platform-migration-plan.md)

## Layout To Canvas Boundary Contract (ELK/SVG)

Layout hands the canvas positioned geometry and bounds. The canvas consumes those positions without rerunning layout.

Design note · [Layout To Canvas Boundary Contract (ELK/SVG)](design/layout_canvas_boundary_contract.md)

## Spaghetti Renderer Design

The renderer projects locations and aggregates movement by channel using a shared spatial scale.

Design note · [Spaghetti Renderer Design](design/spaghetti.md)

## SPPM Renderer Design

The SPPM renderer finalizes node placement, routed connectors and annotations before SVG emission.

Design note · [SPPM Renderer Design](design/sppm.md)

## SPPM Publication and Feature Completeness Design

Publication design covers subprocess discovery, stable references, pagination and continuation cues. Check the supported output matrix for available features.

Design note · [SPPM Publication and Feature Completeness Design](design/sppm_layout_enhancement.md)

## Swimlane Renderer Design

The renderer groups work by lane while preserving the process topology and cross-lane handoffs.

Design note · [Swimlane Renderer Design](design/swimlane.md)

## Value Stream Renderer Design

The value stream renderer owns its projection and diagram-specific layout rules.

Design note · [Value Stream Renderer Design](design/value_stream.md)
