# Compiler and analysis

The released compiler validates the [source contract](../user_guide.md) before constructing the canonical model.
Analysis consumes that model.

## Rewrite pipeline

The [compiler design](adr/semantic_representation.md) defines the target for [S1](../language_specification.md) and later extensions.
A private operation receives UTF-8 source and a source identifier.

1. Read the stream into located syntax, retaining duplicate keys until checked.
2. Check source shapes and construct the abstract syntax tree.
3. Index definitions, bind references and check cycles in specification order.
4. Produce a checked semantic model with shared definitions and distinct uses.
5. Derive only the requested projection, starting with the [S1 test observations](../../tests/fixtures/compiler/s1/README.md).

Report failures in deterministic order using stable codes, severity, primary and related spans, structured arguments, explanatory text and optional guidance.
Use the same diagnostics across Rust, Python and future CLI consumers.
Keep file selection, output formatting and logging in the host.

## Private boundary queries

The strict S1 entry point continues to check the original subset.
The next increment adds `compile_revision(file, source, revision)` in Rust.
The caller supplies a nonempty snapshot identifier and must change it when assigning a new revision.
No document field or filename is used to guess it.
A lookup requires both that identifier and a root-qualified use path.
An unresolved path or stale revision returns no boundary.
A successful lookup describes a structural use and makes no claim about whether it ran.

For the private Python wheel, the equivalent query uses the following calling convention.

```python
import json
from pathlib import Path
from flo_s1_trial import compile_revision

source = Path("tests/fixtures/compiler/boundaries/manufacture.flo")
result = compile_revision(source.read_text(), source.name, "factory-v1")
inspection = json.loads(result.boundary_json("factory-v1", "manufacture/incoming"))
assert inspection["inputs"][0]["item"]["name"] == "component"
```

The [manufacturing case](../../tests/fixtures/compiler/boundaries/manufacture.flo) reuses the same inspection definition.
At each use, the compiler substitutes caller names only for declared input and output roles.
Each query follows the requested path through shared definitions, carrying resolved names down the path.
The private findings of the two inspections have different enclosing uses.
The [laundry case](../../tests/fixtures/compiler/boundaries/prepare.flo) shows how a matching start or end event can be shared down an inline chain.
A reference starts its own event scope.

The checker summarizes item constraints in dependency order before checking callers.
It checks explicit sharing after defaulting unbound roles.
The [collision case](../../tests/fixtures/compiler/boundaries/collision.flo) reports the conflicting outputs and their common target.
Item declarations can describe material, information, collections and Boolean or categorical properties.
Property tests, requirement inheritance, runtime visits and cross-revision evidence transfer remain outside this increment.
The query projection and diagnostic codes are private trial interfaces.

## Private structured control

The [control binder](../../crates/flo-compiler/src/control.rs) resolves each transfer to its enclosing process declaration.
A handler at a reference belongs to the caller.
Inside a parallel arm only a nested process can introduce a new return or repeat scope.
Every branch participates in reference, cycle and binding checks even when a particular trace skips it.

Use `compile_revision` for this increment.
The [retry fixture](../../tests/fixtures/compiler/control/retry.flo) is the nested inspection example from [the specification](../language_specification.md#when-do-we-fold-the-clothes-again).
With the private wheel installed, run the following from the repository root.

```python
import json
from pathlib import Path
from flo_s1_trial import compile_revision

source = Path("tests/fixtures/compiler/control/retry.flo")
model = compile_revision(source.read_text(), source.name, "retry-v1")
plan = json.loads(model.control_json())
trace = json.loads(model.trace_json({
    "prepare/inspect_package/check": ["inconclusive", "defective", "acceptable"]
}))
assert trace["status"] == "complete"
assert [e["path"] for e in trace["events"] if e["kind"] == "repeat"] == [
    "prepare/inspect_package", "prepare"
]
```

The plan lists definitions once in file order.
A reference targets a zero-based table index.
The plan preserves decision alternatives separately from handler tables and identifies transfer owners by declaration position.
Only explicit returns populate a definition’s result list.
A bare call retains the returned label in the trace.
An explicit handler table must cover the complete public result set.

The trace is a bounded example of possible behavior under supplied findings.
It assumes ordinary completion of each atomic step it reaches.
Missing findings yield `awaiting_finding`, while a finding absent from the decision raises an error.
Unknown and blocked routes stop without producing a result or completing an arm.
Each parallel arm has its own ordered event list.
A single join follows only when all arms finish.
The trace records previous passes and rework annotations without constructing timestamps or observed visits.

Private path segments `@case:label`, `@result:label` and `@arm:1` distinguish alternatives, caller handlers and one-based arm positions.
These addresses are internal to the snapshot.
The trial accepts at least two nonempty arms, an optional named join and empty maps for rework annotations.
The trace defaults to 1,000 step visits from Python, caps requests at 10,000 and stops beyond 64 nesting levels.
A `limit` status describes the probe budget and carries no conclusion about the process.

## Released implementation

The remaining sections describe released behavior.

- [Static Analysis](#static-analysis)
- [Measurement Projection And Analysis Selection](#measurement-projection-and-analysis-selection)
- [Observed Branch And Rework Frequency](#observed-branch-and-rework-frequency)
- [Consistent diagnostic delivery](#consistent-diagnostic-delivery)

The [quantity validation decision](adr/quantity_validation_and_units.md) explains the shared conversion implementation.

## Static Analysis

This specification defines deterministic analysis derived from validated
canonical FLO IR. Static analysis describes the authored model; it does not
execute, simulate, schedule, or statistically infer process behavior.

### Structural analysis

The structural result is versioned as `0.1` and reports designed process
structure without telemetry:

- explicit handoff edges, including declared type and endpoint lanes;
- unmarked cross-lane edges as separately labeled handoff candidates, never as
  canonical handoffs;
- explicit rework edges, preserving their structured evidence;
- topology-derived cyclic regions, self-loops, and their canonical internal,
  entry and exit transitions;
- deterministic non-rework start-to-end paths with node, edge, and interior
  step counts; and
- every node's canonical kind, declared Lean `value_class`, aggregate counts,
  and IDs of classifiable work steps without a declared value class.

Path length means edge count. Structural analysis also publishes node and
interior-step counts so consumers do not need to guess which convention was
used. Identified rework edges are excluded from path enumeration because one
traversal is not an iteration policy. The initial analyzer refuses to report
path lengths when remaining non-rework flow is cyclic, uses parallel
split/join semantics, lacks valid start/end boundaries, has no complete path,
or exceeds 256 paths. Other structural findings remain available.

Handoff candidates and cyclic regions are analysis findings, not mutations of
canonical process semantics. Node declaration order does not establish a cycle
or imply rework. Only supplied rework relations classify transitions as rework. Identical validated IR produces byte-identical
sorted JSON, and analysis never mutates the input.

### Cycle-region contract

Structural and model inspection expose `cycle_regions` as a deterministic list
of maximal cyclic strongly connected components (SCCs). A singleton is included
only when it has a self-loop. Overlapping/nested cycles within the same SCC form
one region; individual simple cycles are not enumerated.

Each region has sorted `node_ids`, sorted `self_loop_node_ids`, and
`internal_edges`, `entry_edges`, `exit_edges`. Edge records retain every
canonical field and supplied evidence, including IDs, outcomes, routes, labels,
handoff/rework and extensions; parallel transitions remain distinct. An edge
between regions appears in the source region's exits and target region's
entries. No ordinal or synthetic cycle ID is exposed, so equivalent declaration
orders produce the same JSON. Result serialization detaches evidence from IR.

`structure-cycle-region` is informational, one per region. It replaces the
source-order `structure-ambiguous-backward-edge` warning. A cycle is not a
validation failure or an inferred rework declaration; path/timing limitations
retain their existing warnings. DAGs ordered against their flow direction have
no cycle finding. Text inspection reports region members, self-loops and
entry/exit counts; JSON retains full edge evidence.

Validation and analysis share a frozen NetworkX MultiDiGraph projection.
Transition ordinal keys map to original IR edges independently of optional
supplied IDs. Record degree and distinct-neighbor adjacency remain separate;
reachability/SCC operations never add missing endpoint nodes or rewrite IR.
Existing end/start, reachability, cardinality and declaration rules remain in
force. No stricter join/subprocess rules or execution semantics are introduced.

SCC condensation remains a separate derived view. Generated member IDs avoid
colliding with original node IDs; external transitions retain multiplicity and
evidence, and singleton self-loops survive when another component is collapsed.

### Timing analysis

The initial timing result is versioned as `0.1` and preserves three categories:

- cycle time: active processing time from `cycle_time`
- waiting time: work and queue/wait evidence from `wait_time`
- setup or changeover time: `changeover_time` on work nodes

Supported source units `s`, `m`, `min`, `hr`, and `d` normalize to seconds in
the analysis result. Duration `m` means minutes, not spatial metres. Conversion
does not rewrite authored values/units or expand the supported unit vocabulary.
A result retains per-node contributions, graph-wide
declared totals, path summaries, timing coverage, diagnostics, process identity,
and the changeover-exposure policy.
Each node also retains `declared_wait_time_seconds`, the normalized authored
waiting value before deduplication. Diagrams consume this field for local
waiting annotations; a suppressed contribution is not missing measurement data.

Graph-wide declared totals are an inventory of authored timing. They are not
automatically process lead time because mutually exclusive branches would be
double-counted.

### Timing states

Omitted duration fields remain absent in canonical exchange and produce null
category totals when no values were declared. A missing expected work, queue, or hold
duration produces `timing-incomplete`. Explicit null and malformed durations
are invalid, not omissions: the validated CLI rejects them, while analysis of
unvalidated IR emits `timing-invalid-duration`. Declared numeric zero remains
zero. An unavailable derived lead time is null with a reason, such as missing
or invalid inputs, cycles, parallel flow, or numeric overflow. Timing coverage
can be complete while a cycle or unsupported elapsed-time policy makes lead
time unavailable. None of these states supplies an implicit zero.

### Path and lead-time rules

For a complete acyclic process without parallel split/join semantics, FLO
enumerates start-to-end paths in deterministic node-ID order.

- One complete path may produce one `modeled_lead_time_seconds` value.
- Multiple complete alternative paths produce minimum and maximum path lead
  times, not one falsely precise lead time.
- A work node is timing-complete when it declares valid `cycle_time`.
- A queue or explicit `wait` hold is timing-complete when it declares valid
  `wait_time`; measured zero is valid.
- A queue/wait profile using `{ref: work.wait_time}` projects the work waiting
  evidence directly, without a second copied measurement.
- Deduplication is path-local. An uncovered reference produces a
  timing-projection-incomplete warning and leaves that path elapsed total
  unavailable, while retaining known category subtotals and visible evidence.
- Independent authored waiting profiles remain independent contributions.
- Missing expected timing keeps declared subtotals visible but prevents a
  complete modeled lead-time claim for the affected path.

Modeled path elapsed time is the sum of cycle, wait, and selected changeover
contributions encountered on that path. The initial exposure policy is one
declared changeover per visited work step. Batch allocation, product mix, and
changeover frequency require an explicit later policy and are not inferred.

### Refusal and diagnostic rules

The initial analyzer refuses to guess when elapsed-time meaning is unresolved:

- cyclic or rework flow requires an iteration policy
- parallel flow requires a critical-path and synchronization policy
- more than 256 acyclic paths requires a later bounded aggregation strategy
- malformed timing in directly supplied IR is ignored with a diagnostic rather
  than coerced; any invalid declared duration, including an optional setup or
  pre-task wait, prevents a complete lead-time claim on the affected path
- numeric overflow produces `timing-total-overflow` and an unavailable elapsed
  total, never infinity, a crash, or a partial sum presented as complete

Analysis selects only the named analysis_input result. Presentation selects
primary. Supplied process lead time remains evidence and does not replace
modeled totals or ranges. No selected statistic implies an empirical
end-to-end mean, percentile or iteration policy.

### Non-goals

Static timing analysis does not currently provide:

- queueing theory or capacity simulation
- observed or predicted dwell distributions
- batch-size allocation of setup time
- rework iteration estimates
- parallel critical-path elapsed time

Renderer and report surfaces should consume typed analysis results rather than
reimplement timing arithmetic. User-facing inspect reports and derived SPPM
footers are presentation surfaces over this contract.

### Value-stream projection

The versioned `0.1` value-stream projection is a backend-neutral derived model
over canonical nodes, edges, typed items, and static timing. It separates
information and material item flows, connects consumers only to reachable
producers, represents external inputs and outputs explicitly, and emits stable
diagnostics when either flow surface is absent. It does not mutate canonical IR
or infer item movement from control flow alone.

### SPPM publication consumption

The SPPM renderer consumes this typed result for its derived timing footer. It
shows declared cycle, waiting, and changeover totals separately. A single
complete path produces one lead time; complete alternatives produce a range;
and unresolved elapsed-time semantics produce an unavailable value with a
pointer to `flo inspect` diagnostics. The renderer does not derive timing for a
partial projection from whole-process totals and does not create a timing
footer when the model declares no timing.

### Inspect command

`flo inspect <path>` runs the selected analysis after the ordinary parse,
compile, and validation pipeline. Its default `--format text` report is a
concise user-facing summary. `--format json` emits the analysis result as
deterministic, sorted, indented JSON with a trailing newline. The same input and
analysis options must produce byte-identical JSON.

The command surface accepts `--analysis timing` and `--analysis structure`.
Input may come from a path or stdin, and `-o/--output` may write either report
format to a file. Analysis diagnostics remain in the report payload and do not
contaminate machine-readable stdout.

## Measurement Projection And Analysis Selection

FLO will support three measurement projection classes:

- `compact` shows the profile's explicit primary result and approved sample
  context that fits the diagram;
- `detail` shows all supported results, method parameters, sample context,
  basis, and evidence identity; and
- `machine` preserves the complete profile without presentation loss.

The profile's `primary` selector controls compact presentation. FLO does not
choose mean, median, or another method through an implicit preference order.
An unavailable or unsupported primary result produces an actionable
diagnostic and never falls back silently to another result.

Detail is a semantic projection, not an interaction mechanism. Standalone SVG,
interactive hosts, and composed publications may expose it differently. A
clickable node may open detail in a capable host, while print and PDF output
must provide an equivalent table, callout, appendix, or companion artifact.
No required meaning may depend on hover, clicking, scripting, or color alone.

### Static Timing Selection

Modeled static timing consumes a profile only when `analysis_input` explicitly
selects one numeric, dimensionally compatible statistic result. It never uses
the compact `primary` result merely because that result is visible.

The static analyzer:

- preserves the selected method, basis, unit, and profile reference in its
  typed result;
- applies the existing completeness, branching, rework, cycle, and parallel
  refusal rules;
- labels arithmetic over selected node results as modeled timing; and
- reports an unavailable analysis input when selection is missing, invalid,
  non-scalar, or dimensionally incompatible.

The static analyzer does not:

- calculate descriptive statistics;
- validate or retrieve external evidence;
- select a method implicitly;
- combine non-selected profile results; or
- label a sum of node means, medians, minima, maxima, or percentiles as the
  corresponding empirical end-to-end statistic.

An explicit selection authorizes use as a modeled scalar. It does not assert
that node cohorts are compatible or convert the result into an observed
order-level measure. Empirical end-to-end statistics must be calculated from
complete work-unit evidence outside static graph analysis.

### Renderer Contract

Renderer-neutral diagram models will carry stable references to projected
measurement content rather than flattening the complete profile into label
strings. Renderers declare which projection classes and result shapes they
support. Unsupported detail produces deterministic diagnostics.

Compact timing labels identify the selected method when the value has a
statistical method, for example `Avg CT`, `Median WT`, or `P90 C/O`. A bare
`CT`, `WT`, or `C/O` label must not imply a mean. Sample count may be shown
with the compact result. Shared captions may deduplicate sample context only
when cohort, sample unit, window, inclusion rules, aggregation level, and
other governed sample identity all match.

### Consequences

Positive consequences:

- compact diagrams remain readable without discarding detailed evidence;
- future interactive inspection does not require a canonical-data redesign;
- book and print output remains complete without browser behavior;
- display choice and modeled-analysis choice cannot be conflated; and
- renderers do not implement statistical arithmetic.

Costs:

- render capability contracts gain measurement projection declarations;
- detailed publication placement needs layout and composition work; and
- analyzers and renderers must diagnose unsupported selected result shapes.

## Observed Branch And Rework Frequency

FLO will introduce a structured observed-frequency profile for branch and
rework edges. The profile records, where applicable:

- affected work-unit count;
- traversal or correction occurrence count;
- denominator work-unit count;
- work-unit and occurrence units;
- cohort, observation window, inclusion rules, and aggregation level;
- observed, simulated, estimated, planned, or target basis; and
- an optional external `evidence_ref`.

Affected work-unit count and occurrence count remain distinct even when their
values happen to match. For example, five affected orders and eight correction
occurrences among thirty-nine eligible orders are represented as three
separate counts, not as one rate or compact string.

Rates and percentages are derived analysis results unless explicitly supplied
as statistic results with their method and denominator semantics. FLO does not
infer a missing denominator, assume one occurrence per affected work unit, or
derive a pooled rate across incompatible profiles.

Observed-frequency profiles belong to edges because they describe traversal
or return behavior. Timing profiles for correction work remain on the
correction activity and may use a different sample count. Renderers may present
the edge frequency and correction timing together, but the canonical contracts
remain separate.

Free-form explanatory notes remain available, but they are not a substitute
for the structured profile when a renderer or analyzer claims a frequency.

### Projection

A compact renderer may show a denominator-bearing form such as `5/39 orders`
and, when relevant, a repeated-occurrence form such as `8 corrections across
5 orders`. Detail and machine projections preserve all profile fields and the
evidence reference.

No renderer may display a numerator without making its denominator or explicit
lack of denominator clear when the value is presented as a rate or frequency.
Print and monochrome output retain the same meaning without relying on hover or
color.

### Analytics Boundary

FLO preserves supplied profiles and may project trace-derived profiles from an
approved telemetry-analysis result. Event repositories, row-level evidence,
cohort construction, and statistical calculation remain outside canonical
designed-process IR.

Importing or analyzing observed events does not silently attach a frequency
profile to authored process source. Promotion into a designed model requires
an explicit export or authoring action with provenance.

### Consequences

Positive consequences:

- affected work units cannot be confused with repeated occurrences;
- every displayed frequency can retain its denominator and evidence context;
- lss4py and telemetry analysis can emit one interoperable edge contract; and
- compact and detailed renderers consume the same structured meaning.

Costs:

- existing free-form `count`, `frequency`, and `rate` conventions require a
  breaking migration when the contract is implemented;
- edge validation gains profile and denominator rules; and
- profile compatibility must be checked before pooled or comparative analysis.

## Consistent diagnostic delivery

### Completed work

- [x] Inventory existing diagnostic codes, severities, delivery paths, and
  strict-mode behavior. Link overlapping obligations such as TR-029, TR-032,
  TR-053, TR-077, and TR-079 rather than creating replacement code families.
- [x] Define a common operation-level diagnostic envelope and adapters for the
  existing typed source, analysis, and rendering records. Keep domain producers
  independent of the CLI and logging implementation.
- [x] Define deterministic ordering, duplicate identity, aggregation, and
  visibility. One underlying finding should not be printed again merely because
  layout, rendering, and output handling each encountered it.
- [x] Route actionable warnings to concise stderr output by default. Provide
  complete structured details to programmatic consumers and a documented
  machine-readable command path. Keep SVG/JSON payload stdout clean.
- [x] Add the first integrated use case: aggregate missing applicable processing,
  queue, pre-task waiting, and setup fields into one timing warning per operation.
  Include omitted optional fields represented by `?`; do not warn for an
  explicitly measured zero merely because its numeric value is falsey.
- [x] Make operation success depend on error severity rather than the presence
  of any diagnostic. `OperationResult.ok` retains successful values for
  warning/info-only results; a missing value or error remains unsuccessful.
- [x] Preserve existing fatal errors, exit codes, strict geometry failures, and
  privacy boundaries. Geometry strictness alone should not turn missing timing
  into an error.
- [x] Add regression fixtures, CLI/API checks, documentation, and a release note
  together with implementation. Review warning volume on untimed starter models
  and on the book's Wash n' Fold diagram.

The first implementation slice covers existing producers and the missing-timing
use case. New measurement profiles, statistical computation, a new external
logging backend, global warnings-as-errors controls, and an audit of every
possible new warning condition are outside this sprint item.

### Review scenarios

| Input or condition | Planned user-visible result |
| --- | --- |
| Valid process with omitted applicable timing | Diagram is produced with `?`; one aggregated timing warning; exit 0. |
| Several missing optional wait/setup fields | Same nonfatal treatment; concise summary with field-level detail available. |
| Explicit integer or floating-point zero | Display zero; no missing-value warning for that field. |
| Malformed or non-finite declared duration | Existing source-aware validation error; exit 4; no misleading artifact. |
| Unsupported elapsed-time calculation, such as a cycle | Reason remains available in the analysis report and reaches the common delivery path without duplicate warnings. |
| Existing actionable render degradation | Warning remains visible on successful output; structured report identifies the artifact and affected entities. |
| Existing strict geometry failure | Existing rendering error and exit 5 are preserved. |
| Warning-only public API operation | Successful value remains available and success stays true; warnings are inspectable. |
| Repeated operation or reordered discovery of equivalent findings | Same diagnostic content and ordering, without repeated user-facing messages. |
| JSON/SVG stdout output | Parseable artifact payload; warnings use stderr or the documented structured diagnostic destination. |

### Verification and completion

The implementation is ready for acceptance when UR-086 and TR-117 have executable
coverage, the existing error/strictness tests still pass, and diagnostics remain
deterministic across CLI, API, and artifact reporting. Timing fixtures should
cover no timing at all, partially measured models, multiple missing fields,
measured zeros, invalid input, unavailable analysis, and disabled publication
footers. Hiding a diagram footer should not hide the command's warning.

#### Delivery and compatibility decisions

- The architecture-neutral `DiagnosticReport` adapts existing source, analysis,
  and render records without replacing producer-owned types or codes.
- Reports sort by severity (error, warning, info), stage, code, source, field
  path, and serialized record content. Duplicate identity includes all record
  content except delivery stage; differing evidence remains distinct.
- `--diagnostics-format json` emits one versioned operation report to stderr,
  including an empty report on clean success. Default text shows warnings;
  verbose text also shows informational findings. Payload stdout stays separate.
- Existing `validate --format json` source records, render metadata, and
  `run_content` tuples remain supported. Python results expose `.report`;
  render artifacts expose `.diagnostic_report` without printing.
- Artifact metadata adaptation lives beside the artifact contract. Timing
  attachment depends on that contract, not vice versa, keeping render siblings
  acyclic.
