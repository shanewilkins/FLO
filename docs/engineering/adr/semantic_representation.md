# Staged compilation and shared semantic values

Status: accepted

## Decision

Use explicit, independently testable passes in the [Rust compiler](rust_compiler.md).
The released adapter flattens steps into nodes and edges early.
That loses the natural distinction between one reusable definition and two uses with different bindings.
Preserve a compositional model throughout checking, then derive graphs for consumers that need them.

## Reading and checking

Evaluate a low-level YAML event reader, starting with yaml-rust2, against the [specified input rules](../../language_specification.md#1-input-and-compatibility).
Check prohibited features and duplicate keys before constructing mappings.
Implement the restricted scalar interpretation explicitly.
Require source locations through all passes and test the feasibility of retaining comments and spelling for migration and editor tooling.
A fully lossless syntax tree adds memory and implementation costs.

Use Rust types and explicit checks so the compiler controls diagnostic precedence.
Reserve Pydantic for Python-specific external boundaries.
Keep source syntax independent of the semantic types so programmatic construction can use the same checks without a YAML round trip.

## Representation

Store immutable definitions once and refer to them by typed indices.
Keep definition, use, item and requirement identifiers distinct.
Internal indices have no public identity across compilations.
Preserve use paths, local and public bindings, named results, control structure, collection policies, requirements and evidence scope as the language expands.
Resolve occurrences on demand to avoid expanding every possible path.

Each projection must identify which observations it preserves and report unsupported distinctions.
Evaluate petgraph when a concrete algorithm warrants it.
Keep NetworkX with Python graph consumers.
Explicit projections cost additional code and tests, but allow a diagram and an analysis to use different graph structures without changing the meaning of the model.

## Quantities and exchange

Preserve exact authored quantities where rounding could affect conformance.
Evaluate decimal and scaled integer representations for range, precision and conversion behavior.
Use floating-point values deliberately for geometry and statistical computation.
Evaluate Rust unit libraries against the [existing Pint behavior](quantity_validation_and_units.md) before implementing conversions.
Keep the authored unit and value available after normalization.

Use Serde for serialization and separately defined JSON Schema contracts for public exchange.
Test explicit conversion from internal values to versioned exchange types.
Distinguish language edition, compiler release, interchange schema version and author-controlled process revision.
Validate interoperability with LSS4PY before changing published artifacts.
