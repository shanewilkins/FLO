# Which parts of FLO earn their place?

Experimental evidence for the [language decision](../../.roadmap/issues/backlog/2652e34b-flo-0-5-3-language-decision-sprint.md).
The [core specification](../../docs/user_guide.md#flo-core-language) still governs v0.1.
No aliases, defaults or removals below have been adopted.

**First candidate for removal: the rule that adding a transitions list
changes the interpretation of every step.** It creates a second account of
the process that can contradict what the reader sees next to the work.

## Count things separately

Score [the three kinds of economy](../../docs/white_paper.md#three-kinds-of-economy)
independently. This vocabulary audit covers concepts and expression.
The [semantic studies](../../.roadmap/issues/backlog/2652e34b-flo-0-5-3-language-decision-sprint.md#semantic-decision-studies)
assess mathematical economy by examining the interpretation rules.

| Candidate change | Conceptual economy | Economy of expression |
|---|---|---|
| Use the same process construct at every scale | Gains if one composition rule works recursively | May leave the amount of source unchanged |
| Give routing a single authority | Removes a precedence rule | Removes repeated destinations where authors specify the route twice |
| Omit a predictable field such as `kind: task` | The classification survives. A default may add a rule. | Saves a repeated declaration |
| Merge values of one enumeration | The category and its rules may survive intact | A smaller vocabulary can force authors to explain the lost distinction in prose |

For instance, ten minutes before an available load can enter a busy washer
and ten minutes of required soaking call for different investigations.
Keep `queue` and `wait` distinct even when both use the same duration
field. This follows the [domain taxonomy](../../docs/user_guide.md#flo-core-language).
A duration alone cannot determine which happened. Conversely, two competing
ways to declare the same route impose a precedence rule on every reader.

The [source schema](../../schema/flo_source.json) names 72 distinct properties.
Of these, 41 occur on the document, process, step or transition. The other 31
only appear inside supporting records. There are 11 step kinds, which are
values of a field. Adding those figures would conflate different categories.
The count excludes arbitrary IDs, group keys, named results, outcome names,
open annotation keys and the internal vocabulary of render settings.

The [inventory](data/language_economy.json) gives each property as
`[occurrences, files, schema owners]`. The 21 physical reference files
include three fragments. Counting authored typed fields once per file of
origin finds 58 distinct names used and 183 step declarations, including
88 tasks. These examples overlap and include deliberate stress tests.
They measure the maintained teaching surface, not practitioner demand.

Fourteen names were absent. Review by reason before proposing removal.

- `branch`, `mode`, `policy`, `eligible_resources`, `route`, `routes`:
  add a dispatch example before deciding whether selection and evaluated
  decisions deserve separate notation. An unknown policy must stay unknown.
- `business_units`, `render`, `subprocess_parent`: consider placing
  organization and display settings outside the first lesson. Test deriving
  parent links from nesting before removing explicit membership.
- `canonical_value`, `canonical_unit`, `lead_time`, `note`, `parameters`:
  test specialized evidence independently. Statistical method parameters
  are already supported and differ from future process arguments.

## What happened when we took things away?

Run the [audit](language_economy.py) from the FLO root with
`.venv/bin/python scripts/experiments/language_economy.py`. It expands includes for
18 entry models. Shared fragments therefore contribute to multiple models
in the tests below. Equality means parsed public JSON including list order.
It does not imply equal rendering, source provenance or analytical acceptance.

| Trial | Observed | Design implication |
|---|---|---|
| Rewrite the single-file include as a one-element includes list | Same export for the one affected entry | Prefer one list form for file composition. Do not confuse file merging with using a process. |
| Delete local choices where explicit transitions exist | 11 declarations in eight models removed without changing any export | Eliminate competing descriptions. Flag conflicts before migrating. |
| Delete all explicit transition lists | Of 15 models, three identical, nine invalid, three valid but different | Blanket deletion is unsafe. A valid result alone proves too little. |
| Derive plain adjacency and retain all outgoing edges at exceptional sources | 62 of 178 authored edges remain across composed models. Ten exact exports, five with only edge ordering changed | Trial local control with explicit exceptions. Keep metadata and multiple edges. Resolve ordering before adoption. |
| Omit ordinary task kind, method equal to result key and primary for a single result, then restore before validation | All 18 identical. Across physical files these account for 88, 223 and 103 declarations respectively | 414 repeated field occurrences are candidates for reduction. This does not remove 414 concepts. |
| Replace wait with queue | Both cookie entry exports changed because they share a wait step | Similar timing treatment does not license a silent rewrite of kind or downstream identity. |

### Routing is the largest conceptual opportunity

The [showcase decision](../../examples/reference/sppm_feature_showcase.flo#L45)
sends a complete request to `process` locally. Its
[explicit transition](../../examples/reference/sppm_feature_showcase.flo#L283)
sends it to `process_queue`. The wrapped example repeats the disagreement.
A third stress fixture uses different outcome names for the same destinations.
In a controlled AP17 edit, redirecting the local yes answer to request
documents had **no effect** on the exported process. The explicit list wins
under current rules. A person reading or correcting the local text can
reasonably expect the opposite.

Test a replacement rule: each step describes its outgoing flow once.
Ordinary sequence is implicit. A local decision or explicit destination
replaces the default only for that step. An annotated handoff or return is
never discarded even when the destination is adjacent. Preserve the ability
to describe irregular paths, parallelism and deliberately absent edges.
Reject competing accounts of the same source and point to both declarations.
Migration must compare the compiled graph before and after, including edge
order, identifiers and evidence. Keep explicit graphs available until the
new form passes that test.

The experiment compresses the existing edge list into per-source exceptions,
then expands in step order. It does not implement a new parser. Five changed
orders matter for stable artifacts and any consumer referring to edge ordinals.
The FLO Wash & Fold teaching example needs four explicit edges at three
sources. The two outcomes, continuation after notification and correction
return survive. The separate lss4py control still needs its own verification.

### Second trial: can the author omit the global transition list entirely?

The [local routing probe](local_flow_experiment.py) produced two
experimental spellings from every composed model with an explicit list.
Generate the examples outside the source tree with

```sh
out="$(mktemp -d)/models"
.venv/bin/python scripts/experiments/local_flow_experiment.py --out "$out"
diff -u "$out/ap17-intake.yaml" "$out/ap17-intake-local.yaml"
```

Both spellings are private to the probe. Never feed these generated models
directly to v0.1. A partial top-level list would replace all implicit flow.

| Across 15 composed models | Plain adjacency | Local named choices | Other explicit edges | Global list entries |
|---|---:|---:|---:|---:|
| Current explicit lists | 0 | 0 effective | 178 | 178 |
| Sparse global exceptions | 116 | 28 | 34 | 34 |
| Local exceptions | 116 | 28 | 34 | 0 |

Both experimental forms yielded identical exports to each other. Relative
to today's controls the same five ordering differences remain. No routing
fact vanished. The last spelling removes the need to repeat the source ID.

For example, AP17 needs two explicitly annotated transfers and a return.
Its decision stays local. Here is an excerpt with context fields omitted.

```yaml
- id: packet_complete
  kind: decision
  outcomes:
    'yes': administrative_completion
    'no': request_documents
- id: request_documents
  kind: task
  transitions:
    - target: supply_documents
      handoff: {type: information}
- id: supply_documents
  kind: task
  transitions:
    - target: review_packet
      label: Return to review
      rework: {}
```

The probe reported competing declarations in all eight affected models,
including the two source paths in each first conflict. For comparison it
then deliberately used today's compiled routing as the conversion baseline.
This cannot tell us which route the author intended.

- Inserting verify after receive_order changed only the two adjacent links.
- Redirecting the return to receive_order and revising its label changed
  only that edge, preserving the rework object.
- Inserting verify after request_documents left the explicit handoff aimed
  at supply_documents. Validation rejected the unreachable insert. Bypassing
  request_documents in the decision likewise stranded it and failed.

Prefer testing the local-only form with readers. It avoids a second place
to search. The sparse global variant still requires scanning the entire
file. Before considering replacement, test deliberate empty transitions,
generic routes, unusual joins, invalid local keys and duplicate paths. The
probe assumes valid reference inputs, flattens includes and nesting, and
does not implement production source diagnostics. A migration must also
decide whether each adjacent edge should follow future insertions or stay
pinned to a destination. The original graph alone cannot settle that intent.

### Repetition in evidence has two different causes

In this corpus all 223 method names equal their result keys. A synthetic
result named `typical` calculated using `mean` is valid. Treating `typical`
as a method fails. Permit omission only for known matching method keys in
a trial. A sole result can identify the display selection today, but adding
a second result must require an explicit choice. Compare with assisted
authoring that writes the explicit fields for the user.

All 127 reference profiles select an analytical input. The separate governed
book control deliberately leaves it out. An experiment that copied the display
choice into analysis changed the export. Never assume display implies permission
to calculate. Keep basis, method, sample unit, cohort, frequency denominator,
observation window and evidence reference available. Do not equate missing
measurements with zero.

## Other machinery worth challenging

| Existing machinery | Candidate simplification | Counterexample or test before removal |
|---|---|---|
| `spec_version`, process `version`, `id`, `name` | Let templates supply format version and assist with stable IDs | A revision, a renamed step and a language upgrade are independent events. |
| `start`, `end` | Let an ordinary sequence imply its boundaries | 13 of 37 composed boundary occurrences have fields beyond ID, kind and name. One model has multiple ends. Preserve event mappings, boundary labels and responsibility. |
| `kind: task`, `system_task` | Treat otherwise unmarked ordinary work as a task | A forgotten decision kind or misspelled key must fail rather than silently becoming work. Test the system performer distinction. |
| `queue`, `wait`, `wait_time`, `ref` | Keep queue and hold distinct. Test how readers recognize shared timing evidence | A state and evidence attached to work are different. A shared wait reference prevents double counting. Check existing diagnostics and partner kind support. |
| `subprocess`, `subprocess_parent` | Use process descriptions and derive containment | Existing parents can represent additional measured work. Maintain that capability and account for noncontiguous members. |
| `parallel_split`, `parallel_join` | Try a structured parallel block | Test partial joins, cross-boundary returns and unknown concurrency. Order/load membership alone does not imply parallel execution. |
| `lanes`, `lane`, `performed_by`, `owner`, `handoff` | Suggest lanes from roles as a view | Multiple performers, accountable owners and transfers within one lane disprove automatic equivalence. |
| `items`, `resources`, `locations`, `consumes`, `produces`, `uses`, `location` | Keep entity catalogs separate from the first reading of the flow | A consumed item, reusable tool and workplace support different questions. Test whether catalog extraction preserves references. |
| `extensions`, `render`, quantities and evidence | Move optional detail to a companion view or authoring tool | Preserve durable exchange and reproducible book artifacts. A shorter source that requires two places to correct one fact is a loss. |

## Challenge the proposed vocabulary too

The [reference experiment](ref_experiment/README.md) now also emits a
`-minimal.yaml` variant for every case. All nine restored their original
outlines exactly. The trial makes three substitutions.

- Use repeated `process` declarations instead of a `definitions` dictionary.
  First document selects the root. Declaration order now matters, and
  duplicate identities must fail. Compare an explicit entry file next.
- Use `outcomes` for a list of possible results and a mapping of responses
  instead of adding `exits`. The reader must learn two shapes. Test whether
  this saves a concept or only a word.
- Use `target` for an existing destination instead of adding `return_to`.
  Retain an explicit correction relation. A cycle alone never proves rework.

Keep `ref` distinct from a jump. FLO already uses `ref` inside waiting
evidence. A process reference and an evidence reference both resolve a
name, but their allowed destinations and effects differ. Test mistaken
cross-uses and diagnostics before adopting the shared spelling.

## Decision order

1. Compare one-authority routing with explicit graphs on AP17 and the
   showcase. Ask a reader to predict which line changes the queue and repair it.
2. Compare the three omission rules with an editor that generates explicit
   source. Measure incorrect predictions after adding a second result,
   inserting a step and forgetting a kind.
3. Compare minimal and original process declarations on all three examples.
   Record unassisted comprehension, unrelated edits and diagnostic quality.
4. Review terminology against the book and the [accepted taxonomy](../../docs/language_specification.md).
   Any actual removal needs a migration, contract changes and downstream tests.
