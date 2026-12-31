# One process, two ways to describe it

Experimental language sketches for the [0.5.3 sprint](../../../.roadmap/issues/backlog/2652e34b-flo-0-5-3-language-decision-sprint.md).
The YAML files here are inputs to a [research script](../ref_experiment.py).
They are not valid standalone FLO documents.

**Candidate rule.** Describe work where it is used, or give the description
a name and use `ref`. Both forms establish the same process boundary. Moving
the description must preserve operational identities, membership, paths and
evidence. A reference adds no activity. Additional work remains an explicit step.

## What the author sees

For [Wash & Fold](laundry.yaml) try a mixture. Keep the ordinary sequence
visible. Give the part with correction logic a separate description.

```yaml
steps:
  - start
  - process: receive
    steps: [dropoff, sort_tag]
  - wash_release_queue
  - process: clean
    steps: [wash, dry]
  - ref: prepare
  - notification_queue
  - process: notify_customer
    steps: [stage, notify]
  - end

definitions:
  prepare:
    - fold_package
    - decision: packaging_check
      outcomes:
        pass: []
        fail:
          - process: correction
            steps: [correction_queue, fold_correction]
```

Both paths continue to the notification queue. The empty list means no
additional activity on that route. An absent definition is an error. The
internal fail transition retains the 5/39 incidence and the correction
return remains distinct. No caller bindings are required. In reader trials
ask whether people understand the empty list and can locate the frequency.

In [Riverside AP17](riverside.yaml), incomplete packets require clarification
and **return to review**. A reference to the enclosing definition would
confuse an operational cycle with recursive expansion. The probe instead
uses an explicit local return. The observed administrative completion keeps
its original target ID. The handoff and rework annotations come from the
fixture. This exercises model structure only, not the Box 3 course rerun.

In [inspection](inspection.yaml), damage changes the caller's next action.

```yaml
- ref: inspect
  id: incoming
  outcomes:
    acceptable: []
    damaged: [repair]
- store
- ref: inspect
  id: outgoing
  outcomes:
    acceptable: []
    damaged: [repack]
```

Each inspection exposes the same alternatives. The caller decides what
follows each. This difference requires no parameters. The repair belongs
to the receiving process, outside inspection. The caller need not know
which internal step detected the damage.

## Tests and results

From FLO, using the [pinned checkout](../washnfold/washnfold_control.md), run

```sh
out="$(mktemp -d)/variants"
.venv/bin/python scripts/experiments/ref_experiment.py ../lss4py --out "$out"
ls "$out"
```

| Example | Nodes | Edges | Groups | Inline / ref / mixed |
|---|---:|---:|---:|---|
| Wash & Fold | 14 | 14 | 5 | All passed |
| Riverside AP17 | 8 | 8 | 2 | All passed |
| Two inspections | 10 | 11 | 2 | All passed |

For each case the script serialized and read all three forms, expanded
them and extracted named definitions again. Extraction recovered the
original outline. Entry IDs and member sets agreed for each named group.
The resolver derived leaf IDs, connections and outcome names from the
outline. They matched the independent graph before enrichment. The script
then restored source order, leaf records and edge annotations from the
original model by ID and unique source/target/outcome triple. The resulting
public FLO exports matched the controls as parsed JSON.

The plain scalar leaves above are shorthand for fixture records. The
experiment does not settle authoring of detailed records, duplicate parallel
edge identities, visibility across files or a portable grouping schema.
Because the three forms are mechanically related, the results demonstrate
semantic feasibility, not which form readers prefer. No hierarchy was
round-tripped through lss4py. The [joint gate](../../../docs/research/formal_semantics.md#yellow-belt-continuity-checks)
remains open.

## Two limits that matter for the ADR

1. **Introducing reuse must not change old evidence keys.** A use without
   an explicit occurrence ID preserves existing leaf identities. Adding a
   second, explicitly named use preserved the first group's membership.
   Two unnamed uses failed. The experimental prefix (for example
   `outgoing__verify`) is only a convenient encoding. Test collisions,
   cross-references and migration before standardizing names. Adding an ID
   to an existing unqualified use can itself change keys.
2. **Inlining can create a fork.** After inlining both inspections, the
   experiment added weighing only to dispatch. Extraction refused to merge
   the different bodies under one name. Giving dispatch its own definition
   preserved weighing only there. When the difference is what happens
   *after* an outcome, use the caller's outcome routes. When the work itself
   changes, describe that difference explicitly.

Other negative controls rejected missing definitions, reference cycles,
duplicate unnamed uses, incomplete outcome bindings and a parameter block.

## Recommendation against the desiderata

- **Usefulness.** Keep a single concept of compound work. Derive membership
  for views and stable leaf paths for analysis. Preserve ordinary continuation
  and allow explicit outcomes only where the enclosing process needs them.
- **Ease.** Teach inline sequence first, then extract Prepare order to teach
  `ref`. Compare the mixed and fully inline examples with readers before
  choosing defaults. Reserve explicit occurrence IDs for disambiguation.
- **Teaching and management.** Ask learners which facts change when moving
  detail, changing a destination or adding work. Keep definition, designed
  use and observed occurrence distinct. Real evidence selection, conflicting
  parent/child measurements and repeat-use analytical mappings remain open.

Test the next proposal against a mixed-resolution observation and against
a single-use extraction with cross-step waiting references. Revisit
user-defined fields and parameters during Green Belt planning. An annotation
on an order and a value that changes the behavior of a definition are
different needs. Neither is required by these examples.
