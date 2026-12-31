---
id: 9455cc66
title: FLO Roadmap To 1.0
priority: medium
status: todo
archived: false
issue_type: task
milestone: null
labels:
- documentation-migration
remote_ids: {}
created: '2026-12-31T00:00:00+00:00'
updated: '2026-12-31T00:00:00+00:00'
depends_on: []
blocks: []
---

## FLO Roadmap To 1.0

Review the remaining acceptance criteria against the current implementation.
The original planning context below records the baseline at migration.
Adopted language rules take precedence over trial proposals.

### 0.5.x: Yellow Belt Delivery

The [book's Yellow Belt workflow contract](https://github.com/shanewilkins/modern-process-improvement/blob/master/docs/specifications/yellow_belt_workflow_contract.md)
snapshot defines the learner artifacts and shared Riverside acceptance checks.
The book's current full sequence numbers the former Chapters 22 and 24 as
Chapters 24 and 26.
FLO's [Riverside request-review example](../../../examples/reference/riverside/README.md)
provides reusable modeling and diagnostic examples. The course deliverables below
use the Riverside referral case and its staged records.

**Yellow Belt requires analytical continuity under refinement** (UR-087,
TR-120). Before closing 0.5.x, pass all four joint checks below, including
case-level comparison and the Riverside installed-package rerun. Retain the
standalone review bundle, detailed measurement views and existing book and
architecture gates. A design decision alone cannot satisfy this requirement.

#### 0.5.3: Language decision milestone

Follow the [0.5.3 sprint plan](2652e34b-flo-0-5-3-language-decision-sprint.md) (TR-119).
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
  day after the language decision. Use the [print and overflow trials](2652e34b-flo-0-5-3-language-decision-sprint.md#renderer-review-after-the-language-decision)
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

The [shared checks](../../../docs/research/formal_semantics.md#yellow-belt-continuity-checks)
are required for FLO at Yellow Belt close. Coordinate with the
[LSS4PY 0.3 plan](https://github.com/shanewilkins/lss4py/blob/master/docs/plans/v03-yellow-belt.md).
Retain evidence against the [gap analysis](523ce2aa-flo-language-gap-analysis.md).
Use the governed book fixture for numerical comparisons and a separate
mapping for the FLO teaching example.

- [ ] **Refine Prepare order.** Use the [book Wash & Fold model](../../../examples/reference/book_washnfold.flo)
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
without promotion through scope review.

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
  Use the [reference experiment](../../../scripts/experiments/ref_experiment/README.md) to ask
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
