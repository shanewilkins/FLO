# What does a process have to tell its caller?

0.5.3 design experiment. The [compiler](../miniflo.py) and
[checks](../../../tests/unit/test_miniflo_experiment.py) are private trials.
The [current FLO contract](../../../docs/user_guide.md#flo-core-language) is unchanged.

**A result and a destination answer different questions.** In Wash & Fold,
the shop can ask whether the package needed correction even if both paths
send it to the same queue. In purchasing, two decisions can both say
"rejected" and require different responses. Neither a destination nor the
last decision's label reliably identifies the result of the whole process.

## Smallest interface tried

An ordinary use needs only `ref`. The next step follows. A caller can
redirect that single continuation with `next`. When the distinction matters,
a path inside the process can name a result with `return`. The caller
responds through `outcomes`, using the same empty path and sequence forms
as a decision. Read `return` as an observed or possible outcome of the work.
It creates no work, call stack or timed event.

```yaml
- ref: prepare
  outcomes:
    acceptable: []
    corrected: []
- queue: notification_queue
```

In the [full example](laundry.mini), packaging can be acceptable immediately.
The other path enters correction. Only completing correction yields
`corrected`. The simulated 5/39 frequency stays attached to the decision's
correction path. The rework marker stays on the returning edge. Naming the
result adds neither an inspection nor another count.

In [inspection](inspection.mini) an incoming check inside a choice and an
outgoing check use the same definition. Damage prompts repair at receipt and
repacking at shipment. Adding a parts check at receipt replaces exactly one
edge with two. Inlining that first use with the same occurrence ID preserves
the group index and parsed operational export. No parameters were needed.

## Three ways to fool a plausible comparison

1. **Swap acceptable and corrected.** The entire flat Wash & Fold export
   remains identical. The association between public result and internal path
   changes. Even a source step ID is insufficient when both outcomes leave
   the same decision. The group index therefore records the source and its
   outcome when applicable. Redirecting only the corrected response past the
   queue changes exactly one operational edge, preserving its evidence.
2. **Call both results rejected.** In [purchasing](../../../examples/reference/swimlane.flo)
   manager rejection ends in notification, while a budget rejection prompts
   revision. For a combined review, try public names such as `declined` and
   `revision_requested`. A compiler can preserve separate paths. Choosing
   those business meanings needs the process owner.
3. **Count incoming arrows at a reunion.** Start three required branches A,
   B and C. Redirect A straight to the end or into B. Two edges still reach
   the join. Both altered flat graphs pass current FLO export validation.
   The trial's structured parallel block rejects both, and checks that every
   member has a path to its own join. This establishes a structural property.
   It cannot guarantee eventual termination or prove observed loads reunited.

**Decision implication.** Compare both the operational model and the process
interfaces when claiming equivalent descriptions. Group ownership, result
bindings and their source paths must survive any exchange that promises to
preserve refinement. The existing flat export remains useful for narrower
questions. The experimental group index is not an agreed exchange format.

## Results across 18 entry models

Run from the FLO root. The first command repeats the original coverage checks.
The second reports the [boundary results](boundaries.json) separately.

```sh
.venv/bin/python scripts/experiments/miniflo_corpus.py | cmp - scripts/experiments/miniflo/results.json
.venv/bin/python scripts/experiments/miniflo_corpus.py --boundaries | cmp - scripts/experiments/miniflo/boundaries.json
.venv/bin/python -m pytest -q -n 0 tests/unit/test_miniflo_experiment.py
```

| Adjacent pairs | What the experiment showed |
|---:|---|
| 61 | One exit from the final member to the following step. Ordinary sequence sufficed. |
| 8 | One exit from the final member to a different destination. Named results worked. Caller `next` also reproduced the flat model. |
| 1 | In the [defect loop](../../../examples/reference/mpi_lms_theme_specimen.flo), success exits before the written correction step. Falling through enters correction. A named return worked. Restructuring the loop may avoid it. |
| 25 | Several destinations. Distinct named results preserved every outgoing relation without private jumps into the caller. |
| 22 | An external path bypassed the proposed entry. Both forms rejected it. |
| **117** | **95 preserved complete ordered operational source and agreed on inline and referenced group indexes.** |

The translator uses placeholder result names per outgoing edge to test
capacity. It cannot infer which paths mean the same thing. The eight
shorter alternatives were checked separately for operational equality.
They intentionally omit the synthetic public names. Counts include related
fixtures and describe this extraction strategy, not a minimum vocabulary.

**Flow can be local while evidence remains shared.** In one accepted pair,
the notification queue refers to `stage_collection.wait_time` inside the
extracted processing steps. Control flow no longer names private steps.
Evidence still does. Test moving the same use twice before deciding whether
that measurement needs a public name, an occurrence-qualified reference or
a different boundary. Never duplicate a contribution to hide a dependency.

## One authority per route

The trial compared local outcome labels and targets with explicit transitions
in composed v0.1 inputs. Of 22 local entries, 18 agree on destination under
the same label. Two triage entries in related showcase files disagree about
visiting the queue. Two local labels in the long-label stress example have
no corresponding explicit label, although both destinations occur. This
checks routing only. Equal destinations say nothing about equal evidence.

Preserve v0.1 precedence for baseline comparisons. For a new language,
reject competing authorities. MiniFLO disallows global transition lists,
duplicate YAML keys, unbound or extra public results and direct jumps across
process boundaries. Duplicate keys report both lines. Other errors mostly
identify a step. Source spans, editor repair and reader trials remain open.

## How the research changes the trial

Use the [ontological analysis of modeling grammars](https://aisel.aisnet.org/misq/vol35/iss1/6/)
as a way to ask four separate questions. The judgments below concern FLO.

| Risk | Counterexample | Design response to test |
|---|---|---|
| Redundancy | Two authorities for triage | State the route once and derive the views. |
| Overload | A destination stands for the reason work arrived | Preserve the result separately when the caller cares. |
| Deficit | A flat export loses the swapped result bindings | Exchange and compare a process interface alongside operational facts. |
| Excess | A mandatory named result for every ordinary sequence | Let simple composition supply the continuation. |

The [workflow patterns catalog](https://research.tue.nl/p/en/research-outputs/workflow-control-flow-patterns-a-revised-view)
suggests varying choice, synchronization, repetition and multiplicity
independently. The [BPMN inclusive join rule](https://www.omg.org/spec/BPMN/2.0.2/PDF#page=466)
illustrates the cost of reasoning about distant paths. Our three-arm test
concerns a simpler all-required join. It makes no claim about implementing
BPMN. The next harder case is an order with a variable number of loads.
Test which loads belong to that order and what establishes completion.
A fixed fork alone cannot supply either fact.
