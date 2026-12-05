# Swimlane Renderer Design

Status: accepted

## Why This Exists

Swimlane diagrams organize process steps into horizontal or vertical lanes,
typically representing roles, departments, or systems involved in the process.
This specification clarifies visual conventions and behavioral expectations so
swimlane rendering remains maintainable and consistent as features evolve.

Current implementation status:

- Swimlane is a maintained direct-SVG diagram family.
- Layout is built through the FLO-owned ELK request/result seam in
   `src/flo/render/layout_core/`.
- Deprecated Graphviz-era behavior is not part of the active renderer path.

## Visual Conventions

### Lane Organization

Swimlanes group nodes by the `lane` field in the process model:

- ELK lays out the process as a flat graph. The swimlane renderer uses its
  flow layers to place nodes inside continuous SVG lane bands.
- Declared lanes keep declaration order when present.
- Lane IDs discovered from node assignments are appended by first node
   occurrence.
- Unlaned work nodes are assigned to a synthetic `unassigned` lane so they
   remain visible in the responsibility view. When responsibility lanes exist,
   unlaned start and end events use boundary surfaces before and after those
   lanes. Process position still follows the flow layers.
- Cross-lane edges remain explicit SVG edges between the laid-out nodes.

### Node Rendering

Swimlane is an SPPM projection organized into responsibility lanes.
It uses the same measured nodes, display content, typography, and semantic
theme roles as SPPM. This
includes task-card headers, decision diamonds, queue color bands, and dashed
subprocess ellipses. Swimlane labels wrap within the responsibility bands.

Subprocess nodes that are collapsed (`parent_only` view) show a composite label
indicating detail-map availability.

### Edge Routing

Swimlane routes edges through ELK geometry normalized into FLO's
backend-neutral `LayoutResult` contract:

- Normal edges are routed between their final positions inside the bands.
- ELK orders the flow layers using forward transitions. The band layout then
  routes explicit rework returns with dashed connectors.
- Connector endpoints meet the same shape outlines used by SPPM.
- Edge labels come from outcome or label metadata on the canonical edge.
- Rework and richer process-map affordances should use the same shared SVG edge
   primitives as other maintained diagram families.
- Cross-lane edges are rendered as ordinary process transitions whose endpoints
   happen to sit in different lane frames.

### Subprocess Projection

When `subprocess_view` is set to `parent_only`, subprocess nodes remain visible
as composite nodes, but their child nodes are collapsed and replaced by
collapsed-parent references.

## Layout Behavior

- Left to right (`lr`) uses horizontal lanes stacked top to bottom.
- Top to bottom (`tb`) uses vertical lanes arranged left to right.

## Renderer Boundary Model

Swimlane rendering follows the shared renderer architecture:

1. **Input normalization**
   Extract nodes, edges, and lane assignments from canonical IR or dict input.

2. **ELK request assembly**
   Apply subprocess projection, measure nodes with the shared process-map
   rules, and build ordered lane and edge contracts.

3. **Layout normalization**
   Execute the ELK adapter, then use its flow layers to place nodes and route
   their transitions inside the ordered lane frames.

4. **SVG presentation**
   Render lane frames, kind-based node shapes, edge paths, and labels with
   shared SVG primitives.

Lane grouping, lane frames, and lane-aware placement are swimlane-specific.
Where those placement constraints conflict with SPPM mainline or rework-row
placement, lane layout takes precedence without changing transition semantics.

## Current Module Layout

- `src/flo/render/swimlane/renderer.py`
   Direct-SVG swimlane artifact entrypoint.
- `src/flo/render/swimlane/layout.py`
   Swimlane-owned ELK request construction and layout adapter.
- `src/flo/render/swimlane/bands.py`
   Responsibility band placement and edge routing.
- `src/flo/render/swimlane/primitives.py`
   Swimlane-owned lanes, edges, markers, and definitions.
- `src/flo/render/shared/process_map_nodes.py`
   Shared node measurement, text positions, and SVG emission.
- `src/flo/render/layout_core/elk.py`
   Shared request serialization, execution, and result normalization.
- `src/flo/render/layout_core/elk_support.py`
   Shared graph extraction and renderer-neutral ELK helpers.
- `src/flo/render/shared/svg.py`
   Renderer-neutral accessibility mechanics only.

## Edge Cases and Policies

### Missing Lane Metadata

If a node lacks a lane assignment:

- Work nodes are included in a synthetic `unassigned` lane.
- Start and end events use synthetic process-boundary surfaces when assigned
  responsibility lanes exist.
- It remains reachable and renderable.
- A future enhancement may issue a diagnostic when this weakens responsibility
   analysis.

### Cross-Lane Edges Without Wrapping

Edges that cross lanes remain normal process transitions in the request model.

The renderer should keep them visually understandable without allowing lane
grouping to redefine handoff semantics.

### Subprocess Nesting in Swimlanes

Subprocess nodes show their composite label and are clustered with their
parent lane. Child nodes are hidden when `parent_only` is active.

## Guidance for Swimlane Extensions

Future swimlane work should:

- Keep lane cluster assignment separate from lane-agnostic shared routing.
- Use shared SVG edge primitives for boundary/rework handling.
- Reuse shared subprocess projection logic.
- Avoid introducing swimlane-specific edge attributes into shared modules.
