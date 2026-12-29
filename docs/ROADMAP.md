# FLO Roadmap To 1.0

This roadmap describes FLO's intended path from the current pre-1.0 releases to a stable 1.0 release.
It is criteria-first rather than date-driven.
The roadmap is a public planning document and does not override FLO's policy, specifications, or schema contracts.
Normative scope, lifecycle, acceptance criteria, and unresolved product
decisions are tracked in `docs/requirements/`.

## Architecture Integrity Gate For Every Release

Under TR-118 and the [release architecture integrity policy](policy/release_architecture_integrity.md),
every release, including patches, must leave a verified baseline whose effective
accepted architecture, implementation, documentation, and boundaries agree.
Unresolved architectural violations block release. The accepted baseline and
its immutable revision, checks, decisions, and artifact identities become the
starting point for the next release cycle.

The current White Belt candidate has completed R1–R4 and closed AF-001–003.
The [acceptance record](design/white_belt/white_belt_candidate_acceptance.md) retains the
repository-wide review, immutable revisions, clean Linux/macOS installed-wheel
and browser results, and artifact hashes. The eventual tagged release must pass
the same policy and record its final distribution identities.

## MVP Boundary

FLO 0.4 is the minimum viable product milestone. FLO 1.0 is the later stability
and compatibility milestone; the terms are not interchangeable.

The 0.4 MVP is cumulative across the 0.2 through 0.4 release path. It includes:

- an end-user installation path that does not require a repository checkout or
  development-environment setup
- scaffolded first-model creation with maintained templates and assisted,
  explicit stable IDs
- source-aware human and machine-readable diagnostics with actionable repair
  guidance
- a useful zero-configuration render path with visible degradation warnings
- the process-modeling language, canonical IR, validation, and canonical JSON
  workflow
- a supported public Python integration baseline for downstream tools such as
  `lss4py`
- a maintained direct-SVG SPPM surface, with swimlane and spaghetti retained
  for Yellow Belt material and value stream retained for Green Belt material
- static analysis for timing, handoffs, rework, path length, and step classification
- a concise onboarding path and maintained reference documentation

MVP acceptance includes an observed first-run journey: a representative
process-improvement professional can install FLO, create a valid three-to-five
step process, validate it, render a readable SVG, and export canonical JSON in
about ten minutes using only the maintained onboarding path.

If release capacity creates a tradeoff, this complete authoring journey takes
precedence over telemetry work. Process telemetry is therefore deferred to a
later ratified belt or 1.0 workflow rather than becoming a partial 0.4 MVP
surface.

The 0.4 MVP does not require process-telemetry import, alignment, or analysis;
those operational workflows belong to later belt or 1.0 scope. It also does not
require multi-page publication, Yellow Belt swimlane or spaghetti acceptance,
Green Belt value-stream-map acceptance, the 1.0 language and CLI freeze, or the
1.0 packaging and support guarantees.

## Belt-Aligned Delivery Sequence

The modern process-improvement book is an immediate customer of both the FLO
language and the renderer. Pre-1.0 releases therefore unlock the book in belt
order:

- 0.4 unlocks White Belt and targets the September 15, 2026 book deadline.
- 0.5 unlocks Yellow Belt.
- 0.6 unlocks Green Belt.
- 0.7 unlocks Black Belt.
- 0.8 unlocks Master Black Belt.

Each belt release includes only the language semantics, validation, exchange,
and rendering capabilities needed by that belt's accepted specification.
Later-belt presentation features do not block an earlier release. Semantic and
validation work that prevents the compiler from accepting or emitting nonsense
may move earlier regardless of the belt where the affected concept is taught.

Completed work keeps its actual implementation milestone even when it arrived
ahead of the belt that will first depend on it. Early implementation does not
make later-belt acceptance a prerequisite for an earlier release. Black Belt and
Master Black Belt scope remains provisional until their book and language
specifications are accepted.

## 1.0 Outcome

FLO 1.0 will provide a stable process-modeling language, canonical IR, CLI contract, renderer surface, and telemetry-alignment workflow.
The supported runtime baseline for 1.0 is Python 3.14.

At 1.0, the following public contracts are stable:

- FLO source syntax and documented language semantics.
- Canonical IR and its serialized schema.
- CLI commands, exit codes, diagnostics, and machine-readable exports.
- The supported Python integration API and deterministic `.flo` source writer.
- Semantic source round-tripping, comment-preserving formatting, extension
  namespaces, and version-migration behavior.
- Direct SVG and JSON artifact reproducibility on the supported CI platform.
- Telemetry event schema and model-to-trace alignment workflow.
- The stable SPPM renderer contract.

For direct FLO outputs, the same canonical input, options, renderer version, and supported platform must produce byte-stable SVG and JSON artifacts.
Determinism is verified with release-blocking regression tests.

## Book-aligned implementation checkpoint

The 2026-10-29 breaking refactor implements first-class measurement profiles,
explicit presentation/analytical selectors, structured handoff/rework, canonical
entities and strict source/exchange contracts. The
[acceptance record](design/history/book_aligned_contract_refactoring_plan.md) records
verification. This is local implementation evidence, not a release publication
or a change to the belt ownership below. Rich detailed-publication projections,
source writing and broader observed-event/frequency work remain future scope.

## Renderer Tiers

FLO may describe renderer maturity using `experimental`, `maintained`, and `stable` tiers before 1.0.
SPPM is the only renderer intended to reach the `stable` tier.
Swimlane and spaghetti remain maintained Yellow Belt material, and value stream
remains maintained Green Belt material.

A stable renderer provides:

- Documented input, option, artifact, and compatibility contracts.
- Deterministic artifact coverage for representative conformance and reference models.
- Release-blocking regression tests for supported behavior.
- Actionable diagnostics for incomplete or degraded output.
- Visual invariants for supported corpus artifacts, including no incoherent overlaps, clipped labels, missing edge endpoints, or broken routing.

SPPM must be stable by 1.0.
Flowchart direct SVG rendering is removed in 0.2.0.

## Compatibility And Deprecation

Pre-1.0 releases may change public behavior, but each change must have a documented migration path.
Public deprecations normally remain available for at least one complete minor release before removal.
Security or correctness fixes may use an accelerated removal path with explicit release notes.

The 1.0 release removes scheduled deprecated behavior, legacy aliases, and compatibility paths that do not belong in the stable public surface.
New compatibility shims are not introduced during the 0.9 release-hardening cycle unless required to fix a release-blocking defect.

## Telemetry And Privacy

Telemetry alignment is a 1.0 prerequisite.
Telemetry input is treated as potentially sensitive data.

Process-event telemetry is an opt-in external dataset that remains separate
from canonical IR and from FLO's OpenTelemetry-based runtime observability.
The Core Model/IR maintainer owns the event contract. The Security & Privacy
maintainer owns telemetry privacy policy, with the release maintainer
accountable until that role is separately staffed.

Before 1.0, FLO will document:

- The trusted-input boundary for trace and event data.
- The minimum event schema and field meanings.
- Identity, timestamp, lifecycle, and correlation semantics.
- Field-minimization and redaction guidance for sensitive data.
- Local-first processing, explicit persistence destinations, and no default
  network egress.

## Release Glide Path

### 0.2: Renderer Consolidation

- Remove the deprecated flowchart rendering surface. Complete on the 0.2 line.
- Complete shared SVG and renderer-platform primitives.
- Publish renderer tier definitions and capability expectations.
- Establish swimlane as a maintained renderer.
- Define direct SVG determinism and golden-artifact regression strategy.

0.2 closeout claims are checked against the normative registers:

- `TR-038` [0.2; Implemented]: Flowchart removal is complete.
- `UR-026` [0.2; Implemented]: Current guidance directs users to maintained renderers.
- `UR-035` [0.2; Implemented]: Standalone SPPM SVG publication context is complete.
- `TR-090` [0.2; Implemented]: Release views derive from the normative registers and roadmap claims are checked in CI.

### 0.3: Static Analytics Foundation

- [Implemented] Promote typed item, resource, location, and subprocess-membership contracts
  out of generic in-memory metadata into explicit canonical IR fields without
  changing their accepted source or serialized names.
- [Implemented] Deliver canonical IR analysis for handoffs, rework, path length,
  and step classification.
- [Implemented] Add a stable model-inspection and readiness report covering composition,
  entities, paths, named views, and missing data for requested analyses or
  diagrams.
- [Implemented] Produce analysis-oriented diagnostics and reports.
- [Implemented] Stabilize the analysis output schema and representative fixture
  corpus.
- [Implemented] Deliver unit-aware static timing analysis for cycle, queue-wait, setup or
  changeover, and modeled path lead time without guessing through incomplete,
  cyclic, or parallel flow.
- [Implemented] Add one central, extensible theme registry for maintained SVG diagrams;
  resolve deterministic publication background, typography family/scale, and
  semantic visual roles through the shared render-intent precedence; and
  protect built-in and configured themes with representative goldens.
- [Implemented] Deliver the maintained `value_stream` SVG renderer using the shared analysis
  primitives.
- [Implemented] Represent material and information flow distinctly, and diagnose partial
  data without implying that an absent flow surface exists.
- [Implemented] Implement default partial spaghetti rendering with deterministic warnings
  and partial-map notices, while retaining strict failure on request.
- [Implemented] Add capability-matrix support, deterministic fixtures, renderer tests, and
  user documentation as one release change.
- [Implemented] Deliver the White Belt book's compact wash-and-fold SVG as a dedicated
  deterministic SPPM corpus case using the maintained explicit-queue model;
  reject broken row-boundary routing and protect the book-consumed artifact
  from hand edits or baseline drift.

### 0.4: Completed Increments

- [Implemented] Preserve omitted queue-wait timing as absent and render an
  explicitly measured zero queue wait as `W/T: 0 min` in maintained SPPM output.
- [Implemented] Preserve omitted timing categories as absent through static
  timing analysis, inspection JSON, and SPPM publication totals rather than
  supplying an implicit zero.
- [Implemented] Provide a maintained scaffold command with linear-flow,
  decision, handoff, rework, and value-stream templates; explicit stable IDs;
  template listing; target preview; and explicit overwrite acknowledgement.
- [Implemented] Add typed source diagnostics for parser, compiler, and
  validator failures, with stable codes, source excerpts, field paths, targeted
  repair suggestions where available, composition include chains, and `flo
  validate --format json` output generated from the same record as
  human-readable diagnostics.
- [Implemented] Document the isolated `uv tool install flo-lang` first-run path
  and rehearse scaffold, validation, default SVG render, and canonical JSON
  export in an isolated temporary workspace.
- [Implemented] Expose the lightweight `flo` Python facade with exception-free
  typed results for parse, compile, validate, inspect, and export operations.
- [Implemented] Resolve direct-SVG geometry requests with inspectable natural,
  requested, and final bounds; fail overflowing exact requests by default and
  support explicit canvas expansion without rescaling or clipping diagram
  coordinates.
- [Implemented] Support explicit direct-SVG scale-down-to-fit with uniform
  aspect preservation; scaling never enlarges a smaller natural diagram.
- [Implemented] Emit page-aware SPPM Typst source with deterministic sibling SVG
  figures, semantic-order pagination for linear flows, page-and-step continuation
  references, and explicit warning-or-error behavior when non-linear
  continuation would be ambiguous.

- [Implemented] Complete scalar timing-state preservation across validation,
  static analysis, canonical exchange, and SPPM: reject invalid/non-finite
  durations, preserve omissions and integer/floating-point zeros, normalize
  wait units, and report unavailable lead time with diagnostics. End-to-end
  fixtures originally covered scalar states; the book-aligned refactor now
  preserves the same distinctions in profiles.

- [Implemented] Audit the White Belt semantic pipeline across source shape,
  graph and relation validation, timing placement, schema validation, public
  API operations, and canonical exchange. Close silent-discard and unresolved
  reference gaps; require schema checks for API validation and inspection.
  See [audit evidence](design/white_belt/white_belt_semantic_audit.md). Renderer promotion
  and installed-consumer acceptance remain separate release work.

- [Implemented] Add final-SVG geometry acceptance independent of the layout
  model, repair correction routing and annotation collisions, and eliminate
  render-warning allowances from the 13-case release corpus. Build goldens from
  validated canonical IR through public geometry preparation and resolution;
  assert book SVG parity with the CLI.
- [Implemented] Verify equivalent px/in/cm/mm sizing, repeatable output, unreadable
  fit failure, and explicit expansion through the CLI. Extend the installed-wheel
  journey to inspection, public API isolation, and equivalent physical dimensions.
- [Implemented] Preserve declared work-card value classes as visible text in all
  density modes, and use neutral monochrome SPPM colors. Theme contrast and
  shape/label/dotted-path checks protect non-color meaning.
- [Implemented] Publish the single-page SPPM capability boundary and compatibility
  expectations; single-page stable promotion is recorded with clean candidate evidence.

### 0.4: Remaining White Belt Delivery

- [Implemented] R1–R4 architecture remediation and candidate acceptance; all three
  findings closed and executable responsibility/import/stage gates retained.
- [Implemented] Stable single-page SPPM promotion, browser glyph/scale/clipping
  measurements, clean Linux/macOS installed-wheel journeys, and book/SVG consumer
  acceptance. See the [acceptance record](design/white_belt/white_belt_candidate_acceptance.md).
- Select the next release version, verify its final concrete distribution under
  the same architecture/platform gates, record its immutable tag and hashes,
  and publish after review. No new release has been tagged or published.

The 0.4 gate explicitly excludes multi-page publication, automatic child maps,
Yellow Belt swimlane and spaghetti acceptance, and Green Belt value-stream-map
acceptance.

#### Pydantic input validation

Take selective Pydantic adoption first, starting with configuration validation,
then trial Pint in movement analysis before designing source quantity models.
Consistent diagnostic delivery is also implemented below. This is implementation work
within the existing contracts; it does not add a release gate. Sprint dates and
a patch-release number have not been assigned.

- [Implemented] Consolidate CLI and effective configuration validation in one
  Pydantic model; remove the separate configuration-model layer, duplicate
  numeric validators, and procedural flattening functions while
  preserving configuration precedence, supported aliases, intentional
  normalization, and actionable CLI diagnostics.
- [Implemented] Verify valid configuration and malformed nested values through focused
  regression checks, including strict numeric/boolean handling and compatibility
  with existing render-option resolution. Configuration errors use the current
  CLI usage-error boundary and operation diagnostic delivery.
- [Implemented] Trial Pint conversion in the shared movement location index,
  including mixed-unit distance and SVG equivalence checks while retaining
  homogeneous-map scale and authored canonical values.
- [Implemented] Assess process source models as the next adoption slice, documenting how
  to replace handwritten shape checks while preserving source-aware errors and
  the published JSON Schema contract. Keep internal geometry, layout, and
  analysis dataclasses and explicit graph/domain validators. See the
  [quantity validation and units decision](design/adr/quantity_validation_and_units.md).
- [Implemented] Replace source structural checks with Pydantic models through
  nested subprocess compilation, preserving authored data, diagnostic codes,
  and canonical schema output. Remove superseded resolver/assembly guards.
- [Implemented] Complete shared render-input validation and normalization for
  application and renderer mappings. Derive model fields and defaults from
  `RenderOptions` and remove the repetitive per-option parsers. See the
  [source and render input decision](design/adr/pydantic_source_and_render_inputs.md).

Configuration consolidation, the spatial Pint trial, source shape models, and
shared render-input validation are implemented. Duration conversion now uses
the shared Pint registry with explicit minute aliases and unchanged exchange,
diagnostics, and presentation policies. Measured resource canonical pairs now use
the shared registry to enforce same-dimension equivalent amounts with relative
tolerance `1e-9` and zero absolute tolerance. Source syntax, authored values, and
count semantics remain unchanged; inconsistent canonical pairs are intentionally
rejected. Graph and domain validators remain explicit.

#### Consistent diagnostic delivery: implemented

Consistent command, Python API, and render-artifact warning/error delivery under
`UR-086` and `TR-117` is implemented. One operation report preserves producer
context, orders and deduplicates findings, and exposes JSON diagnostics on stderr
without contaminating payload stdout. Missing applicable timing produces one
nonfatal aggregated warning; measured zero remains valid and warning-only
results remain successful. Existing fatal exit codes and geometry strictness
are preserved. The [diagnostic delivery plan](design/diagnostic_delivery_plan.md)
records compatibility decisions and local verification. Duration conversion is
integrated through the shared Pint boundary, as is measured resource canonical
equivalence. No release has been assigned or published.

#### Semantic integrity follow-up: implemented

Close the reproduced post-migration source and analysis gaps before installed
distribution acceptance: partial-fragment validation before composition,
additive canonical/legacy collection merging with originating-file diagnostics,
strict child ownership, and rejection of malformed legacy collections.
Waiting evidence now enforces shared-ID equivalence and additive reference sums;
deduplication is path-local, uncovered projections warn rather than claim
complete elapsed time, and explicit holds participate in timing coverage.
Value-stream maps preserve grouped items and authored canonical waiting.
These are semantic corrections, not new FLO syntax; measured zero and
warning-only success remain unchanged. Parallel elapsed-time semantics remain
deferred. See [core language](specs/core_language.md) and
[static analysis](specs/static_analysis.md) for the accepted contracts.

### 0.5.x: Yellow Belt Delivery

The [book's Yellow Belt workflow contract](design/yellow_belt_workflow_contract.md)
snapshot defines the learner artifacts and shared Riverside acceptance checks.
The book's current full sequence numbers the former Chapters 22 and 24 as
Chapters 24 and 26.
FLO's [Riverside request-review example](../examples/reference/riverside/README.md)
provides reusable modeling and diagnostic examples. The course deliverables below
use the Riverside referral case and its staged records.

**Yellow Belt requires analytical continuity under refinement** (UR-087,
TR-120). Before closing 0.5.x, pass all four joint checks below, including
case-level comparison and the Riverside installed-package rerun. Retain the
standalone review bundle, detailed measurement views and existing book and
architecture gates. A design decision alone cannot satisfy this requirement.

#### 0.5.3: Language decision milestone

Follow the [0.5.3 sprint plan](design/language/language_decision_053.md) (TR-119).
Budget 4–6 FLO engineering days for the decision. Keep the Chapter 24
starter on supported syntax while testing the alternatives.

- [ ] Freeze the flat Wash & Fold control and map the book identities.
- [ ] Compare a named group and a referenced process against today's
  work-bearing subprocess. Exercise both exits, nesting and invalid entry.
- [ ] Probe timing overlap, missing detail, changed classification and
  order/load boundaries. Retain the examples and actual results.
- [ ] Walk the authoring choices with the book reviewer and test transfer
  to Riverside. Identify changes to teaching, exchange and compatibility.
- [ ] Select the design, record the ADR disposition and assign follow-up
  work. An unresolved representation blocks 0.5.3. Renderer implementation
  and full cross-package verification are outside this decision sprint.

#### Remaining 0.5.x delivery sequence

1. Implement the selected refinement semantics with specification, schema,
   diagnostics, migration and conformance examples. Preserve the flat control.
2. Verify grouped exchange, evidence coverage and analytics with lss4py.
   Run the visual scope review once the semantics are known, before Chapter 32.
3. Complete book publication, revised-model and capstone evidence. Verify
   the release package pair, shared checks and architecture gate before close.

#### Riverside and publication work across 0.5.x

Start the Chapter 24 model and Chapter 26 Box 3 preparation alongside the
language sprint. The cross-team estimates below span the milestone and
exclude curriculum review, staged data preparation and release scheduling.
Confirm course, book and lss4py availability separately.

Confirm the course inputs at sprint kickoff. The learner run needs the pinned
initial archive. The later exercises need the structured observation packet,
layout and routes where applicable, and the capstone case brief and inputs.
Track those dependencies with the course team alongside the runnable artifacts.

##### Shared process-map nodes

The shared node work is complete. Use it as the baseline for visual review.

- [x] **Consolidate SPPM node measurement and drawing.** Resolve node content,
  line breaks, dimensions, text positions, and the shape outline before layout.
  Pass that definition through to SVG emission. All 13 SPPM cases must match
  the existing SVG and layout goldens byte for byte.
- [x] **Use the same node definition in swimlane.** Preserve the swimlane
  placement of process order and responsibility on separate axes. Use
  the shared node dimensions and text positions and attach connectors to the
  shared shape outlines after placement.
- [x] **Review the updated swimlane SVGs.** Render AP17 as SPPM and in both
  swimlane orientations at comparable theme and scale. Check decision
  proportions, task label alignment, handoffs, and the rework loop. Use the
  SPPM showcase fixture to check queues and the cookie process to check
  subprocesses. Approve the candidate swimlane goldens after visual review.

**Riverside Box 3 milestone — 6–11 person-days across teams**

- [ ] **Chapter 24 model and repair exercise — FLO and course, 2–3 days.**
  Deliver a versioned referral current-state `.flo` model, a partial learner
  starter, and a repair exercise with actionable, source-located diagnostics.
  Verify the roles, handoffs, decision branches, parallel work, and clarification
  loop against a known referral history. Produce a readable single-page print
  SPPM SVG and canonical JSON with a stable administrative-completion step ID.
- [ ] **Chapter 23 responsibility view — FLO and course.** Verify a swimlane
  SVG from the same Riverside intake source in the released learner environment.
  Check the declared lane names, the document-request handoff, the expected
  AP17 response, and the return to central intake review at the intended print
  size. Use the swimlane to discuss ownership and the SPPM for Chapter 24.
- [ ] **Chapter 26 observation table and A3 handoff — course, FLO, and lss4py,
  2–4 days.** Deliver a runnable marimo notebook using the staged initial
  Riverside extract. Use Polars to preserve one row per referral, the first
  recorded administrative completion's event ID, and the explicit mapping
  from `admin_complete` to the FLO step. State the start and end definitions,
  eligibility, cutoff, units, and exclusions. Report eligible, recorded-complete,
  and unresolved counts and verify `RV2-0002006` at two calendar days. Link the
  lss4py summary, companion observation table, portable projection, and SPPM
  SVG from Box 3. Keep observed elapsed intervals separate from modeled timing.
- [ ] **Compatible released dependency set — FLO, lss4py, and course, 1–2 days.**
  Record and lock one learner package set. Verify that FLO accepts display-only
  timing profiles without an invalid-duration warning, and that lss4py accepts
  the actual FLO producer version and round-trips the referral model's step IDs
  and rework metadata. Use the display-only timing fix already on `master` as
  the FLO patch baseline and coordinate adapter support for the patch version.
  Record the released summary API and its percentile convention if used.
- [ ] **Riverside Yellow Belt smoke test (YBW-01–05) — course and FLO,
  1–2 days.** Provide one entry point in the student repo. Document the Python
  prerequisites, prepare the pinned learner archive in a clean environment,
  and run the checks offline. Validate and repair the model, regenerate
  swimlane and single-page SPPM SVGs, and verify the export and portable
  projection retain the `admin_complete` → `administrative_completion`
  mapping and rework edge. Rerun Box 3, confirm one row per referral, and
  reproduce the three AP17 cases at zero days, six days, and unresolved
  at cutoff. Record the input release, commands and package versions,
  artifact paths, expected outputs, acceptance owner, and verification date.
  This is the first Yellow Belt smoke-test release gate.

**Later course artifacts — 3–6 person-days across teams**

- [ ] **Chapter 32 current/proposed comparison — course and FLO.** Deliver a
  separately revisioned proposed `.flo` model and comparable SVGs for the A3.
  Preserve IDs for corresponding steps, label proposed assumptions, and retain
  the observed baseline and evidence references. Use the course observation
  packet for any measured touch time or process-cycle efficiency and use
  supplied coordinates and route observations for any spaghetti exercise.
- [ ] **Chapter 36 regeneration and Chapter 37 capstone — course and FLO.**
  Deliver a script that rebuilds the Riverside model and evidence artifacts
  from pinned inputs, preserving source and step IDs, definitions, exclusions,
  and expected results. Once the course defines the inventory/ordering case,
  deliver and rehearse its FLO starter, validation, SPPM SVG, and JSON handoff.

**Yellow Belt smoke-test extensions**

Add these checks to the same student-repo entry point as the course reviews
the fixtures and their expected outputs. Learner interpretation and judgment
are assessed through the chapter exercises and A3.

- [ ] **Quality tools, probability, and inference (YBW-06–08) — course and
  lss4py.** Generate one representative quality chart from checked inputs,
  reproduce the exact Lady Tasting Tea enumeration result, and verify the
  effect estimate and interval against a reviewed study fixture.
- [ ] **Countermeasures, reproducibility, and capstone (YBW-09–10) — course and
  FLO.** Reproduce one pilot calculation and rerun the current/proposed artifact
  build, verifying model revisions, proposed-state labels, and evidence links.
  Run a minimal capstone example once the case inputs and expected outputs
  are reviewed.

#### Visual scope review and publication acceptance

- [ ] **Decide the additional Yellow Belt visual scope.** Reserve one review
  day after the language decision. Use the [print and overflow trials](design/language/language_decision_053.md#renderer-review-after-the-language-decision)
  to compare overview, child and inline detail, long maps and branching
  returns. Record whether any required book exercise needs a new visual
  capability and estimate the smallest fix before committing more work.
- [ ] **Keep existing priorities.** Standalone subprocess views remain a
  Yellow Belt Should (UR-034). Named pages, orientation and margins remain
  required under TR-095. Preserve readable single-page output and safe
  overflow behavior. Full pagination, child-map publication and cross-page
  references remain Green Belt work unless a scope change is approved.

- [ ] **Swimlane graphical improvements.** After the
  [shared process-map node work](#shared-process-map-nodes), use the Chapter 23 Riverside SVG
  as the acceptance fixture. Keep authored lane names visible, size and wrap
  work labels within their shapes, and keep decision and return labels clear
  of the canvas edge. Review the direction of the two cross-lane handoffs,
  the distinction between forward and rework routes in monochrome, and the
  readability of the final SVG at its intended print size. The AP17
  left-to-right and print goldens check for SVG drift. Verify repeatable output
  with the released learner package.
- [ ] **Spatial source and renderer acceptance.** Verify authored locations
  and optional geometry through source validation, canonical IR, JSON, and the
  Python API. Check printed swimlane output and material, people, aggregate,
  and worker-level spaghetti views. The cookie kitchen goldens cover material
  and worker-level people routes separately and together. Verify deterministic
  partial output and strict rejection when required coordinates are missing.
- [ ] **Deterministic multi-view review bundle.** `flo bundle` writes selected
  standalone views, canonical JSON, the detailed measurement report, and a
  manifest with model identity, provenance, and structured warnings. The
  installed release still needs its repeatability check.
- [ ] **Measurement publication.** Verify the existing measurement profiles
  through compact diagram labels, canonical JSON, and the printable HTML report
  available through `flo export --export measurements`. The report preserves
  basis, statistics and units, sample context, evidence references, and
  missingness. Release acceptance covers observed, simulated, and estimated
  profiles, including explicit zero and display-only measurements. Telemetry and
  value-stream-map acceptance remain outside the 0.5.x release gate.

#### Yellow Belt analytical continuity acceptance

The [shared checks](design/adr/process_refinement.md#yellow-belt-continuity-checks)
are required for FLO at Yellow Belt close. Coordinate with the
[LSS4PY 0.3 plan](https://github.com/shanewilkins/lss4py/blob/master/docs/plans/v03-yellow-belt.md).
Retain evidence against the [gap analysis](design/language/language_gap_analysis.md).
Use the governed book fixture for numerical comparisons and a separate
mapping for the FLO teaching example.

- [ ] **Refine Prepare order.** Use the [book Wash & Fold model](../examples/reference/book_washnfold.flo)
  to compare grouping existing steps with referencing a separate process.
  Collapse and expand the packaging check and correction path. Verify that
  both outcomes still reach the notification queue, rework evidence survives,
  and timing distinguishes independent work from overlapping measurements.
- [ ] **YB-AC1 — Flat control.** Supply the pinned Wash & Fold source and
  versioned exports for the 0.5.1 control and 0.5.2 compatibility trial.
- [ ] **YB-AC2 — Grouping.** Supply the grouped revision, stable member IDs,
  crossing transitions and views. Round-trip the projection and compare all
  39 orders with LSS4PY, including eligibility, corrections and contributions.
- [ ] **YB-AC3 — Limits and sensitivity.** Supply combined-only evidence,
  a label edit and a separate classification change. Verify the distinction
  between missing detail and measured zero, and check for double counting.
- [ ] **YB-AC4 — Teaching transfer.** Reuse the Riverside Box 3 installed-wheel
  rerun above. Record mapping, SVG, observed evidence and tested versions.
##### Further investigations beyond the bounded checks

- [ ] **Follow one order through multiple loads.** Test when loads can
  reunite and how to distinguish order-level release waits from load-level
  wash waits without assuming concurrency or adding overlapping durations.
- [ ] **Evaluate the authoring choices.** Compare reader understanding and
  compiled meaning for structured and explicit flow. Test reuse and separate
  evidence storage independently. Record examples, results and which proposals
  to adopt, revise or defer before changing the language contract.

#### 0.5 Deferred Backlog

These follow-up items are explicitly deferred from the 0.4.1 White Belt patch.
They are 0.5 backlog candidates and do not become release-blocking commitments
without promotion through the normative requirements process.

- Refine SPPM decision ports, outcome-label placement, decision proportions,
  connector clearance, and local rework-loop routing.
- Add a first-class monochrome output profile with deliberate patterns, border
  treatments, and non-color semantic distinctions.
- Add dedicated generic-branch and dispatch visualization without presenting a
  generic branch as a decision.
- Coordinate downstream book adoption of released themes, fixtures, and
  semantic migrations without coupling the FLO release to the book repository.
- Split the temporarily grandfathered validation, timing, normalization,
  diagnostics, and theme-test modules so they satisfy the standard file-length
  and cyclomatic-complexity gates without exclusions.

### 0.6: Green Belt Delivery

Build on the completed [shared process-map node work](#shared-process-map-nodes)
and the Yellow Belt visual review.

- [ ] **Multi-page SPPM publication.** Deliver Typst source and page SVGs for
  accepted linear and nonlinear fixtures. Verify stable step references,
  continuation anchors, child-map publication, deterministic warnings,
  strict-mode failures for unsupported splits, and review-bundle provenance.
  Record which graph shapes can paginate.
- [ ] **Review user-defined fields and process parameters separately.**
  Use the [reference experiment](design/ref_experiment/README.md) to ask
  which Green Belt cases need extra recorded facts and which require values
  supplied to a process definition. Defer both from Yellow Belt. Decide
  scope from worked examples before committing implementation.
- Ratify the Green Belt language and book specification before adding new
  release-blocking scope.
- Complete formal Green Belt acceptance for the maintained value-stream-map
  renderer, including explicit material and information flows and honest
  partial-data behavior.
- Add Green Belt book fixtures, documentation, and deterministic render checks
  without promoting value stream to the stable SPPM tier.
- Add reviewed value-stream and multi-page Typst goldens with their 0.6
  acceptance fixtures.
- Preserve the 0.3 value-stream implementation as early groundwork rather than
  rewriting its implementation history.

### 0.7: Black Belt Delivery

- Ratify the Black Belt book, language, and rendering specification before its
  candidate features become release gates.
- Treat measurement profiles, observed frequencies, trace import and alignment,
  conformance, process families and variants, and richer source exchange as
  provisional Black Belt candidates rather than inferred curriculum scope.
- Preserve the accepted architecture boundaries for those candidates so later
  work cannot mutate canonical designed-process truth or leak analytical
  methodology into the core compiler.
- Schedule the formal language, IR, public API, and CLI freeze after Black Belt
  and Master Black Belt semantics are known.

### 0.8: Master Black Belt Delivery

- Ratify the Master Black Belt book, language, and rendering specification
  before its candidate features become release gates.
- Treat object-centric event import, process discovery, advanced conformance,
  and process-mining reproducibility as provisional Master Black Belt
  candidates rather than assumed curriculum requirements.
- Retain ecosystem and operational hardening work that is independently needed
  for 1.0, including installed-distribution smoke tests, source-authoring schema,
  migration tooling, dependency and security automation, reproducibility, and
  support policy.
- Do not let provisional advanced-analysis work weaken or bypass canonical IR
  validation.

### 0.9: Release Candidate Hardening

- Freeze features.
- Accept only bug fixes, determinism corrections, documentation, test hardening, dependency or security remediation, release packaging, and previously announced deprecation removals.
- Resolve release-blocking test gaps, rendering defects, migration gaps, and documentation gaps.
- Publish the 1.0 migration guide and release-candidate checklist.
- Repeat the first-run journey on fresh supported machines and resolve
  release-blocking installation, diagnostic, documentation, or default-render
  usability failures.

### 1.0: Final Polish And Stable Launch

- Remove all behavior scheduled for deprecation before 1.0.
- Finalize language, IR, CLI, renderer, telemetry, and support-policy compatibility guarantees.
- Complete conformance, deterministic artifact, visual-invariant, fuzz or property, package-install, security, and release checks.
- Publish stable support, upgrade, and release policies.
- Publish compatibility guarantees for the public Python API, `.flo` writer,
  source formatter, extension namespaces, structured diagnostics, and source
  migration workflow.

## 1.0 Release Gates

FLO does not release 1.0 until all of the following are true:

- The language, IR schema, CLI error contract, and telemetry schema are documented and covered by conformance tests.
- The public Python API, structured diagnostics, deterministic `.flo` writer,
  semantic round trip, comment-preserving formatter, extension namespaces, and
  migration workflow are documented and covered by conformance tests.
- SPPM meets the stable renderer-tier criteria.
- Direct SVG and JSON outputs are byte-stable on the supported CI platform for the release corpus.
- The supported Python 3.14 installation path passes wheel and source-distribution smoke tests.
- Static analysis, test, coverage, determinism, artifact, fuzz or property, and security gates pass without unresolved release-blocking exceptions.
- Deprecated public behavior and legacy compatibility cruft scheduled for removal are gone.
- Governance, contribution, security-reporting, support, and release documentation are published and current.
- A fresh representative user can complete the maintained install, create,
  validate, render, and exchange journey without repository knowledge.

## What Is Not A 1.0 Goal

This roadmap does not require FLO to become a workflow execution engine, scheduler, orchestrator, or simulation platform.
It does not require BPMN import, BPMN export, or BPMN round-trip compatibility.
Future functionality must not weaken the stable language and artifact contracts established by 1.0.

## Committed Post-1.0 Direction

The first BPMN bridge is a one-way importer for a documented subset. It
preserves usable source IDs, emits `.flo` through the public writer, and
produces a human- and machine-readable fidelity report that distinguishes
mapped, approximated, ignored, and unsupported constructs. It does not add BPMN
export, promise round-trip fidelity, silently guess unsupported semantics, or
expand core FLO merely to reproduce BPMN's worldview.

Post-1.0 authoring work may also add cross-file rename/refactoring support and a
full language server after the source schema and public API have proven stable.

Item-level commitments and their exact target releases are normative in
`docs/requirements/`; this document describes milestone themes and gates rather
than duplicating the full register.
