# Swimlane

Purpose: define what a swimlane diagram means in FLO and which behavior is part
of its normative contract.

## Intent

A swimlane diagram is FLO's lane-organized rich process map.

It presents the canonical process graph using the richer process-map semantics
defined in `process_map.md`, while organizing the same process objects into
lanes so a reader can understand complex handoffs across roles, departments,
systems, or other responsibility surfaces.

## Required inputs

A swimlane diagram depends on:

1. The rich process-map semantics defined in `process_map.md`.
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

## Normative characteristics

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

## Non-goals

A swimlane diagram is not:

- a minimal flowchart with lane bands added on top
- a movement-analysis map
- a guarantee of organizational correctness beyond the declared lanes
- a substitute for core semantic validation

## Relationship to other documents

- Diagram meaning is defined here.
- Shared rich process-map semantics belong in `process_map.md`.
- Renderer structure and lane-rendering boundaries belong in
  `docs/design/renderers/swimlane.md`.
- Core process semantics belong in `docs/specs/core_language.md`.
