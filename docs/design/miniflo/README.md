# How small can the FLO authoring language be?

0.5.3 experiment, outside the production grammar. Start with the complete
[Riverside example](riverside.mini) and [Wash & Fold example](laundry.mini).
Both can be compiled without access to their original fixtures.
The [public outcomes trial](boundaries.md) adds nested reuse, explicit
result bindings, route comparisons and parallel counterexamples.

**Result.** A process-first surface reproduced the operational facts of
16 of 18 entry models. Supporting two additional v0.1 distinctions recovered
the remaining two. Across all 18, 12 parsed exports matched exactly and six
differed in edge order alone. This is an expressiveness test. It cannot
establish a safe migration or reader comprehension.

## Run it

From FLO's configured environment, using trusted local inputs only:

```sh
.venv/bin/python scripts/experiments/miniflo.py docs/design/miniflo/riverside.mini
.venv/bin/python scripts/experiments/miniflo.py docs/design/miniflo/laundry.mini
out="$(mktemp -d)/models"
.venv/bin/python scripts/experiments/miniflo_corpus.py --out "$out"
.venv/bin/python -m pytest -n 0 -q tests/unit/test_miniflo_experiment.py
```

The [translator](../../../scripts/experiments/miniflo_corpus.py) resolves the 3 shared
fragments, uses v0.1 precedence for conflicting descriptions and writes
self-contained translations of 18 entries. It also saves a reference
extraction where possible. The [compiler](../../../scripts/experiments/miniflo.py)
receives only the experimental stream. It produces an explicit operational
model for public FLO validation/export and a separate group index. No
original graph, edge ordering table or lookup of old evidence is supplied
to the compiler. [Results by fixture](results.json) include weakened
alternatives and failed extraction attempts.

## What the author learns

The first YAML document describes the root. Each additional document names
a process. A process without internal steps describes work. A process with
steps names their combination and contributes no extra work. Use `ref` to
describe that combination elsewhere. An explicit occurrence ID qualifies
local identities for reuse. Unknown and recursive references fail.

```yaml
process: intake
name: Intake
steps:
  - start: arrival
  - ref: check_packet
  - end: complete
---
process: check_packet
steps:
  - process: review
  - decision: ready
    outcomes:
      'yes': []
      'no':
        - process: clarify
          next:
            target: review
            rework: {}
```

Order supplies ordinary continuation. An empty outcome supplies no
additional work. An outcome can contain steps, name a destination or carry
edge evidence. An explicit `next` can add evidence alone or redirect work.
A return crosses an existing path. Referencing the process again would
introduce another occurrence or a recursive definition.

## What bought coverage?

Stages are cumulative and order dependent. They count the forms needed by
these translations, not the theoretical minimum for all possible rewrites.

| Stage | Capability added | Cumulative entries |
|---|---|---:|
| 0 | Process, sequence, explicit boundaries, inline grouping and references | 1 |
| 1 | Evaluated choice with named outcomes | 2 |
| 2 | Waiting as a queue | 4 |
| 3 | Explicit nonsequential continuation | 5 |
| 4 | Evidence on relationships, including handoff and rework | 12 |
| 5 | Structured parallel paths and reunion | 16 |
| 6 | Preserve the separate wait kind | 16 |
| 7 | Preserve an operational subprocess parent | 18 |

Existing domain descriptors, IDs, lanes, quantities, measurement profiles,
extensions and names remain available. This experiment simplifies structure.
It does not claim six words suffice for all metadata. It tests display
defaults while continuing to require explicit analytical selection.

## Where smaller alternatives break

- **Choice.** Turning decisions into ordinary tasks and dropping outcome
  names invalidated all 12 affected entries. The same two destinations can
  express different business conditions.
- **Reunion.** Replacing both-required paths with a decision and an ordinary
  task yielded four valid but different models. A graph with two arrows
  cannot say whether one or both are required. One parallel block can own
  both boundaries. The prototype retains each endpoint's ID, name and
  handoffs. Only paired, contiguous, single-task arms were auto-translated.
- **Relationships.** Removing edge evidence changed all 11 affected models.
  Replacing exceptional ordinary destinations with adjacency changed all
  11 affected models. Both trials still validated. Keep destination and
  reason independent. Neither a cycle nor a lane change proves its purpose.
- **Waiting.** Substituting work for waiting changed eight models and
  invalidated one. Replacing wait with queue changed both cookie exports.
  Keep both. A queue before work and a hold during processing suggest
  different improvements. Both cookies also need parent work, so the
  unchanged stage 6 count cannot measure the value of that distinction.
  See the [economy tests](../language/language_economy.md#count-things-separately).
- **Parent work.** Both cookie entries share one process fragment. Pure
  grouping removes prep_subprocess and wet_mix_subprocess as work nodes.
  The hierarchy survives, but their operational identities and child links
  change. We cannot infer whether the original author intended extra work.
  Ask whether the parent can occur or be measured independently. Retain
  compatibility until that question is answered.
- **Order.** The six differences arise from emitting edges alongside their
  source rather than preserving the old serialization order. The comparator
  sorts full edge records with duplicates intact only for diagnosis. Preserve
  this distinction for revision hashes, diagnostics and deterministic artifacts.

## How far does extraction go?

For every adjacent pair of top-level expressions excluding start and end,
the runner tries both an inline group and a separate reference. It compares
the lowered source to the flat case and compares the two group indexes.

| Result | Pairs | Interpretation |
|---|---:|---|
| One external destination | 70 | 61 ordinary, eight redirected with next, one early return |
| Several external destinations | 25 | Preserved by binding public results at the caller |
| Incoming edge bypasses the first member | 22 | Both spellings rejected the proposed boundary |

The 95 successful extractions establish a local equivalence, not universal
substitutability. A single destination can still have multiple exits. Of
the 22 rejected pairs, AP17's receive + review is particularly informative.
Documents return straight to review. Grouping those two activities would
hide an entrance. Moving the boundary to include review, decision and
clarification instead keeps the return internal. The runnable AP17 example
matches every original export field, including edge order.

In Wash & Fold the correction activities are separated from the decision
in the original declaration order. The hand-authored alternative nests
them on the correction route. It preserves the full node and edge multisets
including the simulated frequency and corrected return, but changes node
and edge order. This additional example is separate from the 18 translations.

## What remains open

Prefer one process construct plus references. Keep selection, concurrency,
waiting and relationship evidence semantically distinct. The
[boundary tests](boundaries.md) isolate control flow. The [measurement trial](measurement_scope.md)
checks the cross-boundary wait reference and retained whole observations. Keep the 22 bypasses as negative
controls. The goal is constructive closure. There is no target extraction
percentage.

The working subset does not settle generic dispatch, system tasks, multiple
entry ports, arbitrary parallel networks, group
measurement selection, general scope resolution, file discovery or migration
of comments and provenance. The probe is for well-formed trusted fixtures,
with duplicate-key checks and limited diagnostics. The group index is
experimental and has not passed the LSS4PY exchange gate. No renderer or
production source contract changed.
