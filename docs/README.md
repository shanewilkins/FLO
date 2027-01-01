# Reading FLO

## Use the released software

Start with the [user guide](user_guide.md) for installation, a first process, commands and the released language reference.
The [examples](../examples/README.md) run against the released dialect.
See the [changelog](../CHANGELOG.md) for version history.

## Understand the language

1. The [manifesto](manifesto.md) describes what FLO owes the people doing the work.
2. The [white paper](white_paper.md) develops the design through a laundry order and six investigations.
3. The [language specification](language_specification.md) defines the Yellow Belt rewrite and its first compiler subset, S1.

The released compiler uses the language in the user guide.
The rewrite examples are design material.

## Build FLO

- [Architecture](engineering/architecture.md) covers package responsibilities and dependency rules.
- [Compiler](engineering/compiler.md) covers validation, diagnostics and analysis.
- [Rendering](engineering/rendering.md) covers diagram contracts and layout.
- [Interchange](engineering/interchange.md) covers data exchanged with other tools.

See [contributing](../CONTRIBUTING.md) for checks and [issues](../.roadmap/issues/) for delivery work.

<details>
<summary>Implementation decisions and design notes</summary>

**Architecture decisions**

- [Rust compiler with a Python API](engineering/adr/rust_compiler.md)
- [Staged compilation and shared semantic values](engineering/adr/semantic_representation.md)

- [Simplified Package Architecture And PM4Py Boundary](engineering/adr/simplified_package_architecture.md)
- [Observed Events, Discovery, And Conformance](engineering/adr/observed_event_mining.md)
- [Quantity Validation And Units](engineering/adr/quantity_validation_and_units.md)
- [Render Stack Direction](engineering/adr/render_stack_elk_svg_typst.md)
- [FLO-owned layout finalization and SVG consumption](engineering/adr/render_layout_finalization.md)
- [Render Geometry And Overflow](engineering/adr/render_geometry_overflow.md)

**Design notes**

- [Renderer Architecture Boundaries](engineering/design/boundaries.md)
- [Render Platform Target Architecture](engineering/design/render_platform_target_architecture.md)
- [Publication Model](engineering/design/publication_model.md)
- [Layout To Canvas Boundary Contract (ELK/SVG)](engineering/design/layout_canvas_boundary_contract.md)
- [Spaghetti Renderer Design](engineering/design/spaghetti.md)
- [SPPM Renderer Design](engineering/design/sppm.md)
- [SPPM Publication and Feature Completeness Design](engineering/design/sppm_layout_enhancement.md)
- [Swimlane Renderer Design](engineering/design/swimlane.md)
- [Value Stream Renderer Design](engineering/design/value_stream.md)

**Superseded decisions**

- [Package Dependency Direction](engineering/adr/package_dependency_direction.md)
- [Pydantic Source And Render Inputs](engineering/adr/pydantic_source_and_render_inputs.md)
- [Canonical IR Metadata And Subprocess Hierarchy](engineering/adr/canonical_ir_metadata_and_subprocess_hierarchy.md)

</details>

## Investigate the design

The [BPM paper outline](research/bpm_paper.md), [formal semantics](research/formal_semantics.md) and [workflow patterns](research/workflow_patterns.md) describe research questions, counterexamples and evidence.
