# Prepare order at two resolutions

Proposed direction for the [0.5.3 decision](../../.roadmap/issues/backlog/2652e34b-flo-0-5-3-language-decision-sprint.md).
Use a **named region** for Yellow Belt. Preserve a boundary that could
later support a separate definition. Keep an explicit activity for real
additional work. No production syntax or exchange change is implied.

## What is being named?

Follow the [frozen book model](washnfold/washnfold_control.md) from Dry. Both orders
enter at fold_package. Both leave for notification_queue.

| Path | Inside Prepare order | Crossing back to ordinary flow |
|---|---|---|
| Acceptable | fold_package → packaging_check | pass, labeled Yes |
| Needs correction | fold_package → packaging_check → correction_queue → fold_correction | Corrected package rejoins flow, marked rework |

The fail edge **inside** the boundary owns the simulated 5 of 39 frequency.
The corrected exit carries an empty rework object. Collapsing both exits
to one pair of endpoint IDs would hide the distinction. An overview needs
a way to find the internal evidence without copying incidence to the return.
There is no additional inspection after correction.

## Three ways to say it

These are abbreviated authoring examples. Only A uses current FLO fields.
The experiment derives the examples from the same source, retaining all
evidence. B and C are conceptual spellings of the experimental structures.

### A. Perform additional work

```yaml
- {id: prepare, kind: subprocess, name: Prepare order}
- {id: fold_package, kind: task, subprocess_parent: prepare}
```

Route dry → prepare → fold_package and assign all four children. This makes
sense if an attendant actually performs separate preparation. An author
must then explain what that extra activity is. The [timing probe](../../docs/research/formal_semantics.md#process-refinement-and-composition)
shows why merely omitting its duration is insufficient.

### B. Name work already described

```yaml
region: prepare
name: Prepare order
members: [fold_package, packaging_check, correction_queue, fold_correction]
```

Leave the operational steps and paths alone. Derive entry and exits from
crossing transitions. This is inexpensive to introduce into an existing map.
Membership can drift if an author adds a step but forgets to include it.
Test an inline spelling next so authors can see the extent of the group.
The underlying semantics can stay the same.

### C. Use a separately defined process

```yaml
use: preparation
id: prepare
bindings:
  accepted: notification_queue
  corrected: notification_queue
```

The definition owns the four steps, internal edges, entry and exit meaning.
The enclosing process binds destinations. This supports a concise parent
story. Understanding correction requires looking up the definition. The
experiment handles one use. Two uses would require distinguishing local
identity, occurrence identity and the observation mapped to each.

## Comparison against the desiderata

Pass and fail apply to the specific probe. Unknown means no supporting test.
Effort and readability judgments are hypotheses for reader review.

| Criterion | A — work parent | B — region | C — reference |
|---|---|---|---|
| Naming adds no work | Fail. 15 nodes and 15 edges versus 14 and 14 | Pass. No new visit | Pass. No visit after expansion |
| Preserve ordinary and corrected routes | Pass with an extra entry visit | Pass. Two crossings in the overview | Pass. Two exit bindings |
| Reject an undeclared second entry when hiding detail | Fail under the proposed rule. Current containment permits it | Pass using proposed validator | Pass using the same validator |
| Preserve nested choice and explicit handoff | Pass with extra parent | Pass | Pass |
| Keep local label edits local | Pass with child IDs unchanged | Pass. Same overview | Pass. Same caller |
| Add internal choice without caller changes | No separate caller to protect | Pass for overview crossings | Pass for caller after separating source order |
| Preserve original measurement contributions | Extra work makes equivalence unsafe | Pass for unchanged flat inputs | Pass for expanded flat inputs |
| Retain grouping through current partner exchange | Fail. Adapter rejects hierarchy | Unknown. Side data requires a contract | Unknown. Expansion alone loses the definition |
| Prove 39-order grouped equivalence | Unknown | Unknown | Unknown |
| Teachability and uncoached repair | Unknown | Unknown | Unknown |
| Migration effort for this example | Four parent links, additional node and rerouted entry | One membership declaration | Extract body, name exits and bind use |
| Reuse and general closure | Unknown | Unknown | Unknown. Only one use tested |

All three preserve existing work-unit fields. None establishes when two loads
are ready to reunite, allocates a combined measurement, proves recursive
substitution or solves process versioning. A nested decision is weaker than
a separately nested region. No scores for those capabilities are inferred.

## Reproduce and challenge the result

With the trusted checkouts described in the [control](washnfold/washnfold_control.md),
run from FLO. The output directory must be new.

```sh
.venv/bin/python scripts/experiments/prepare_order_experiment.py ../lss4py --out "$(mktemp -d)/cases"
```

The [probe](prepare_order_experiment.py) verifies the frozen
export, then tests the original, a changed folding label and a synthetic
choice inside the correction route. The added direct route carries a
responsibility handoff. For A, removing just the added parent, links and
entry detour reproduces each corresponding export. For B, the full model
is retained beside the region. Its unchanged export is expected by
construction. The meaningful checks are contraction, distinct exits and
entry validation. For C, expansion from the extracted data alone restores
the corresponding full export, including order, evidence and identifiers.

A first C prototype leaked global step positions into the caller. Adding
the internal choice renumbered an unrelated end step. Keeping source order
separate from both definitions fixed this. Array positions in the probe
are local reconstruction aids, never durable observation identities.

In a separate negative case, an outside decision jumps to fold_correction.
FLO accepts the explicit flow with A, bypassing prepare. Both prototypes
report `transitions[15].target` before hiding the detail. A production
diagnostic should point to that field in the author's source, name the
region and offer to keep the path visible or declare an entry. The valid
irregular process must remain describable.

## Decision still needed

B is the smallest demonstrated change for naming existing work. Prefer C
if independent ownership or repeated use becomes necessary and readers
can trace the connection. Test membership drift, nested regions, reader
comprehension and evidence selection before settling syntax. Verify real
projection restoration with lss4py before claiming YB-AC2. This test never
passes a stripped or relabelled export off as a supported grouped model.
