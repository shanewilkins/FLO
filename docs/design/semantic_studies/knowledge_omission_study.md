# Study II — What does silence mean?

**0.5.3 desk study G, complete.** Treat a description as a set of claims
about work at a stated scope. Leave unanswered questions open. Let an
author close a particular question when the evidence or the meaning of
a construct warrants it. This matters even when every case in a sample
agrees.

## One order, progressively revealed

We used WNF-003 from the simulated Friday log. It has two loads, a fold
correction and no separate inspection event. Hold the case fixed and
reveal selected facts. Compare it with alternative histories that differ
in the hidden facts. Correction stays visible throughout. Ignore source
row order, timing gaps, other columns and any assumption that the order
conformed to the book model.

The [trial](../../../scripts/studies/knowledge_omission_study.py) enumerates a small
set of alternatives. After each disclosure it retains the compatible
histories. A claim follows if all survivors satisfy it, is contradicted
if none do, and remains unknown if survivors disagree. With no survivors,
report a conflict. These are answers within the trial. A pair of surviving
counterexamples shows why a stronger conclusion would be unsafe. Agreement
within this finite set alone cannot prove a general law.

The first six rows use log projections. The remaining facts are controlled
additions. In particular the post-correction recheck, its register and
waiver policy are fictional. The final two rows are alternative endings
of the same case.

| Information revealed | Expected answer | Observed result | Consequence for FLO |
|---|---|---|---|
| Correction alone | Initial inspection and failure open | Histories with no check, a pass and a failure survive | A modeled explanation for correction needs an explicit link to this case. |
| Wash records | Washing established, drying open | A history without drying survives | A positive observation answers a local question. |
| Dry records | Both occurred, order open | A dry before wash still fits | The order of disclosure supplies no process order. |
| Work intervals, IDs hidden | All recorded washing precedes drying | Latest wash end 56.3 precedes earliest dry start 57.0. Substituted L3 still fits. | Preserve ordering and identity independently. |
| Load IDs | Matching sets, readiness at entry open | Both sets are L1 and L2. Early folding entry still fits. | A count cannot establish membership. |
| Folding queue entry | Recorded loads ready, rule open | Entry at 109.1 includes the last dry. Both release policies survive. | Distinguish what happened from what had to happen. |
| Staff report that washing is batched | Batching known, release criterion open | Both reunion policies still fit | Allow a batch description without inventing a scheduling policy. |
| Course assumption that all expected loads must finish drying before entry | All-load rule known | An unrestricted release policy is now excluded | Attach the rule to the relevant group and boundary. |
| Witness to initial check | Check occurred, result open | Both pass and failure survive | Separate occurrence from outcome. |
| Witness reports failure | Pass excluded | Failure established, later recheck open | Scope results to the particular occurrence. |
| Applicable standard calls for a recheck after correction unless waived | Requirement known, performance open | Both compliance and breach still fit | Reference the standard separately from the observation. |
| No recheck entry | No change | Performed but unrecorded and omitted both survive | Preserve missing coverage. |
| Register certified exhaustive for this order and recheck window | Recheck omitted, permission open | Unrecorded performance excluded. Both verdicts survive. | Close only this question. |
| A valid waiver applies | Authorized omission | Breach contradicted | Retain the omission as a fact. |
| Alternatively, authority confirms no waiver applies | Unauthorized omission | Breach follows | Absence of a known waiver alone would leave this open. |

## What the controls rule out

**A perfect fit does not identify the rule.** All 39 orders enter the
folding queue at the last recorded dry completion. A shop that requires
all loads to finish and one that permits earlier entry but happens to
wait agree on all 39. A useful next question for staff is “If L2 were
delayed, could L1 enter folding alone?” A recorded early entry would
challenge an assertion about universal practice. It could also be a
departure from a still-applicable standard.

**A reunion needs both membership and time.** For WNF-003, take the
washed loads as the expected roster and the one-pass dry records as
complete for this test. L1 finishes at 108.5 and L2 at 109.1. Replace L2
with L3 while keeping both times, or move entry to 108.5 with both original
IDs. Both fail the test. Only the original roster at 109.1 passes the
four combinations. Actual folding starts at 129.6, so testing work start
instead of queue entry would hide the early release. Without a complete
roster the claim is limited to the recorded loads.

**A decision and an event have different evidential force.** The
[book model](../../../examples/reference/book_washnfold.flo) routes a failed
packaging check to correction. If this case followed that route, we
can explain the correction by failure. Inferring that it followed the
route merely because it had a correction would assume the very conformance
we might want to test. Conversely, a trusted failure result for a specific
check and a trusted assertion that the same check never occurred conflict.
The test rejects this combination instead of returning “unknown.”

## Recommendation for the semantic decision

**Elicit tacit knowledge.** Requiring a meaningful composition can improve
the investigation. “Wash before dry” sounds obvious for one load. Does
the first dryer have to wait for the last washer on the order? Scope
changes the question. If the practitioner knows, ask them to state the
relationship. If they do not, preserve the draft and explain which claim
or analysis depends on the answer. A diagnostic can ask that question
at the relevant steps. Whether an incomplete composition can be compiled
remains open. Source position alone cannot resolve an unspecified order
unless the enclosing construct explicitly gives it that meaning.

**Separate deduction from investigation.** Agreement across 39 orders
does not logically entail a release rule. It can support a hypothesis.
Process mining, statistical analysis, causal investigation and conversations
with staff can supply further warrant. A causal explanation and an
applicable standard answer different questions. FLO should express the
resulting claims precisely and keep their evidence and assumptions
traceable. Assessing the strength of the inference belongs to the
investigation and its analytical tools.

**Try classical reasoning first.** For a consistent description, each
candidate history can give an ordinary yes or no answer to a case question.
Agreement gives an entailed answer. Disagreement leaves it open. Check
for conflict before answering. Unknown is a conclusion about our
information, just as a missing duration leaves a measured zero possible.
This trial needs no third truth value inside individual histories. It
does not decide every question about the eventual logic of FLO.

Use one economical rule for omission. Ask **what does this description
claim to cover?** A named process with an undescribed interior may contain
work. An explicitly empty branch contributes no additional described
work. A measured duration of zero says something else again. Likewise an
exhaustive register can settle one occurrence question while permission
remains unknown. No global completeness switch follows from this trial.

The three answers belong to questions asked of the description and
evidence. They need no new keyword on every step. Keep positive claims,
explicit exclusions, scope and provenance recoverable before projecting
to a diagram or analytical model. A closed list of modeled outcomes can
coexist with an observation outside that list. Preserve the unmatched
record as [Study I](process_identity_study.md) recommends.

**[Study III](equivalence_study.md) question.** Can the candidate distinguish “we have yet to
learn the order” from “either order is permitted” even when the same
individual sequences are consistent with both? The filter here answers
questions about individual histories. That alone cannot establish a
claim about the range of alternatives a process allows.

**Limits.** No practitioner feedback collected. The exercise tests
distinguishability, not how people read proposed syntax. The current
compiler was not changed. The enumeration is a research instrument,
with no commitment to a history-based production implementation.

## Reproduction

Run from FLO with the pinned sibling book fixtures available.

```sh
python -m scripts.studies.knowledge_omission_study ../lss4py | cmp - docs/design/semantic_studies/knowledge_omission_study.json
```

The [saved report](knowledge_omission_study.json) lists changes from an
initially unknown answer for every claim. Both authority branches start
from the certified empty register. The [unit tests](../../../tests/unit/test_knowledge_omission_study.py)
use local intervals and need no sibling checkout.
