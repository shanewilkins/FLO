# What can we still measure after refining Wash & Fold?

0.5.3 experiment for [YB-AC3](../../../docs/research/formal_semantics.md#yellow-belt-continuity-checks).
[Runnable probe](../../studies/measurement_scope.py) ·
[Results and two order traces](measurement_scope.json) ·
[Tests](../../../tests/unit/test_measurement_scope.py)

**A process can be described in more detail than it was measured.** Keep
the ability to ask the old question at its original boundary. Explain why
a new question cannot yet be answered. Apply that rule separately to each
measure, occurrence and case. It does not depend on which view is open.

## Start with one corrected order

In the simulated Friday 91 records, order WNF-003 enters at minute 12.1 and
is ready and notified at 178.4. All times below are operating minutes.

| What did we ask? | What the evidence supports |
|---|---|
| How long did Prepare order take? | 43.9 elapsed, from the folding queue at 109.1 to the end of correction at 153.0. The notification queue is outside. |
| How much processing occurred inside Prepare order? | 17.0, consisting of 12.9 on the failed attempt and 4.1 on correction. The records give no independent duration for the decision. |
| How much was waiting? | 26.4, consisting of 20.0 before folding and 6.4 before correction. Setup adds 0.5 separately. |
| How much processing was folding alone? | Unknown. Record 25 measures folding and packaging together. Record 28 describes separate correction work. |
| How much of that 17.0 counts as VA? | Zero under the course policy. The first attempt failed and correction is NVA. A static VA label on folding alone cannot answer the case question. |

For comparison, WNF-006 has one load and no correction. Prepare order takes
32.2 minutes, including 11.2 minutes of processing. A missing correction
duration on a path known to skip correction is different from an observed
correction whose duration is missing.

### Two edits with different obligations

1. **Group existing work.** Prepare order encloses the attempt, decision,
   correction queue and correction. Retain the original records and the two
   boundary outcomes. Give the grouping no visit, cost or duration of its own.
2. **Refine measured work.** Keep the identity `fold_package` and give it
   two members, `fold` and `package`. Record 25 still belongs to the whole
   attempt. Giving it to Prepare order includes too much work. Giving it to
   either child asserts a split we never observed.

The trial retains the old measurement profile and classification in a separate
record with both revision digests, the designed occurrence and the ordered
members it covers. It checks that contracting the two children recovers every
original boundary edge. Both children remain unmeasured. The original VA
classification is available only for the original question. A future mixed
classification would require better evidence to answer a finer VA question.

**Authoring hypothesis.** Let a process carry the familiar measurement
profile whether or not it has steps. A measurement on a compound process
describes the scope of that process. Independent setup or work needs its own
explicit contribution. Keep the revision mapping and observation records in
the tools. The prototype uses a separate record to test this meaning before
choosing syntax. MiniFLO still rejects timing fields directly on groups.

## Three kinds of waiting evidence

| Relationship | Example | Safe treatment |
|---|---|---|
| Same measurement displayed twice | Notification queue refers to staging wait | Show both where useful. Count once for that occurrence on that path. |
| Overlapping measurements | First washer release per order and wash delay per load | Keep both profiles. Choose a population and accounting rule for the question. |
| Separate contributions | Wait to fold, then wait for correction | Count both when the case takes both paths. Preserve which records establish each. |

**The two washer means are a trap.** The log reproduces 501.7 minutes to
first setup across 39 orders and 500.9 minutes of waiting across 65 loads.
For WNF-003 the waits are 2.4 and 3.6. The order waited 2.4 for the first
setup. Adding that 2.4 to the load waits would count overlapping time.

Current FLO static analysis sums selected profiles to 1,054.5 waiting minutes
on the ordinary path and 1,060.1 on the corrected path. The reconstructed
cohort averages 554.0436 waiting minutes per order. These are different
questions. The two wash profiles alone contribute 1,002.6 to each static
path. Removing the load profile's analysis selection makes the path incomplete.
FLO needs to distinguish *covered elsewhere for this question* from *missing*.
A display selection, a shared evidence reference or matching units cannot
establish coverage. Do not publish those static sums as order estimates.

**A correct total can hide a bad link.** With one use of the notification
process, the staging wait contributes 37.9 modeled minutes. Two uses contribute
75.8. Pointing both queues at the first use still validates and still gives
75.8. Both staging activities remain on the path. The trial detects the
mistake only by checking which occurrence each queue was intended to describe.
An absent step already produces E1507. An existing but wrong step is harder.
Try keeping queue and work together inside the same process before adding
public measurement names. Moving a queue also moves a boundary, so verify
the intended owner and interval with the process owner first.

## Loads and reunion

WNF-003 wash loads finish at 55.1 and 56.3. Dry loads finish at 108.5 and
109.1. The course assumes all expected loads belong to this order and must
finish drying before it can enter the folding queue. Under that assumption
the earliest release is 109.1. Actual folding starts at 129.6. The observed
timestamps are consistent with the rule. They cannot establish a universal
policy. Replacing dry load L2 with L3 preserves counts and times but fails
the identity check.

The pinned convention uses the earliest queue and setup starts and latest
work start and end for each parallel activity. For these two washes the
processing contribution is 30 minutes versus 60 washer-minutes of effort.
The two dries contribute 51.5. Add notification's 1.2 to get 82.7 VA minutes.
FLO should preserve work units, membership and any asserted reunion condition.
The analyst must specify how to account for overlap. A diagram cannot choose
between equipment use, labor and elapsed time.

The [coverage challenge](coverage.md) tests whether current selectors and
references can express these distinctions, including the two washer profiles.

## What belongs in the contract?

| FLO must make addressable | The analysis must declare or verify |
|---|---|
| Revision, designed occurrence, entry, outcomes and membership | Which records, cases, loads and passes map there, with explicit correspondence across revisions |
| Measure, unit, basis, statistic, population, window and provenance | Comparable clock, eligibility, exclusions, aggregation and treatment of failed attempts |
| The whole or particular part described, and references to shared evidence | Which coverage contributes once for this case and question, with reasons for missing, ambiguous, suppressed or inapplicable contributions |
| Independent work and known ordering or reunion constraints | Whether the records support the claim and whether the chosen calculation preserves its meaning |

For a comparable serial measure with complete coverage, 4 and 6 can support
10. A whole of 10 alongside those parts still needs a selection. A whole of
12 leaves a discrepancy of 2. Choosing the whole yields 12, choosing parts
yields 10, and neither choice authorizes 22. Independent setup of 2 plus
4 and 6 also yields 12, with a different explanation. Twelve elapsed minutes
and ten processing minutes can both be correct. Never infer setup from the
difference. These synthetic tests assume additive, nonoverlapping parts.
Measured zero, an empty path and unknown work retain different evidence.

## Reproduce and interpret

Rerun the [partner flat control](../washnfold/washnfold_control.md#reproduce) first.
Then run from the FLO root with the pinned sibling checkout.

```sh
.venv/bin/python -m scripts.studies.measurement_scope ../lss4py | cmp - scripts/experiments/miniflo/measurement_scope.json
.venv/bin/python -m pytest -n 0 -q tests/unit/test_measurement_scope.py
```

The local probe guards the same manifest, activity mapping, simulated log and
prepared order summary. It translates the two teaching IDs explicitly. It
compares exact decimal minutes and record positions for this one-pass fixture.
The grouped and refined results use the same independent reconstruction code
and a checked whole mapping. This demonstrates sufficiency for the historical
question. It does not derive allocation, validate an arbitrary hierarchy or
exercise a grouped partner adapter.

All 330 records across 39 cases matched the prepared case results after
grouping, refinement and a label edit. The same 21 were eligible, six missed
and five corrections remained. The original mapping fails against an unreviewed
revision. A fresh comparison after renaming preserves results.

| Scenario | Lead minutes | VA minutes | Cohort PCE |
|---|---:|---:|---:|
| Original, grouped, refined or renamed | 25,840.5 | 3,535.3 | 13.68123682% |
| Reclassify fold_package from VA to RNVA | 25,840.5 | 2,990.0 | 11.57098353% |

The flat LSS4PY control remains pinned to FLO 0.5.1. The tested 0.2.4
adapter rejects producer 0.5.2. Joint restoration, case comparisons on the
grouped exchange and installed-course verification remain open.
