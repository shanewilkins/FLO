# Study I — When is it a process variant?

**0.5.3 desk study, complete.** My recommendation is to treat a declared
variant as a relationship. An organization recognizes a particular way of
doing the work as an independently selectable alternative within a family.
The same description can serve several sites. A site can change which
description it uses without changing either description.

The practical test is **what is being selected, by whom, and when?** A
manager may select the South site standard for review. Within that standard
a particular order can require correction. An analyst can later group
orders by whether they needed correction. These choices can all concern
the same work. Only the first requires a family selection.

## Method

Compare public JSON exports of the two laundry examples and the Riverside
pair. Vary one feature at a time in small fictional laundry descriptions.
“Same route” here means equal sets of local step IDs with kinds and equal
directed edges with outcomes, preserving multiplicity. This deliberately
narrow comparison assumes aligned IDs. It establishes neither behavioral
equivalence nor continuity of the work behind a reused ID.

For organizational judgments, hold the visible description or event
sequence fixed and supply two different background facts. If the correct
answer changes, a function of the visible input alone must be wrong in
at least one case. The background facts below are stipulations. Only the
exports, sequence comparisons and counts are computed.

## Decision table

| Case | Expected distinction | Observed result or counterexample | Design consequence |
|---|---|---|---|
| A. Three sites | Recognize a common standard despite local differences. | North uses the standard. South changes the dryer inventory from electric to gas with identical routing and node fields. West adds inspection. Two inspection placements also give different edges with identical task lists. | Report inventory, work and order separately. A site label or a different processing rate alone cannot decide membership. |
| A. Shared or independent | Distinguish a local specialization from a coincidentally identical business. | Give an unrelated laundry North's exact recipe. The copy and South can now be ranked in the wrong order by similarity to North. | Declare family membership. Record derivation separately if the organization claims it. Shared purpose and endpoints also fit the unrelated laundry. |
| B. Product rule | Distinguish domestic and commercial service. | One standard can direct commercial orders through inspection. Two independently maintained standards can yield the same two activity sequences. | Use a branch for a choice within the described work. Declare variants when the alternatives need independent selection. Both can coexist. |
| B. Waiver or deviation | Separate a permitted exception, a known breach and insufficient evidence. | Four stipulated cases give two complete activity sequences and one when inspection is invisible. Even a witnessed skip looks identical with and without a waiver. | Establish the applicable requirement, evidence of omission and authorization separately. Leave the verdict open when any decisive fact is missing. |
| C. Revision or intervention | Distinguish documenting existing inspection from introducing inspection. | Both edits add exactly the same task and edges. In the reference corpus, `wash_n_fold` v1 ends after payment and delivery, v2 after notification. The files establish a change in described scope. | Identify the revision. Require a separate claim about changed practice and check measurement boundaries before comparing baselines. |
| C. Scenario or deployment | Distinguish proposed, piloted, adopted and withdrawn work. | Riverside has two IDs at v1. Routing matches. Only timing fields differ on six nodes. The same proposal file fits all four deployment histories below. | Keep deployment scoped to population and time. A proposed scenario may be compared before anyone adopts it. |
| D. Discovery | Separate observed patterns from declared alternatives. | The same 39 simulated orders produce four, two or one sequence classes. The book model already describes both correction outcomes. | Record the observation rule with a count. Promote a pattern to a candidate by interpretation and to a family member by explicit decision. |
| E. Outsourcing | Distinguish customer service continuity from transfer of responsibility. | Changing the drying performer to a vendor changes the inventory and `dry.performed_by` with identical routing and endpoints. An internal reassignment could have the same shape. | Preserve performer and boundary. Establish accountability and any separately managed supplier process explicitly. Recheck whether internal drying time remains observable. |

## Two cases where the distinction matters

**What happened to inspection?** The controlled test uses an extra
commercial inspection. Domestic service, a waived commercial inspection
and an unauthorized commercial skip all yield wash, dry, fold, notify.
Performed inspection adds a fifth event. Remove the recorder's ability to
see that event and all four sequences coincide. A complete recording
can establish a skip only if it covers that inspection for that case.
A missing waiver record likewise leaves permission open unless the
authority record is known to be exhaustive.

In the separate book example, 330 mapped activity records contain **zero**
`packaging_check` events. The model has a decision with exits
`acceptable` and `correction_required`. A decision can summarize a
result without being a separately recorded activity. The log supplies
no basis for reporting 39 skipped checks.

Sort each order by work start in elapsed minutes, breaking ties by source
position. Retain only mapped activity IDs. Among orders with one wash and
dry there are 12 without correction and one with correction. With two of
each there are 22 and four respectively. Keep only the first wash and
first dry per order in this single-pass example and the split becomes
34 and five. Hide correction too and all 39 match. Times, load identities
and rework flags might still distinguish them. None of these counts
determines how many variants the business recognizes.

**When did the process change?** Suppose Riverside keeps the proposal on
file throughout. On Monday nobody uses it. On Tuesday one team tries it.
On Friday all teams adopt it, or the trial team returns to the earlier
practice. The proposal bytes, revision and family membership can stay
fixed throughout. Tuesday alone defeats a global current/proposed flag.
For an order on Tuesday we need the team, effective interval and relevant
decision. To know what actually happened we still need case evidence.

## Consequences for the language

Keep the [proposed ADR's](../adr/process_variants.md) resolution to one
ordinary process before analysis. Distinguish these questions at the
point where each becomes relevant.

- **Which description?** Retain the exact process and revision, including
  the occurrence and public boundary needed to attach evidence.
- **Which alternatives belong together?** Declare membership and an
  unambiguous selection in the portfolio. Treat lineage as an additional
  assertion. A family can include alternatives developed independently.
- **Which applied here?** Reference that revision from a scoped decision
  about intended use. Keep observed practice and authorization evidence
  separately attributable. A family default for opening a file carries
  no authority over an order.
- **Which cases look alike?** Derive groups from evidence under a named
  observation rule. Preserve the rule when comparing results.

A useful test for a separate `variant_id` is whether “South standard”
must retain its identity when it moves from one concrete process ID to
another, or when two selections temporarily share one revision. If so,
a stable selection key earns its place. These fixtures do not establish
that every process needs a second identifier.

**Recommendation for YB.** Keep the tree candidate. All five cases can
use relationships referring to descriptions and observations outside
the composition operators. No case here calls for a variant operator,
inheritance, a deployment engine or mandatory family metadata on a
standalone process. Preserve the references needed for later joins.
Changing the representation of work alone would leave the organizational
questions unanswered. This study does not settle the adequacy of trees
for concurrency, incomplete knowledge or refinement.

## Standardization and discovery

Process improvement teams need to surface variation before deciding which
differences to retain. A recurring workaround may reveal a better method.
A product requirement may justify keeping two methods. Compare outcomes,
customer needs and costs before choosing a standard and use later evidence
to check whether removing a difference helped.

Preserve three independent capabilities.

1. Describe work before anyone has collected observations.
2. Retain observations before a description exists, including activity
   that has no counterpart in the selected model.
3. Relate the two explicitly. Keep the original records, the target
   revision and occurrence, and any uncertainty in the correspondence.

Discovery can propose a pattern for investigation. Designating a revision
as standard work gives a team a reference for conformance questions. A
mismatch can expose a recording gap, an outdated description or a genuine
departure. Keep that judgment separate from the observation. This leaves
room for process mining without adding a variant operator or requiring
mining tools for YB.

**Practitioner feedback.** None collected. Ask a manager whether two sites
sharing a revision today need separate histories tomorrow. That answer
would inform the selection-key decision. [Study II](knowledge_omission_study.md) examines what follows from an
incomplete record.

## Reproduction

From FLO with the sibling lss4py book fixture available, run

```sh
python -m scripts.studies.process_identity_study ../lss4py | cmp - docs/design/semantic_studies/process_identity_study.json
```

The [script](../../../scripts/studies/process_identity_study.py) reuses the measurement
trial's checksum checks. The [saved result](process_identity_study.json)
contains the computed comparisons. The [unit tests](../../../tests/unit/test_process_identity_study.py)
exercise the models and projection logic without a sibling checkout.
