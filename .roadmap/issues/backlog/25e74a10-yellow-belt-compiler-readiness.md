---
id: 25e74a10
title: Yellow Belt compiler readiness
priority: medium
status: open
archived: false
issue_type: task
milestone: null
labels:
- documentation-migration
remote_ids: {}
created: '2026-12-31T00:00:00+00:00'
updated: '2027-01-01T15:15:00+00:00'
depends_on: []
blocks: []
---

## Yellow Belt compiler readiness

The [Rust compiler decision](../../../docs/engineering/adr/rust_compiler.md) authorizes a private S1 trial.
The [language specification](../../../docs/language_specification.md) defines the subset in §§1–3 and 9.

## Before the first implementation change

1. **Baseline recorded.** Compare the released tag `v0.5.2` with the pre-trial documentation checkpoint `775645f`.
   Use each revision’s own lockfile.
   The checkpoint’s `uv.lock` Git blob is `72ae9f48cb7c5a19b5a5eaa38810819cd9a9830b`.
   Record trial revisions and lockfiles separately from the pinned Friday control.
2. **Fixture review complete.** Before opening the machine expectations, derive the ordered definition and atomic paths, reference positions, primary failures and related locations from the inputs and rules.
   The separate derivation matched [all 14 expectations](../../../tests/fixtures/compiler/s1/expected.json) exactly.
   This was a same-session review, not a second human sign-off.
   In particular, the later shape error outranks the earlier missing reference, and the unused self-cycle has no related edge.
3. **Boundary agreed.** Use the [private compiler operation](../../../docs/engineering/compiler.md#rewrite-pipeline) and [workspace boundaries](../../../docs/engineering/architecture.md#rewrite-target).
   Leave the public CLI, renderer and exchange schema unchanged.

## First implementation and exit test

Start with failing tests against the private operation. Run read, shape,
index, bind and cycle checks in specification order. Preserve body sharing
and distinct use paths. Derive the small test projection on demand. The
production representation need not enumerate every path through reused bodies.

The [released adapter](../../../src/flo/source/__init__.py) uses a single
mapping loader. Local probes with PyYAML 6.0.5 expose three differences.

| Probe | Existing loader | S1 expectation |
|---|---|---|
| [D](../../../tests/fixtures/compiler/s1/d.flo) | Rejects the second YAML document | Resolve both uses against the later definition |
| [Duplicate key](../../../tests/fixtures/compiler/s1/duplicate-key.flo) | Keeps the last process value | Reject at the second key and cite the first |
| `process: on` | Resolves the value as Boolean true | Keep the YAML 1.2 string identifier `on` |

Check tokens or nodes before constructing dictionaries. Retain the input
size safeguard. Exercise the accepted scalar rules with quoted and plain
values, prohibited YAML features and line endings. Pin deterministic
locations on ambiguous inputs before relying on them in editor integrations.

## Rust feasibility and S1 exit

- [x] Build the Rust library and exercise the reader probes, resource limits, shared bodies and diagnostic locations.
- [x] Run the same 14 fixtures through Rust and the private PyO3 binding, comparing results and spans with the reviewed expectations.
- [x] Build mixed wheels with maturin and test clean installs on supported Linux and macOS targets.
- [x] Demonstrate a browser path with a compiled example and a diagnostic, documenting compatibility with the existing Pyodide integration.
- [x] Measure startup, compilation time and memory on recorded inputs and environments.
- [x] Run the released CLI and contract suite unchanged.
- [x] Review distribution and developer costs before extending the Rust implementation beyond S1.

Keep the trial private.
Add generated cases, transformations that should preserve meaning and comparisons with the old compiler where meanings coincide.
S1 success alone does not establish analytical continuity.

## Trial evidence and recommendation

Proceed with Rust for the next private increment.
The core and compiler have no Python runtime dependency.
The cost is a native toolchain, per-platform wheel builds and a separate browser adapter.
Keep the released distribution unchanged until those paths have ongoing coverage.

- Rust tests, clean CPython 3.14 wheel installs on macOS arm64 and Linux aarch64, and headless Chromium each matched all 14 cases.
- Both wheels passed the two D mutations.
  Rust also exercised diagnostic ordering, nested references, Unicode, CRLF, closed shapes, disallowed YAML features and resource limits.
- A 41-definition chain with two uses per level compiled without materializing the 2^40 atomic paths.
  The separate test projection refused expansion at its path budget.
- The existing Python suite passed 2,701 tests with seven warnings.
  No released command or API selects this compiler.

The trial uses saphyr-parser 0.0.6 for start and exclusive end markers.
The evaluated yaml-rust2 0.13.2 event interface supplies one marker.
The reader adjusts zero-based columns and interprets core scalars before shape checks.
Before public use, broaden YAML conformance tests, particularly duplicate non-string keys and malformed input ranges.
The trial preserves positions, not comments or lossless source text.
Its 128-container cap and one-million-byte projection budget are private safeguards, separate from the existing one-million-byte input limit.

The WebAssembly module runs directly in a browser.
The JavaScript host acquires its memory view after allocating the input buffer because allocation can detach the previous view.
A Pyodide host could call the same JavaScript adapter.
Loading the native CPython wheel into Pyodide, integrating the renderer and Linux x86-64 distribution remain unverified.

### Measurements

The isolated macOS Python 3.14.7 process took a median 14.1 ms for an empty invocation and 19.8 ms including import and one compilation over 21 fresh processes.
For 11 batches of 1,000 calls, median time per call on A and the shared body was 2.34 and 7.72 microseconds on macOS and 1.35 and 8.47 microseconds on Linux Python 3.14.11.
Peak process RSS was approximately 18.5 MiB and 18.3 MiB respectively, including Python.
These small fixture measurements exclude JSON projection from the timed loop and establish no speedup over the released compiler.

### Reproduction

Run from the repository root using Cargo.lock and an isolated Python 3.14 environment.
The private wheel uses its own package name to avoid shadowing the released API.

```sh
cargo test --locked
cargo clippy --workspace --all-targets --locked -- -D warnings
uv venv --python 3.14 .tmp/s1-check
uvx maturin build --locked --release -m crates/flo-python/Cargo.toml -i .tmp/s1-check/bin/python
uv pip install --python .tmp/s1-check/bin/python --find-links target/wheels --no-index flo-s1-trial
.tmp/s1-check/bin/python -I crates/flo-python/check_wheel.py
rustup target add wasm32-unknown-unknown
cargo build --locked --release -p flo-compiler --target wasm32-unknown-unknown
.tmp/s1-check/bin/python crates/flo-compiler/browser_probe.py
```

Open the generated `target/s1.html` in Chromium and verify that it reports 14 passes.

## Boundary increment

The [private boundary API](../../../docs/engineering/compiler.md#private-boundary-queries) uses a caller-supplied revision with a qualified path.
The [Rust checks](../../../crates/flo-compiler/tests/boundaries.rs) cover flat and regrouped Prepare, separate uses of Inspect, nested substitutions, item conflicts, event identity and explicit output sharing.
The private wheel checks the same three source fixtures alongside the S1 corpus.
Cross-revision evidence still requires external correspondence and independent verification of the claim.

## Structured control increment

The [private compiler](../../../docs/engineering/compiler.md#private-structured-control) now checks fixed parallel arms, decision findings, procedure results and lexical transfers.
The [control tests](../../../crates/flo-conformance/tests/control.rs) cover the required two folds and three checks, swapped results, missing handlers, incomplete routes and arm escapes.
The [Riverside case](../../../tests/fixtures/compiler/control/riverside.flo) repeats review after clarification while retaining one receipt.
The Python trial wheel exposes the static plan and a bounded trace.
Review the private grammar, diagnostic codes and result-interface changes before publishing an exchange contract.

## Collection increment

The [collection probe](../../../docs/engineering/compiler.md#private-collection-stages) supports one compiled body per stage, visit-local members, receipt checks and all-member completion.
The [Rust cases](../../../crates/flo-conformance/tests/collections.rs) exercise both laundry barriers, sequential stopping, missing versus empty rosters, member-local retries, type and scope errors, renamed outputs, shared invoices and conditional maintenance requests.
The installed macOS trial wheel covers all four fixture files.
The [visit checker](../../../docs/engineering/compiler.md#private-requirements-and-measurement) applies external scope to receipt checks and process requirements.
The [measurement tests](../../../crates/flo-conformance/tests/measurement.rs) cover the eight Friday cases, WNF-003, WNF-016, WNF-019, setup evidence, coverage and inherited rules.
The installed macOS wheel checks the Friday promise and its independent property observations.

The [private exchange trial](../../../docs/engineering/compiler.md#private-exchange-and-projections) replays source, bindings, observations and findings on import.
The [Rust comparisons](../../../crates/flo-exchange/tests/exchange.rs) distinguish barriers, priority, grouping and overlapping intervals.
The [one-way utility](../../../docs/engineering/compiler.md#private-one-way-migration) converts the released linear example and identifies the rework loop for review.
The installed wheel exercises snapshot and migration replay.

The [semantic architecture](../../../docs/engineering/architecture.md#rewrite-target) separates compilation, conformance and exchange.
[History checks](../../../crates/flo-conformance/tests/history.rs) cover typed identities, visit containment, nested passes, member separation and parallel state isolation.
Evidence outside a declared category domain produces a conflict.
The history artifact is private and independent of the source snapshot.

## Before freezing the wider representation

| Next capability | Specification work and discriminating test |
|---|---|
| Boundaries, identity and items | Private snapshot queries implemented. Define public correspondence encoding with the exchange contract and check claims before evidence reuse. |
| Control flow | Implemented for private trials. Member-scope escapes checked. Compare public result sets across revisions before release. |
| Collections | Implemented for private trials. Preserve stage policy, scoped visits and output identity in downstream projections. |
| Requirements and measurement | Private visit checks implemented. Carry evidence, clock mappings and provenance through exchange and verify the [measurement register](77a16e17-flo-measurement-repairs-and-release-checks.md) before migration. |
| Exchange, views and migration | Private replay, projections and conservative migration implemented. Validate downstream compatibility, review unsupported legacy mappings and define public schemas and diagnostics before cutover. |

## Release work on a separate schedule

- **0.5.3 decision milestone (TR-119).** Complete the [exit review](2652e34b-flo-0-5-3-language-decision-sprint.md#exit-review).
  The [refinement proposal](../../../docs/research/formal_semantics.md#process-refinement-and-composition) remains proposed.
  Record its disposition, the bounded representation, alternatives, remaining
  reader and Riverside evidence, affected consumers and renderer follow-up.
  The individual decisions do not close that milestone automatically.
- **Yellow Belt acceptance (TR-120, UR-087).** Verify supported package
  versions and mappings, grouped identities, all 39 keyed Friday orders
  and the installed Riverside walkthrough. The [flat control](../../../scripts/experiments/washnfold/washnfold_control.md)
  documents a past producer compatibility failure. Recheck against the
  intended pair before claiming compatibility. Run the normal architecture
  and release checks separately.
- **Deferred.** Distinctness assertions, a native governance language,
  richer selection policies, dynamic membership, cancellation and partial
  completion thresholds are outside the initial implementation. Neither
  research paper is a prerequisite for S1.
