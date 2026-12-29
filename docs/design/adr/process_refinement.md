# ADR: Process refinement and composition

Status: proposed

## Release scope

FLO has committed to analytical continuity at Yellow Belt close (UR-087,
TR-120). The [0.5.3 sprint](../language/language_decision_053.md) must select the
language design (TR-119). This ADR remains proposed pending that review.
These FLO commitments do not change the partner package roadmap.

## Context

Review alternatives against the [language desiderata](../language/language_desiderata.md)
and the three proposed demonstrations there. The [gap analysis](../language/language_gap_analysis.md)
records the integration baseline and proposed trials with lss4py.

A laundry owner calls it “prepare the order.” An attendant describes folding,
packaging, checking and sometimes correcting it. Can both describe the same
work at different levels of detail without changing what happened to the order?

The [primitive taxonomy](language_primitive_taxonomy.md) already gives authors
process vocabulary and leaves generic graph machinery to the compiler. It
doesn't specify when an activity and its decomposition stand for the same
work. The distinction matters even if FLO never gains any new syntax.

The [core language](../../specs/core_language.md) requires a complete process
and nonempty steps. A subprocess is work. The compiler retains its node,
flattens children with parent links and then builds edges. Explicit transitions
replace implicit flow for the entire document. The [old hierarchy ADR](canonical_ir_metadata_and_subprocess_hierarchy.md)
is superseded. The [book-aligned contract](../../specs/book_aligned_contract.md)
and current specifications govern this baseline.

### A counterexample in v0.1

I compiled four in-memory models with implicit sequence between start and end,
validated the IR and ran static timing. Each supplied cycle time was an
estimated mean in minutes selected for both display and analysis.

| Work between start and end | Path cycle time | Complete |
|---|---:|---|
| Prepare (10) | 10 min | Yes |
| Gather (4), mix (6) | 10 min | Yes |
| Prepare (10) containing gather (4) and mix (6) | 20 min | Yes |
| Untimed prepare containing the same children | 10 min | No, prepare missing |

This follows today's semantics. If the ten minutes describe the whole,
nesting counts the same work twice. If preparation is independent setup,
twenty minutes may be correct. Neither indentation nor equal totals can
resolve the author's intent. Dropping the parent measurement loses evidence.

## Proposed decision

Adopt **refinement** as a design criterion for future language work. A process
names a unit of work at a chosen resolution. A flow describes how its parts
relate. These are conceptual roles. No new keywords or IR types are proposed.

1. **Preserve the boundary.** A more detailed description of the same work
   should fit in the same place when its incoming work, promised outputs and
   externally visible outcomes agree. Internal steps may change. An external
   transition into the middle of the detail requires an exposed boundary or
   a diagnostic before the detail can be hidden.
2. **Naming adds no work.** Grouping existing work under a name should add
   no extra visit, duration, consumption or handoff. Independent work must
   remain expressible. Preserve both whole and component evidence, including
   disagreement. Changing diagram detail alone must never change analysis.
3. **Preserve uncertainty.** An undescribed process, an explicitly empty
   alternative and measured zero express three different facts. A description
   may leave an operational policy unknown. Analysis should identify which
   conclusions require it.
4. **Require constructive closure.** A process built by combining processes
   can itself be used wherever its boundary fits, including within a branch
   or another compound process. Apply the same test again after nesting.
   Arbitrary decomposition is outside this requirement. For example, a
   return directly to review prevents hiding receipt and review behind a
   single entry at receipt. A diagnostic is correct in that case. See the
   [Riverside boundary test](../miniflo/README.md#how-far-does-extraction-go).
   Closure implies neither interchangeable work units nor additive statistics.
5. **Preserve analytical continuity under refinement.** For unchanged evidence,
   boundaries and policy, compare contributions and results at the common
   resolution. Preserve distinct revisions and flag unsupported detail.

The practical test for new vocabulary is whether a practitioner can describe
a fact more accurately or reason about it more easily. A laundry employee can
report batching without specifying a scheduling algorithm. A model should
preserve that knowledge without asking how to execute the operation.

## Relationship to existing decisions

| Record | Implication |
|---|---|
| [Book conventions](book_aligned_language_conventions.md) and [taxonomy](language_primitive_taxonomy.md) | Keep practitioner terms, explicit step kinds, item and resource relations, and transition-level handoff and rework. A structured authoring form might compile to those constructs. Removing task/subprocess distinctions or changing rework into a work kind would reopen the taxonomy. |
| [Profiles](measurement_profiles_and_evidence.md) and [projection](measurement_projection_and_analysis.md) | Keep basis, sample context, provenance, explicit display and analysis selections. Neither record decides how to select between overlapping levels of detail. Separate evidence files are an independent storage question. |
| [Rework frequency](observed_branch_and_rework_frequency.md) | Preserve incidence on the relation and timing on correction work. The broader occurrence contract is planned. Five affected orders alone cannot establish the number of corrections. |
| [Observed events](observed_event_mining.md) and [architecture](simplified_package_architecture.md) | Test source conveniences in the compiler against validated process IR first. Keep observed object relationships separate from authored facts. A cohort cannot establish a universal routing rule. |
| [Variants](process_variants.md), proposed | Distinguish detailing one activity, using it twice, selecting a site variant and taking an outcome. Additive includes do not provide scoped reuse. This proposal requires no variant mechanism. |

## Joint delivery with LSS4PY

The companion [LSS4PY ADR-0029](https://github.com/shanewilkins/lss4py/blob/master/docs/adr/0029-analytical-continuity.md)
covers analytical policy and evidence. FLO owns native validation, stable
identities, group boundaries, views and export. Trial a versioned grouping
over the operational graph. Compare it with native hierarchy before choosing
a public contract. Record failed checks as gaps in the joint recommendation.

### Yellow Belt continuity checks

FLO 0.5.x and LSS4PY 0.3 share these checks. Retain the original pinned
Wash & Fold fixture. Record exact package versions, model revisions, mappings,
input identities, analysis policy, comparison tolerances and results for every
trial. A matching headline alone is insufficient.

- **YB-AC1 — Flat control.** Verify the pinned FLO 0.5.1 baseline and test
  0.5.2 as its own producer before claiming support. Reject unknown producers
  and stale mappings explicitly. Keep the course on a verified package pair.
- **YB-AC2 — Grouping.** FLO groups fold_package, packaging_check,
  correction_queue and fold_correction under Prepare order without adding a
  visit. Preserve both exits to notification_queue and correction evidence.
  LSS4PY validates the revision and membership, restores the projection and
  compares all 39 orders by ID, including WNF-003. Require identical eligibility,
  exclusions, missingness and correction counts, plus equivalent contributions,
  lead time, deadline results and cohort PCE under the same policy.
- **YB-AC3 — Limits and sensitivity.** Keep a combined folding observation
  usable at its original scope. Report unavailable component times with a
  reason. Never allocate or count the observation twice. A label edit preserves
  results. A separate VA-to-RNVA scenario for fold_package changes value-added
  time and leaves order lead time unchanged.
- **YB-AC4 — Teaching transfer.** Rerun Riverside Box 3 with the exact
  installed wheels and explicit mapping. Verify the two-day referral check,
  unresolved cases, selected source IDs and the A3 link. Keep elapsed days
  separate from measured touch time. Record the tested pair before course adoption.

## Experiments before choosing a contract

Use the [book Wash & Fold model](../../../examples/reference/book_washnfold.flo)
as the reference. Its boundary ends with staging and notification. The
[original model](../../../examples/reference/washnfold.flo) includes payment
and delivery, so it is a useful counterexample to substitution despite the
shared process ID. The following are proposed trials, beyond the timing probe
above.

The [measurement scope experiment](../miniflo/measurement_scope.md) tests
the first two questions locally. Preserve the distinction between the scope
that was measured and the level currently displayed. An observation may
remain valid for a whole while no allocation to its parts is justified.
Distinguish shared evidence, partial overlap and independent contributions.
The external mapping tested here leaves the authoring form and partner
exchange open.

The [coverage challenge](../miniflo/coverage.md) found that direct waiting
references express shared evidence. For a pure group, test selecting a
whole or disjoint parts separately per additive measure. Current subprocess
semantics cannot express that choice through selectors alone. Defer a general
coverage field. The [mixed evidence trial](../miniflo/mixed_evidence.md)
supports starting a separate baseline for an affected measure when a changed
method lacks evidence of comparability. This is distinct from refinement
under unchanged evidence and policy. A matching total can
hide errors in both populations and occurrence bindings.

### 1. Refine Prepare order first

The [three-way experiment](../prepare_order_experiment.md) records the
initial comparison and the remaining integration and reader tests.

Compare a named region over existing steps with a distinct process definition
referenced at that position. Start at fold/package and put the packaging
check and correction inside. Keep the notification queue outside.

- Both acceptable and corrected orders reach the same notification queue.
  Preserve distinct boundary transitions, the rework return, labels and
  simulated frequency of 5 of 39 orders. There is no second inspection.
- Inspect the expanded graph, collapsed view and exported evidence. Renaming
  an internal step must require no edit to unrelated surrounding work. Add
  an external edge to correction as a negative case. Never silently reroute it.
- Repeat the timing probe with a whole of 12 minutes and children totaling
  10. Compare explicit whole selection, component selection and withholding
  a combined answer. Preserve both sources. Also test genuine extra setup.
  Do not infer a policy from matching numbers or use the renderer to choose.

Prefer the simpler representation if both preserve these facts. Record any
information the current IR cannot carry before proposing an exchange change.

### 2. Follow one order through several loads

Trace a single-load order and a two-load order whose loads finish at different
times. Compare measurement context alone with an explicit order-to-load
relationship and reunion condition. Ask when folding can begin and which
claims remain unknown. Membership alone says nothing about simultaneous work.

Keep first-load release (501.7 min across 39 orders) distinct from wash wait
(500.9 min across 65 loads). Neither adding them nor equating them is justified.
Retain the notification queue's direct reference to staging wait as a control
where the model explicitly identifies shared evidence. Introduce new relations
only if they enable a specific otherwise unsupported question or diagnostic.

### 3. Test readability against equivalent meaning

Give readers the existing map source and a structured sketch with the same
evidence available. Ask where corrected orders go, which wait dominates,
what releases a batch and where the process ends. Record wrong answers,
unknowns correctly identified and edits needed to change the correction path.
Compare the compiled paths and relation evidence as well as reader results.

Try an empty acceptable alternative, a process with unknown internals, a
nested choice inside parallel work and an irregular return edge. Keep explicit
transitions available. Reject shorthand that invents a join, retries work,
drops evidence or silently disables surrounding implicit sequence.

### 4. Test reuse and defer generalization

The [inline and ref experiment](../ref_experiment/README.md) exercises
one definition used twice and external outcomes without parameters.
Keep parameter binding and user-defined fields outside the Yellow Belt
trial. Reassess each separately during Green Belt planning.

Use the same inspection definition twice and change one local name. Check
identity, references, diagnostics, version selection and evidence attribution
at each use. Separately attach two cohorts to one unchanged definition and
test stale references after revision. Neither trial requires parameters,
inheritance or a new file format in advance.

## Consequences

Accepting these criteria would guide future proposals. It would leave v0.1,
including existing subprocess timing, unchanged. A name-only document, implicit
IDs, automatic boundaries, selection of aggregate evidence, scoped references
and any new syntax remain open. A successful inline refinement need not wait
for cross-file reuse.

Before adopting a language change, publish the competing examples, observed
results and rejected alternatives. Identify any superseded decision explicitly,
then align the normative specification, schemas, compiler, diagnostics,
analysis, projections and conformance fixtures for the selected behavior.
