# Rust compiler with a Python API

Status: accepted

## Decision

Build the first compiler subset (S1) in Rust and expose it through PyO3.
Use the [S1 trial](../../../.roadmap/issues/backlog/25e74a10-yellow-belt-compiler-readiness.md) to decide whether to extend that implementation to the full language.
The [language specification](../../language_specification.md) governs behavior regardless of the result.

The [Python package architecture](simplified_package_architecture.md) continues to govern the released implementation.
The rewrite replaces its source and semantic responsibilities incrementally.
Keep the released compiler operational until the new path passes its acceptance tests.
Cut over once, with a separate migration utility and no fallback to the old grammar.

## Why Rust

Structured composition gives us a finite set of expression kinds.
Exhaustive matching makes consumers revisit those cases when the language grows.
Distinct identifier types prevent accidental substitutions between definitions, uses and items.
A core independent of Python also gives a native CLI and browser builds a common implementation.

Staying entirely in Python would simplify contributor setup, packaging and experiments.
We have no benchmark establishing a speed problem.
Moving the whole application to Rust would disrupt the existing Python API and renderer before we have established a replacement.
The mixed approach costs us a second toolchain, a binding boundary and platform-specific wheel testing.
If the trial reveals unacceptable distribution or development costs, revisit Rust before extending S1.

## Product boundaries

Use one repository and a Cargo workspace with the [crate responsibilities](../architecture.md#rewrite-target).
Build mixed Python wheels with maturin and retain uv for Python environments and dependency management.
Keep the distribution name `flo-lang`, import name `flo` and Python 3.14 baseline.
Expose immutable compiled models and structured results through an idiomatic Python facade.
Allow repeated operations on a model without recompiling or exchanging JSON between calls.
Keep Rust storage details private.
S1 exercises a private binding before any public API change.

Deliver Python wheels first, then a native CLI, then a browser distribution.
Retain Click during transition and evaluate clap for the native CLI.
Validate browser feasibility early against the existing Pyodide integration.
Keep ELK, QuickJS-NG, SVG, mpi-theme and the Python rendering path during the compiler rewrite.
Treat renderer replacement as a separate decision.

Host applications control logging and telemetry.
Avoid mandatory structlog and OpenTelemetry dependencies in the compiler and remove base-package requirements when the remaining consumers permit it.
Keep Polars and Narwhals in downstream analytics.
Preserve the current Python development tools, including import-linter, while Python packages remain.
Use Cargo, rustfmt, Clippy and Rust tests alongside pytest.
Use proptest and Hypothesis for generated cases at their respective boundaries.
