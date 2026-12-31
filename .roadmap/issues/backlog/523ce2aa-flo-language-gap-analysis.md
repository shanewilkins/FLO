---
id: 523ce2aa
title: FLO language gap analysis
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

## FLO language gap analysis

Review the remaining acceptance criteria against the current implementation.
The original planning context below records the baseline at migration.
Adopted language rules take precedence over trial proposals.


Status: proposed

Use this with the [desiderata](../../../docs/white_paper.md) and the
[refinement proposal](../../../docs/research/formal_semantics.md#process-refinement-and-composition). This is a design assessment of
the FLO 0.5.2 and lss4py 0.2.4 checkouts, not a change to release gates.

**Recommendation.** First prove that adding a named region around existing
work preserves the evidence and results. Then tackle replacing a measured
activity with finer work. The second changes what an observation can mean.
A successful collapse/expand demo proves only the first case.

## Coverage and remaining work

Before adding UR-087, the [register](..)
listed 44 implemented, 37 committed and 5 proposed user requirements. Committed entries
can have working code. The table identifies missing capabilities or evidence
across all three groups of desiderata. It does not rescore release acceptance.

| Outcome | Existing basis | Remaining work and proof | Lead |
|---|---|---|---|
| Give one account one meaning | The [core language](../../../docs/user_guide.md#authoring-model) specifies precedence. The [corpus trial](../../../scripts/experiments/miniflo/README.md) compares exports. | The [boundary trial](../../../scripts/experiments/miniflo/boundaries.md) detects competing routes and swapped results. Define which order matters, preserve multiplicity and verify readers can repair the conflict. | FLO |
| Bound work and follow cases | Identity, owner, start/end, items, resources, locations, sequence and explicit paths (UR-001–017) | Verify a reader can distinguish the customer's completion from the shop's. Define exposed inputs, outcomes and scope for a replaceable region. Test an outside entry into its middle. | FLO + book |
| See waste and challenge claims | Waiting, setup, value class, explicit rework and handoffs, structural and timing inspection (044, 053, 073) | Show missing evidence separately from empty work. Test affected orders versus occurrences and prevent overlap across levels. Preserve useful partial answers. | FLO |
| See one process several ways | SPPM, swimlane, movement and publication tools (024–037, 046, 059, 064, 070–074, 084) | [Check reproducibility and correctness separately](../../../docs/white_paper.md#one-description-many-views). Compare shared facts against expected routes, ownership and evidence. Verify print and monochrome readability, movement and hidden detail cues at each resolution. Keep later value-stream work separate. | FLO + reviewers |
| Start small and learn one vocabulary | Quickstart, templates, validation and inspection (018–019, 049–053, 086) | Run the [uncoached journey](c83d5966-white-belt-first-run-observation.md) and [authoring trials](../../../docs/white_paper.md#how-to-test-the-authoring-experience). Check unaided transfer, repeated misconceptions and successful repair of seeded mistakes. | FLO + learners |
| Edit safely and reason locally | Stable IDs, includes, local outcomes and explicit transitions | Prove label changes preserve mappings, internal edits preserve outside references and bad references point to their source. Explicit transitions currently replace implicit flow globally. Test that interaction before adding shorthand. | FLO |
| Share and maintain work | JSON, CLI, Python API and review artifacts (020–023, 038–043, 047–048, 054–064) | Verify installed bundle reproduction, writer round trips, comment preservation, editor help and migration. Keep later rename and BPMN import work outside this trial. | FLO |
| Change resolution safely | Containment and planned view selection (034) | Define grouping versus additional work, validate boundaries and implement the continuity trials below. No existing view requirement guarantees this. | FLO + lss4py |
| Follow work units | Item relations, sample units and load accounting in the book example | Test staggered loads, partial completion and reunion. Specify which evidence establishes membership and readiness. Cohort counts cannot establish either. | Book + lss4py + FLO |
| Preserve knowledge and trace claims | Measurement profiles, evidence references, selected inputs and lss4py manifests (079–082) | Link each claim to the selected scope, policy, exclusions, source and revision. Reject conflicting coverage. Keep simulated, observed, modeled and target figures distinct through exchange. | Both packages |
| Teach observation and reproduce results | White Belt worksheet, published figure and pinned reconstruction (050, 071, 083) | Compare hand calculation, worksheet, diagram and reconstructed order under one boundary. Verify compatible released wheels and refresh governed fixtures deliberately. | Book + both packages |
| Teach transfer | [Riverside workflow](https://github.com/shanewilkins/modern-process-improvement/blob/master/docs/specifications/yellow_belt_workflow_contract.md) and example (083–085) | Rerun the two-day referral check with unresolved cases. Trace the A3 claim to a stable step without treating elapsed days as touch time. Repeat on an unfamiliar case. | Course + both packages |
| Decide and sustain improvement | Model versions, ownership, results and evidence snapshots | Compare one proposed handoff change with baseline and follow-up. Keep owner, expected mechanism and balancing measure in the A3. Flag changed cohorts, clocks or definitions before comparing windows. | Owner + course + lss4py |
| Manage a portfolio | Proposed families (065–069), trace and discovery direction (045, 075–078) | Later, separate definition, use, revision, site and case identities. Test dependency impact and reconcile observations to an exact version without rewriting the authored process. | FLO + analysts |

## Analytical continuity under refinement

The [measurement scope trial](../../../scripts/experiments/miniflo/measurement_scope.md) checks a local
historical mapping across 39 cases. Remaining gaps include expressing
question-specific coverage, detecting references to the wrong occurrence
and preserving the mapping through grouped partner exchange. The order and
load wash waits illustrate why an apparently complete static path can still
be an unsuitable order estimate.

For a specified question, hold the source records, case identities, cohort,
exclusions, boundary, work unit, clock, accounting rules and statistical method
fixed. Require equivalent results **at the common resolution**, including
case-level contributions, missingness and eligibility. Preserve the explanation
of each contribution. A new revision should have its own provenance. Identical
hashes, node counts and newly exposed internal statistics are not required.

| Change | Required behavior |
|---|---|
| Collapse, expand or rename | Same analytical inputs and results. No mapping by display text. |
| Group existing work | Same contributions once each. Keep distinct edges crossing the boundary, including corrected returns. |
| Replace a measured step with detailed steps | Retain the original observation at its original scope. Derive detail only from supporting records. Compare at the shared boundary using an explicit rule. |
| Supply whole and component evidence | Keep both. Choose one coverage per measure and case or report ambiguity. A 12-minute elapsed interval and 10 minutes of touch time can both be correct. |
| Change the process, value class, cohort or policy | Identify the change and recompute affected claims as a separate scenario. Never force equality. |

For example, if the log records only “Fold and package,” splitting the model
into fold and pack cannot allocate minutes to either. Conversely, separate
records might support total touch time under a defined overlap policy. They
cannot justify adding medians or summing overlapping load durations to get
order elapsed time. A mixed VA/NVA region cannot donate a single class to its
children. A claim can survive at order level while remaining unavailable below.

## Evidence from the local checkouts

- The [existing timing probe](../../../docs/research/formal_semantics.md#process-refinement-and-composition) gives 20 minutes
  for a timed 10-minute subprocess containing 4 and 6 minutes. Omitting the
  parent duration produces an incomplete path. Current nesting is insufficient.
- FLO 0.5.2 exported the lss4py book fixture to JSON equal as parsed data to
  its pinned 0.5.1 export. The book source matched the fixture byte for byte.
  The [FLO teaching example](../../../examples/reference/book_washnfold.flo)
  uses stage_collection and send_notification where the pinned model uses
  stage and notify. Keep separate mappings. Never infer identity from the name.
- The lss4py adapter rejected that payload with producer 0.5.2. Separate
  schema probes using the 0.5.1 snapshot rejected a subprocess kind and a
  non-null parent. These are distinct compatibility problems.
- Using the pinned 0.5.1 export, verified projection digest and checked event
  log with the [book calculation](https://github.com/shanewilkins/lss4py/blob/4cc592c6c80b2d15ca7de45627494385e5b3239c/examples/white_belt/flo_measure.py),
  reconstruction yielded 39 orders, 21 deadline-eligible, mean lead 662.58
  operating minutes and cohort PCE 13.68%. In separate in-memory revisions,
  renaming fold_package left all reconstructed rows equal. Changing its VA
  class to RNVA reduced total VA minutes from 3535.3 to 2990.0 while total
  lead remained 25840.5. This tests sensitivity to classification, not the
  desirability of that change. No installed-wheel or refined-model pass is claimed.

## Proposed delivery sequence

1. **Restore a flat control.** lss4py should test the actual 0.5.2 producer
   against supported fixtures and error cases before admitting it. Separate
   exchange capability from package version in the next contract. Report
   unsupported producers directly. Keep old snapshots readable. The course
   should pin a verified pair. Never relabel a new export as 0.5.1.
2. **Group without adding an activity.** FLO should prototype a named region
   containing fold_package, packaging_check, correction_queue and fold_correction.
   Preserve its member IDs, nesting and crossing edge identities separately
   from the existing analytical graph. Both exits reach notification_queue.
   Require no synthetic visit, lost rework, extra duration or duplicate waiting.
   Retain existing subprocess semantics unless explicitly migrated.
3. **Exchange the hierarchy.** Test a versioned region table alongside the
   graph, bound to the exact model revision. FLO validates membership, cycles,
   entry/exit consistency and crossing edges. lss4py validates and retains the
   table through projection, serialization and evidence manifests. Its
   [projection](https://github.com/shanewilkins/lss4py/blob/4cc592c6c80b2d15ca7de45627494385e5b3239c/src/lss4py/integration/process.py)
   currently turns every accepted node into a step. Widening the kind enum
   alone would count a group as a candidate step. Reject unsupported meanings
   explicitly. Compare this trial with native hierarchical nodes before choosing.
4. **Support genuine refinement.** FLO supplies stable scope identities and
   an explicit correspondence between old and new revisions. The notebook
   binds source activities to the observed scope. lss4py extends its
   [task-only policy](https://github.com/shanewilkins/lss4py/blob/4cc592c6c80b2d15ca7de45627494385e5b3239c/src/lss4py/integration/policy.py)
   and result annotations to preserve scope, metric, covered occurrences and
   selection rule. Keep the existing task path for flat analyses. Reject
   stale mappings, unsupported allocations and duplicate coverage. FLO static
   timing independently needs explicit whole/component selection.
5. **Prove the result jointly.** Compare all 39 keyed order rows, eligibility,
   corrections, missing values, totals and policy evidence before comparing
   headline metrics. Include WNF-003, repeated correction, unknown children,
   conflicting evidence, two uses of one definition and a changed-class
   control. Require exact IDs and counts and documented numerical tolerance.
   Save both projections, mapping, policies, result differences and diagnostics.
   Run the [three demonstrations](../../../docs/white_paper.md#testing-refinement)
   with released packages before course adoption.

The [0.5.3 sprint](2652e34b-flo-0-5-3-language-decision-sprint.md) selects the representation
under TR-119. FLO requires the bounded continuity checks at Yellow Belt
close (UR-087 and TR-120). A view-only success leaves genuine refinement
open. Broader aggregation rules and reusable process libraries remain
separate decisions.
