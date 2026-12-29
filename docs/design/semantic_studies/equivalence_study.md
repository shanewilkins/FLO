# Study III — When do two descriptions mean the same thing?

**0.5.3 desk study H, complete.** Ask what a practitioner needs to recover
before calling two descriptions equivalent. A list of possible activity
sequences loses information even in a process with just two tasks.
Keep the structured description authoritative for composition. Define
what each view preserves and which questions need the original.

## Decision table

Each row starts with a question that a simpler view cannot answer. The
observed results come from the [paired comparisons](equivalence_study.json).
The competing interpretations are controlled examples, not claims about
how Riverside or the laundry actually operates.

| Pair and practitioner question | Expected distinction | Observed result | Design consequence |
|---|---|---|---|
| H1. Can the reviews overlap? | Parallel work permits overlap. Either serial order forbids it. | Both yield finish orders AB and BA. Of six start/finish sequences, four occur only with overlap permitted. | Preserve the composition rule. Completion order alone cannot recover it. |
| H2. How many inspections did this item receive? | The incoming waiver removes one use. | Both acceptable paths use the definition `inspect`. The waived path visits outgoing only. The other visits incoming and outgoing. | Keep definition, use and actual visits distinct. A repeated visit to one use would need its own evidence as well. |
| H3. Who performs the finance check? | Joint and divided assignments involve the same team. | The roster is unchanged. Both task assignments change when the two reviewers work together on each check. | Keep the performer relation on each occurrence. Broader accountability would need separate evidence. |
| H4. Can I put finance second at my discretion? | Explicit freedom settles the question. Uncertainty leaves it open. | Both descriptions admit AB and BA across compatible policies. Even after confirming AB is permitted, only one description establishes BA. | Preserve what the author asserted about the alternatives. Ask for missing knowledge where required. |
| H5. Does every route reach the end? | A repeatable return can defeat guaranteed completion. | Both graphs can reach the same end. Only the original has a reachable cycle through packet review. | Preserve return conditions. A reachable end alone cannot warrant a completion guarantee. |
| H6. Did we meet the inspection standard? | The standard can change the verdict for an identical case. | Fold, inspect, correct, notify satisfies the initial check requirement and fails the added recheck requirement. | Compare against an independently identified standard. Keep the case evidence fixed. |

## The smallest counterexample

Let A denote finance review and B technical review. Assume both tasks
finish, once each, in some serial order. Consider three possible shop
rules.

| Rule | Permitted orders |
|---|---|
| Finance first | AB |
| Technical first | BA |
| Staff may choose | AB and BA |

An author who knows staff may choose has identified the third rule. An
author who knows only that both reviews take place serially has left all
three rules open. Collect the possible sequences in either case and the
answer is the same. Ask whether staff can reverse the order and the
answers differ.

Confirm that AB is permitted and the second rule drops out. The first
and third still disagree on BA. Confirm both permissions for the same
scope and the descriptions now agree on this question. Seeing an AB
case in a log does not by itself confirm permission. The example also
assumes the choice belongs to staff whenever both orders are permitted.

This refines [Study II](knowledge_omission_study.md). For a question about
what happened, compare compatible histories. For a question about which
alternatives the process affords, compare compatible **rules**, each of
which can admit multiple histories. The answers inside each candidate
can remain classical. Flattening everything to a single set of histories
loses the distinction between uncertainty and freedom.

There is an economical authoring option. Require a specific composition
when an analysis depends on it. A draft can retain the unresolved question
and ask “Must either review finish before the other starts? If so, who
determines the order?” This avoids silently defining an unspecified
relationship as parallel work. The trial does not establish a need for
an unknown-order operator, a policy language or enumeration at runtime.

## Controls and limits

- **H1 and H3** take the two branches and performer assignments from
  [Riverside current](../../../examples/reference/riverside/current.flo).
  Enumerate distinct start and finish positions with each start preceding
  its own finish. Serial work adds the condition that the first review
  finishes before the second starts. The sequence A starts, B starts,
  A finishes, B finishes witnesses the difference. Joint assignment is
  a synthetic change. Resource availability is outside the schedule test.
- **H2** follows the exported [inspection example](../miniflo/inspection.mini)
  with acceptable results. It deliberately compares a list of uses with a
  set of definitions. A full event sequence already distinguishes the
  two counts. The use IDs additionally tell us *which* inspection occurred.
- **H4** is a finite thought experiment about permission. The script unions
  the orders across rules to find possibilities and intersects them to find
  established permissions. This is an instrument for testing meaning.
- **H5** follows [Riverside intake](../miniflo/riverside.mini) from referral
  to scope end and compares it with a control that disables the incomplete
  packet outcome. Assume each step finishes and every available outcome
  can recur without limit. Under these assumptions a reachable cycle
  admits an infinite path. A separate test includes a dead end without
  a cycle. Real progress conditions, bounded retries or external delays
  could change the answer. This is a graph experiment, with no prediction
  of patient outcomes.
- **H6** stipulates complete evidence, applicable standards and no waiver.
  Under partial coverage the verdict could remain open as in Study II.

## Recommendation for Study IV

Keep the tree candidate. Require each proposed simplification to name
the observations it preserves. In particular, test whether regrouping or
substitution changes overlap, occurrence counts, assignments, outcomes
or possible returns. A single distinguishing case defeats a proposed
equivalence. Agreement on these probes is insufficient to prove a law.

The tree can express the distinction between two explicit composition
rules if their meanings survive compilation. A tree alone supplies no
evidence about authorization or eventual progress. Preserve those
connections where known. These results do not choose a general formalism
or settle how to handle arbitrary cycles.

**Practitioner feedback.** None collected. A useful reader check is to
show the same two finish orders and ask whether the second review may
start while the first is still underway.

## Reproduction

Run from FLO with the repository environment active. No sibling checkout
is required.

```sh
python -m scripts.studies.equivalence_study | cmp - docs/design/semantic_studies/equivalence_study.json
python -m pytest -q -n0 tests/unit/test_equivalence_study.py
```

See the [script](../../../scripts/studies/equivalence_study.py) and
[tests](../../../tests/unit/test_equivalence_study.py).
