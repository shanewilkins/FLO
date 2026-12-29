# Design ADRs

Status: accepted

This directory holds architecture decision records for FLO.

Each ADR should capture:

- context
- decision
- consequences

ADRs use one controlled status near the top:

- `Status: proposed`
- `Status: accepted`
- `Status: superseded`

Accepted ADRs are not rewritten to make a later direction appear original. A
new ADR supersedes the old one and links back to it.

ADRs are explanatory decision records.
Normative behavior still belongs in `docs/specs/` and governance rules belong in
`docs/policy/`.

Current ADRs:

- `book_aligned_language_conventions.md`
- `pydantic_source_and_render_inputs.md`
- `quantity_validation_and_units.md`
- `../language/language_primitive_taxonomy.md`
- `canonical_ir_metadata_and_subprocess_hierarchy.md`
- `measurement_profiles_and_evidence.md`
- `measurement_projection_and_analysis.md`
- `observed_branch_and_rework_frequency.md`
- `render_geometry_overflow.md`
- `render_stack_elk_svg_typst.md`
- `governance_v2.md`
- `process_variants.md` (proposed)
- `observed_event_mining.md`
- `package_dependency_direction.md` (superseded)
- `simplified_package_architecture.md`
- [Process refinement and composition](process_refinement.md) (proposed)
