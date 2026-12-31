# Does FLO need a coverage field?

0.5.3 experiment following the [measurement scope trial](measurement_scope.md).
[Runner](../coverage_experiment.py) · [Results](coverage_results.json) ·
[Counterexample tests](../../../tests/unit/test_coverage_experiment.py)

**Defer a general `coverage` keyword.** Keep the question “what work and
which records does this number describe?” Give different answers different
tests. FLO already describes an exact alias. A pure process boundary and an
explicit selection rule suffice for the tested serial whole and parts.
Overlapping observations across loads require evidence and accounting rules
beyond the summary profiles.

This recommendation assumes the proposed pure grouping construct. Current
v0.1 treats a subprocess as work and cannot silently acquire the proposed
meaning. The [accepted selection contract](../../../docs/engineering/compiler.md#measurement-projection-and-analysis-selection)
authorizes scalar use. It makes no promise of population compatibility.

## 1. One wait shown in two places

The notification queue and staging activity display the same waiting evidence.
The existing form expresses this directly.

```yaml
- queue: notice
  wait_time: {ref: stage_collection.wait_time}
```

The trial repeats the notification process twice. For the queue outside,
each caller must name the intended staging occurrence. Inside the reusable
definition, the same local reference resolves separately at each use.
Both versions contribute 75.8 modeled minutes. Copying both staging profiles
onto the queues, including their evidence references, contributes 151.6.

Moving the queue changes the process entry from staging to queue entry.
That affects who owns the wait and where the interval begins. Prefer a local
reference only if the new boundary is accurate. For genuinely external links,
check the occurrence as well as the revision. The earlier [wrong-link
example](measurement_scope.md#three-kinds-of-waiting-evidence) passes a
total-only check. Matching provenance cannot establish identity.

## 2. One measured attempt described in more detail

Use a synthetic 10-minute folding and packaging attempt with separate 4-
and 6-minute estimates. The Friday 91 log supplies no such split. Hold the
profiles and display selections fixed. Toggle only `analysis_input` for the
whole, folding and packaging. Of all eight combinations, **none** yields a
complete 10-minute path under current work-bearing subprocess semantics.

| Selected cycle times | Current modeled result | Experimental pure group rule |
|---|---|---|
| Whole only | 10 known, children missing | 10 for the whole. Child times stay unselected. |
| Both parts only | 10 known, parent missing | 10 from disjoint parts |
| Whole and both parts | 20 complete | Overlap. Require a choice. |
| Whole and one part | 14 or 16 known, other part missing | Overlap |
| One part or none | Incomplete | Incomplete |

**Proposed rule for one additive measure and one question.** At a pure group,
use a selected whole or a complete set of selected disjoint parts. Reject an
ancestor and descendant selected together for that contribution. Withhold a
complete answer if neither covers the work. Apply the rule independently to
processing, setup and waiting. A whole setup of 2 can coexist with processing
of 4 and 6 on the parts. Preserve all unselected evidence for inspection.

The runner exercises this rule separately on a fixed serial pair using the
same profile fields. With a whole of 12 it gives 12 or 10 according to
selection. It cannot decide which estimate deserves trust. A standalone
process `lead_time` can already retain supplied elapsed time alongside missing
child times. Using that field for combined active processing would change
the question.

This trial assumes one order and compatible, additive, sequential observations.
A general implementation would need matching scope, basis and method.
Summing medians, parallel effort or unmatched populations is unjustified.
A single fixed selection also cannot express “use parts for cases with
complete detail, otherwise use the whole.” Test that policy against records
before promoting it to authoring syntax.

## 3. Two different waits over the same laundry

The order queue describes time to first washer setup. The wash activity
describes time waiting per load. Friday 91 gives 19,566.3 order-minutes
across 39 orders and 32,560.1 load-minutes across 65 loads. Both profiles
are useful. Neither is an alias for the other.

| Change to the existing model | Ordinary path wait in minutes | Failure |
|---|---:|---|
| Keep both selected | 1,054.5 | Complete modeled sum mixes order and load waits |
| Give both the same evidence reference or aggregation level | 1,054.5 | Neither field specifies interval overlap |
| Replace release profile with a reference to wash | 552.8 | Complete, but discards the order profile |
| Deselect load wait | 553.6 known | Wash timing incomplete |
| Deselect release wait | 552.8 known | Release timing incomplete |
| Deselect every load-level profile | 552.8 known | Wash and dry timing incomplete |

Even exact durations do not tell us when the waits overlap. Shift the
WNF-003 origin to zero and compare the recorded pattern with a hypothetical
staggered arrival. The question here is how long **at least one load was
waiting**, distinct from first release or summed load effort.

| Scenario | Load 1 interval | Load 2 interval | First release | Either waiting |
|---|---|---|---:|---:|
| Together | 0–2.4 | 0–3.6 | 2.4 | 3.6 |
| Staggered | 0–2.4 | 2.4–6.0 | 2.4 | 6.0 |

The same durations and first release support different answers. A field
saying “overlaps” cannot supply the missing endpoints.

## 4. Can existing profiles carry the right result?

Yes, after resolving the question from the records. The probe generates
separate in-memory projections of the unchanged routes. It derives order
contributions under the [frozen convention](../washnfold/washnfold_control.md), then
uses ordinary simulated profiles with unrounded means. In this projection
the wash wait **is** time to first setup per order, so the queue can refer
to it. The original source retains the load profiles. These projections
are disposable, never a second source for editing the process.

| Waiting minutes per order | Orders | Common activity means | Means matched to the question | Direct case calculation |
|---|---:|---:|---:|---:|
| Ordinary | 34 | 553.3256 | 563.10 | 563.10 |
| Corrected | 5 | 558.9256 | 492.46 | 492.46 |
| All, weighted by actual counts | 39 | 554.0436 | 554.0436 | 554.0436 |

The common projection uses 39 orders for shared work and five for correction.
The overall mean matches by arithmetic construction. **Both subgroup answers
are wrong if read as empirical means.** Matching each activity's records to
the same subgroup restores each answer. For the ordinary projection, correction
has no applicable observations. Keep the original correction profile available
for display, clear its analytical selection and inspect only the ordinary path.
The difference between groups says nothing about the causal effect of rework.

## Decision and next test

Keep three responsibilities separate.

1. **Description.** State the boundary, occurrence, work unit, measured
   quantity and provenance. Use a direct reference for identical evidence.
2. **Composition.** Test the whole-or-parts rule for pure groups. Preserve
   the independent work meaning of old subprocesses. Diagnose the specific
   conflicting scopes or uncovered part.
3. **Analysis.** Bind cases, loads, intervals and eligibility to the question.
   Return the selected records, excluded contributions and reasons with the
   result. A precomputed profile can carry the answer. It cannot prove how
   that answer was obtained.

The [mixed cohort trial](mixed_evidence.md) compares starting a new baseline with pooling across methods.
Require an explicit selection policy and a per-case explanation. Add a
language construct only if a recurring fact about the work cannot survive
through the existing boundary, profile and evidence machinery.

## Reproduce

Run from FLO with the pinned sibling data and the FLO environment.

```sh
.venv/bin/python -m scripts.experiments.coverage_experiment ../lss4py | cmp - scripts/experiments/miniflo/coverage_results.json
.venv/bin/python -m pytest -n 0 -q tests/unit/test_coverage_experiment.py
```

The probe validates current lowered models and uses FLO's actual static
timing analysis. The alternative group rule and case reconstruction run
in the experiment only. No grouped LSS4PY exchange or renderer is involved.
