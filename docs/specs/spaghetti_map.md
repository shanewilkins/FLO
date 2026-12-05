# Spaghetti Map

Purpose: define what a spaghetti map means in FLO and which behavior is part of
its normative contract.

## Intent

A spaghetti map is FLO's movement-visualization diagram.

It shows how materials, people, or both move across physical or logical
locations associated with a process. Its primary use is operational analysis,
layout review, and waste identification rather than step-by-step work
instruction.

## Required inputs

A spaghetti map depends on two layers of information:

1. Canonical FLO process structure for inferring movement paths.
2. Declared locations with first-class spatial coordinates for positioning movement-route endpoints.

If spatial evidence is incomplete, FLO follows the deterministic partial or
strict policy below. It never invents coordinates.

## Normative characteristics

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

## Coordinate units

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

## Missing-spatial behavior

### Default partial mode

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

### Strict mode

Strict mode fails before artifact emission if any selected route has an
unpositioned endpoint. Diagnostics use the same stable code and deterministic
location ordering as partial mode.

### Prohibited fallback

The implementation must not synthesize coordinates, approximately place
missing locations, or invoke automatic graph layout for a spaghetti map.
Such placement would imply spatial evidence the model does not contain.

## Non-goals

A spaghetti map is not:

- a publication-first work instruction document
- a canonical serialization of process structure
- a simulation of travel time by itself
- a substitute for facility CAD or detailed layout engineering

## Relationship to other documents

- Diagram meaning is defined here.
- Renderer structure and implementation boundaries belong in
  `docs/design/renderers/spaghetti.md`.
- Movement analysis behavior belongs in the analysis implementation and any
  future movement-analysis spec.
- Core process semantics belong in `docs/specs/core_language.md`.
