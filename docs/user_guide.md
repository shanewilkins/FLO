# FLO user guide

This guide covers the released 0.5 language and tools.
The [Yellow Belt specification](language_specification.md) describes the upcoming rewrite.

- [FLO Quickstart](#flo-quickstart)
- [FLO Support Matrix](#flo-support-matrix)
- [FLO Reference Guide](#flo-reference-guide)
- [FLO Core Language](#flo-core-language)
- [Book-aligned contract](#book-aligned-contract)
- [Book-aligned supported fields](#book-aligned-supported-fields)
- [FLO CLI Error Contract](#flo-cli-error-contract)
- [Model Inspection And Readiness](#model-inspection-and-readiness)
- [FLO Render Capabilities](#flo-render-capabilities)
- [Book-Aligned Language Conventions](#book-aligned-language-conventions)
- [Quantity Validation And Units](#quantity-validation-and-units)
- [Wait Time vs Changeover Time Semantics](#wait-time-vs-changeover-time-semantics)
- [Migrate to FLO 0.5](#migrate-to-flo-05)

## FLO Quickstart

This guide gets you from installation to a validated model, a reviewable SVG,
and canonical JSON. For the complete language and CLI reference, use
`docs/user_guide.md`.

### 1. Install FLO

Install the released FLO package without cloning the repository:

- Python 3.14+
- `uv`

```bash
python3.14 --version
uv --version
uv tool install flo-lang
flo --version
```

FLO ships the pinned ELK layout engine and installs QuickJS-NG as a Python
dependency for local SVG rendering. Installing and rendering need no Node.js or
npm.

The following commands use the installed `flo` tool and work from any directory.

To contribute to FLO or run unreleased source, use the repository development
environment. The ELK runtime is committed, so no Node.js or npm is needed:

```bash
uv sync --dev
```

### 2. Create a process

Create a valid starter model with explicit stable IDs:

```bash
flo new onboarding.flo --name "Client Onboarding"
```

Choose a specialized starting point with `--template`:

```bash
flo new approval.flo --name "Expense Approval" --template decision
```

Maintained templates are `simple-process`, `linear-flow`, `decision`,
`handoff`, `rework`, and `value-stream`.

List templates without creating a file:

```bash
flo new --list-templates
```

Preview the target path before writing, and use `--force` only when you intend
to replace an existing file:

```bash
flo new onboarding.flo --dry-run
flo new onboarding.flo --force
```

The generated file is ordinary YAML-shaped plain text:

```yaml
spec_version: "0.1"

process:
  id: client_onboarding
  name: Client Onboarding

steps:
  - id: start
    kind: start
    name: Start

  - id: receive_request
    kind: task
    name: Receive Request

  - id: complete_work
    kind: task
    name: Complete Work

  - id: finish
    kind: end
    name: Complete
```

Change the process and task names to match your work. FLO connects adjacent
steps automatically. Keep IDs stable after other tools or people begin
referring to the model; transitions, diagnostics, and future telemetry
alignment use them.

### 3. Validate

```bash
flo validate onboarding.flo
```

Validation checks process structure, references, branching, reachability, and
typed semantic rules. A successful command exits with code `0`.

### 4. Render an SVG

Create the default readable SPPM SVG used by the White Belt journey:

```bash
flo render onboarding.flo --render-to onboarding.svg
```

Geometry is optional and belongs to each render command. For example, request
an image that is exactly 6 inches wide and 4 inches tall:

```bash
flo render onboarding.flo \
  --layout-width 6in \
  --layout-height 4in \
  --render-to onboarding-6x4.svg
```

FLO accepts `px`, `in`, `cm`, and `mm`. When both dimensions are present, they
define the exact SVG canvas. When only one is present, FLO derives the other
from the rendered aspect ratio. Omitting both keeps the renderer's natural
size. These choices apply only to that render unless saved separately as render
intent.

For the White Belt PDF, the same controls request an exact US Letter canvas:

```bash
flo render onboarding.flo \
  --layout-width 8.5in \
  --layout-height 11in \
  --render-to onboarding-letter.svg
```

For responsive HTML, retain the SVG `viewBox` and set its displayed width in
the page stylesheet. SPPM reflows before scaling, preserves aspect ratio, and
fails rather than shrinking below its `0.75` legibility floor. Use
`--layout-overflow scale` only when deliberate unrestricted shrinking is
acceptable, or `--layout-overflow expand` when the canvas may grow.

Use an explicit diagram when a particular review surface is needed:

```bash
flo render onboarding.flo \
  --diagram swimlane \
  --render-to onboarding-swimlane.svg
```

### 5. Export canonical JSON

```bash
flo export onboarding.flo -o onboarding.json
```

The JSON output is aligned to `schema/flo_ir.json` and is the canonical
machine-readable interchange artifact.

### 6. Use FLO from Python

Use the supported `flo` package facade when a Python tool needs to work with a
model without scraping CLI output or importing private modules:

```python
from flo import export, validate

source = open("onboarding.flo", encoding="utf-8").read()
result = validate(source, source_path="onboarding.flo")
if result.ok:
    payload = export(source, source_path="onboarding.flo")
else:
    for diagnostic in result.diagnostics:
        print(diagnostic.message)
```

The facade provides `parse`, `compile`, `validate`, `inspect`, and `export`.
Each returns an `OperationResult` with either a typed value or structured
diagnostics.

### 7. Model waiting correctly

Queue delay, active work and setup are distinct process facts. Measurements
are first-class profiles. This complete example can be copied to a `.flo` file:

```yaml
spec_version: "0.1"
process: {id: review, name: Document Review}
steps:
  - {id: start, kind: start}
  - id: review_queue
    kind: queue
    name: Review Queue
    wait_time: {ref: review_documents.wait_time}
  - id: review_documents
    kind: task
    name: Review Documents
    cycle_time:
      basis: estimated
      primary: mean
      analysis_input: mean
      results:
        mean: {method: mean, value: 10, unit: min}
    wait_time:
      basis: estimated
      primary: mean
      analysis_input: mean
      results:
        mean: {method: mean, value: 30, unit: min}
  - {id: finish, kind: end}
```

Work can declare waiting before work; a queue can project that evidence with a
direct ref. FLO displays the profile's primary result and analyzes the named
analysis_input result, counting the referenced wait once on this path. Omitted
analytical selectors do not inherit primary. Independent waits use independent
profiles. `changeover_time` describes setup on work kinds; process `lead_time`
is supplied evidence, separate from derived modeled elapsed time.

Export readable item/resource summaries with `flo export model.flo --export items`.
The [field inventory](user_guide.md#book-aligned-supported-fields) lists all supported fields
and their applicability. Unknown fields and retired aliases are rejected.

### 8. Use files in pipelines

Input `-` means stdin and output `-` means stdout:

```bash
cat onboarding.flo | flo export - -o -
```

Diagnostics and logging stay off payload stdout.

### 9. Next references

- [Trace a decision across teams](../CONTRIBUTING.md#trace-a-decision-across-teams)
- Runnable current/proposed teaching case with notebook and print exports:
  [Riverside](../examples/reference/riverside/README.md)
- [Language reference](#flo-core-language)
- [CLI and error handling](#flo-cli-error-contract)
- [Diagram contracts](engineering/rendering.md)

## FLO Support Matrix

FLO supports local, trusted-source authoring with Python 3.14. Direct SVG
layout runs the bundled ELK JavaScript through QuickJS-NG, which the Python
installer installs as a native dependency.

| Environment | Status | Evidence |
| --- | --- | --- |
| Ubuntu latest, Python 3.14 | Supported target | Full test suite, clean-wheel authoring journey without Node on `PATH`, layout parity checks, and headless Chrome SVG consumption |
| macOS latest on Apple Silicon, Python 3.14 | Supported target | Clean-wheel authoring journey without Node on `PATH`, layout parity checks, and headless Chrome SVG consumption |
| Windows | Not currently supported | no CI or maintainer validation; contributions require equivalent clean-wheel and render evidence |

Supported artifacts are the combinations listed by the renderer capability matrix. Chrome consumption proves that the maintained white-belt SVG opens and rasterizes in one browser engine; it is not a claim of complete browser, print, or assistive-technology coverage.

The source trust and resource boundary is defined in [the security policy](../SECURITY.md). Hosted uploads and arbitrary untrusted source are outside the current support claim.

## FLO Reference Guide

This reference explains the complete FLO authoring, validation, rendering, and
export surface. Start with the [quickstart](#flo-quickstart) for a first example.

### 1) What FLO Is

FLO is a domain-specific, declarative language for modeling business processes.
Authors normally write ordered steps and local branch outcomes.
FLO then compiles that source into canonical IR for validation, analysis, and rendering.

FLO provides:

- Deterministic compilation to canonical IR
- Structural and semantic validation
- Schema-shaped JSON export for downstream tools
- Human-readable ingredient and movement exports
- Swimlane, spaghetti-map, SPPM, and value-stream-map diagram rendering

FLO does not provide:

- Workflow execution
- Scheduling or orchestration
- Runtime simulation

### 2) Requirements

- Python 3.14+
- `uv` (recommended installer and developer environment manager)

### 3) Install and Run

Install the released command without cloning the repository:

```bash
python3.14 --version
uv --version
uv tool install flo-lang
flo --version
```

The package contains the pinned ELK JavaScript bundle. The Python installer
also installs QuickJS-NG to run ELK for local SVG rendering. Node.js and npm
are not needed to install, render, develop, or package FLO.

```bash
uv sync --dev
```

Run FLO on a file. The default output is an SPPM SVG written to stdout:

```bash
flo examples/reference/linear.flo
```

Preferred modern entry points:

```bash
flo export examples/reference/new_semantics.flo -o new_semantics.json
flo render examples/reference/new_semantics.flo --export svg --render-to new_semantics.svg
```

You can also use explicit subcommands:

```bash
flo render examples/reference/linear.flo --diagram sppm
```

Common developer commands:

```bash
uv run pre-commit run --all-files
uv run pytest -q
uv build
```

### 4) Your First FLO File

Every FLO file should begin with `spec_version`. The only current valid value is `"0.1"`. It is used by the parser to select the correct language version and will gate breaking changes in future releases.

Minimal example:

```yaml
spec_version: "0.1"

process:
  id: onboarding_v1
  name: Client Onboarding

steps:
  - id: start
    kind: start
    name: Start

  - id: collect_docs
    kind: task
    name: Collect Documents

  - id: finish
    kind: end
    name: Complete
```

Notes:

- Use stable `id` values because outcomes, optional explicit transitions, and diagnostics reference them.
- When `transitions` are omitted, FLO connects adjacent non-`end` steps in source order.
- `decision` steps should define `outcomes` to branch flow.

### 4.1) Terminology

FLO lets you describe a business process in the order work happens.
In the common case, each authored step becomes a node in the compiled model and adjacent steps become control-flow edges automatically.
When the process branches, the branching step declares `outcomes` that point to the next relevant steps.
The compiled result is still a directed graph, but authors usually do not need to build that graph edge-by-edge.

### 4.1.1) File Composition (Includes)

Large models can be split into multiple files with top-level include directives.

Extension convention:

- Use `.flo` for both entry files and included fragments.
- Parsing is extension-agnostic: any included file that contains a valid YAML mapping is accepted.

Supported include keys:

- `includes`: list of file paths
- `include`: single file path (alias)

Paths are resolved relative to the current file. The entry file's directory is
the trust root: absolute paths, `..` traversal, and symlinks are accepted only
when their resolved target remains inside that directory.

```yaml
spec_version: "0.1"

includes:
  - chocolate_chip_cookies/materials.flo
  - chocolate_chip_cookies/locations.flo
  - chocolate_chip_cookies/process.flo
```

Composition behavior:

- Includes are loaded first, then the current file is merged last.
- Duplicate step IDs across included files are rejected.
- Include cycles are rejected.
- A source file is limited to 1,000,000 UTF-8 bytes; composition is limited to
  256 included files, 32 include levels, and 8,000,000 total source bytes.
- FLO does not retrieve includes over the network. These boundaries support
  trusted local authoring, not arbitrary hosted uploads.

### 4.2) Step Kinds and Canonical Step Fields

Supported kinds are start, task, system_task, queue, wait, decision, branch,
subprocess, parallel_split, parallel_join and end. Work kinds are task,
system_task and subprocess. Each step declares id/kind; optional common fields
include name, description, lane, subprocess_parent and extensions.

Work supports location, consumes, produces, performed_by, uses, value_class,
cycle_time, wait_time and changeover_time. Queue/wait supports location and
wait_time. Control nodes carry control flow and descriptive context only.
See the exhaustive [field inventory](user_guide.md#book-aligned-supported-fields).

Only subprocesses support nested `steps`; children compile to flattened nodes
with explicit parent links. Other step kinds reject child lists.

```yaml
steps:
  - {id: start, kind: start}
  - id: preparation
    kind: subprocess
    steps:
      - {id: gather, kind: task, name: Gather inputs}
      - {id: mix, kind: task, name: Mix inputs}
  - {id: end, kind: end}
```

Measurement profiles preserve externally calculated statistics:

```yaml
cycle_time:
  basis: observed
  observation_count: 10
  observation_unit: cases
  primary: median
  analysis_input: mean
  results:
    median: {method: median, value: 5, unit: min}
    mean: {method: mean, value: 6, unit: min}
```

Primary selects display evidence; analysis_input selects analytical evidence.
Without analysis_input, a profile does not contribute an inferred analytical
value. Selected durations require explicit supported units s, m, min, hr or d
and finite nonnegative numeric values. Zero is measured; omission is unmeasured.
Only work kinds accept value_class: VA, RNVA, NVA or explicit unknown. Omission
is unclassified. Process lead_time is a separate supplied profile; modeled lead
time belongs to analysis results.

### 4.2.1) Modeling Queues and Process Steps

Use queue/wait for explicit waiting states. Work steps can independently declare
waiting before work and changeover/setup evidence. A queue that displays the
same work waiting evidence uses a direct reference:

```yaml
steps:
  - {id: start, kind: start}
  - id: staging
    kind: queue
    wait_time: {ref: wash.wait_time}
  - id: wash
    kind: task
    wait_time:
      basis: observed
      primary: mean
      analysis_input: mean
      results:
        mean: {method: mean, value: 30, unit: min}
  - {id: end, kind: end}
```

References resolve only to a work step's wait_time profile and cannot chain.
Analysis avoids double contribution when the owning work evidence is on the
same path. Independent waiting profiles remain independent contributions.

### 4.3) Transition Forms

Adjacent steps connect automatically unless local outcomes/routes or an explicit
transitions list declares the flow. Explicit connections use source and target.
A named decision outcome or branch route can name a target string or an object
with target and transition evidence.

```yaml
transitions:
  - source: receive
    target: inspect
    handoff: {type: responsibility}
  - source: inspect
    target: correct
    outcome: rejected
    rework:
      reason: Incomplete information
      frequency:
        basis: observed
        numerator: 2
        denominator: 10
        observation_unit: cases
```

Each decision has at least two distinct named outcomes. A generic branch has
branch.mode (dispatch, probabilistic, external or unspecified) and may declare
named routes. Parallel split/join expresses concurrency instead of selection.
Only decisions carry outcomes; only branches carry route names. Handoff/rework
are objects whose complete supplied evidence survives export and inspection.

### 4.4) Process Context, Items, Resources, and Locations

Collections belong only under process. IDs are unique across flat or nested
groups. Work refers to item IDs through consumes/produces, to person resources
through performed_by, and equipment resources through uses.

```yaml
process:
  id: preparation
  name: Preparation
  owner: {id: ops, name: Operations}
  version: 2
  items:
    - id: flour
      name: Flour
      kind: material
      quantity: {kind: measure, value: 250, unit: g, canonical_value: 0.25, canonical_unit: kg}
  resources:
    - {id: baker, name: Baker, kind: person}
    - {id: mixer, name: Mixer, kind: equipment}
  locations:
    - id: bench
      name: Preparation bench
      spatial: {x: 3, y: 4, unit: m}
```

Item kinds are material/information; resource kinds are person/equipment.
Quantities are positive integral counts or finite positive measured amounts.
Optional canonical amount/unit must describe the same dimension and amount,
using relative tolerance 1e-9 and absolute tolerance 0. Supported measure units
are mg, g, kg, ml, l, mm, cm and m. Spatial units are mm, cm, m, in and ft;
mixed units normalize for movement distances without changing authored data.

Unknown fields fail. Finite JSON annotations belong under extensions. Display
annotations have one supported location: process.extensions.flo:publication for
footer_metrics, footer_notes and publication_date; edge.extensions.flo:continuation
for outgoing/incoming labels; process.extensions.flo:spaghetti.boundary for an
optional area overlay. Owner and version are first-class process context.
Subprocess extensions may use detail_map_ref to label the detail map.

### 4.5) Diagram Types and When to Use Them

FLO can render a process model as several different diagram types, each suited to a different analysis goal:

| Diagram | Flag | Best for |
| --- | --- | --- |
| Swimlane | `--diagram swimlane` | Handoff analysis — requires `lane` on steps |
| Spaghetti map | `--diagram spaghetti` | Movement/travel path analysis — requires `location` on steps |
| SPPM | `--diagram sppm` | Lean process performance — uses `value_class`, `cycle_time`, queue `wait_time`, and `performed_by` |
| Value stream map | `--diagram value_stream` | Material, information, waiting, and modeled lead-time relationships |

#### Value stream map

The maintained value-stream renderer reads canonical item relations and kinds:

- items with `kind: information` form a dashed information-flow surface;
- items with `kind: material` form a solid material-flow surface;
- `consumes` and `produces` anchor each item to process steps; and
- declared cycle, queue-wait, and changeover timing appears on process cards.

For each consumer, FLO links the nearest reachable producer through canonical
process structure. A consume without an upstream producer enters from the
external boundary; a produce without a downstream consumer exits to it. FLO
does not treat control-flow edges alone as item movement.

If either information or material flow is absent, the renderer still emits the
known surface and process cards, but stderr and a visible `Partial map` notice
name the missing surface. Missing optional timing is shown as unavailable; it
is never replaced with zero. Use a spaghetti map instead when the question is
physical travel between positioned locations.

#### SPPM (Standard Process Performance Map)

SPPM renders a left-to-right (or top-to-bottom with `--orientation tb`) process map where each step is color-coded by its Lean value classification:

- **Green** — Value-adding (`VA`)
- **Yellow** — Required non-value-adding (`RNVA`)
- **Red** — Non-value-adding (`NVA`)

Each step node has a colored header and a white info sub-box showing available metrics.
Typical fields include description, cycle time, performers, wait time on queue nodes, and changeover time on task-like nodes.

SPPM-relevant fields per step:

- `value_class`: controls node color
- `cycle_time`: shown in info box as `P/T:`
- `wait_time`: shown in info box as `W/T:` (queue nodes)
- `changeover_time`: shown in info box as `S/T:` (task/system_task/subprocess)
- `description`: shown as the first line of the info box
- `performed_by`: shown as the performer line in the info box
- `uses`: available for equipment-aware examples and downstream summaries

Timing fields require an explicit finite, nonnegative numeric `value` and a
supported `unit` (`s`, `m`, `min`, `hr`, or `d`). Omit unmeasured fields; null,
NaN, infinity, numeric strings, and booleans fail validation. Explicit integer
or floating-point zero is a measurement and stays visible in full and compact
metric views. Missing applicable timings display `?` rather than a blank or
zero: work steps show `P/T: ?`, `W/T: ?`, and `S/T: ?`; queues show `W/T: ?`.
Compact cards group missing metrics on their own line. Teaching views retain
their single primary metric. Missing categories in an
existing timing footer also show `?`. Wait labels convert to minutes. An unavailable modeled lead time
appears as `Unavailable` with a reason in `flo inspect`; it is never shown as
zero. Even with complete timing coverage, cycles and parallel flows can leave
modeled lead time unavailable.

Cards display the explicitly selected primary duration. Canonical JSON and model
inspection retain the full profile, including other statistics, selectors,
basis, sample context and evidence references. `flo inspect --analysis timing`
uses analysis_input rather than silently choosing the displayed result.

A richer detailed publication or interactive measurement view remains planned
under UR-080/TR-111. Current diagrams do not claim to display every statistic
or a method-specific label such as a percentile caption.

The default theme uses stoplight colors. Themes use Bootstrap-compatible semantic
roles: `success` for VA, `warning` for RNVA and queues, `danger` for NVA, and
`primary` for decision control points. FLO owns these tokens and does not import
Bootstrap CSS at runtime.

Alternative themes:

- `--sppm-theme flatly` — Flatly-compatible Bootstrap semantic palette
- `--sppm-theme mpi-lms` — MPI publication and LMS semantic palette
- `--sppm-theme print` — high-contrast fills suitable for black-and-white printing
- `--sppm-theme monochrome` — grayscale only
- `--sppm-theme <name>` — any custom theme defined under `[sppm.themes.<name>]` in `diagrams.toml`

The preferred 0.3 interface is the shared `--theme <name>` option. It applies
one central theme to SPPM, swimlane, spaghetti, and value-stream SVG output. Built-ins are
`default`, `flatly`, `mpi-lms`, `print`, and `monochrome`. Direct session overrides are
`--background-color`, `--font-family` (a comma-separated fallback list), and
`--typography-scale` (`0.75` through `1.5`).

New reusable themes belong in the top-level registry and can inherit partial
values from one parent:

```toml
[render]
theme = "white_belt"

[themes.white_belt]
extends = "default"

[themes.white_belt.canvas]
background = "#fffdf8"

[themes.white_belt.typography]
font_family = ["Source Sans 3", "Arial", "sans-serif"]
scale = 1.05

[themes.white_belt.roles.queue]
fill = "#FFB74D"
border = "#E65100"
```

For backward compatibility, a custom theme that omits `queue` uses its `rnva`
style for queue triangles.

Custom theme example:

```toml
[sppm.themes.sunrise]
[sppm.themes.sunrise.va]
fill = "#FFF3B0"
border = "#E09F3E"

[sppm.themes.sunrise.rnva]
fill = "#FFD6A5"
border = "#F77F00"

[sppm.themes.sunrise.nva]
fill = "#FFADAD"
border = "#D00000"

[sppm.themes.sunrise.decision]
fill = "#E3EEF7"
border = "#285B8F"

[sppm.themes.sunrise.queue]
fill = "#F39C12"
border = "#C27D0E"
title_fill = "#2C3E50"
info_fill = "#2C3E50"

[sppm.themes.sunrise.unknown]
fill = "#FFFFFF"
border = "#6C757D"

[sppm.themes.sunrise.start_end]
fill = "#FFFFFF"
border = "#343A40"
```

Legacy `--sppm-theme` keeps its historical missing-name fallback. The shared
registry rejects unknown selected themes, unknown parents, inheritance cycles,
invalid colors, empty font lists, out-of-range scales, and unregistered roles
with an actionable option-validation error.

Preferred maintained SPPM rendering path:

```bash
uv run flo render examples/reference/semantic_controls_showcase.flo \
  --export svg \
  --render-to semantic_controls_showcase.svg \
  --diagram sppm
```

### 4.6) Understanding the Output Pipeline

FLO has four main output families.

1. Canonical machine-readable output.

  `flo export` emits schema-shaped JSON by default.

1. Maintained diagram artifacts.

  `flo render --export svg --render-to <file.svg>` emits direct SVG.

1. Operational text outputs.

  `flo render --export items` emits human-readable item and resource summaries.
  `flo render --export movement` emits inferred movement summaries.

1. Static analysis reports.

  `flo inspect` emits concise timing, structural, or model-readiness reports,
  or deterministic JSON with `--format json`.

Canonical JSON example:

```bash
uv run flo export examples/reference/new_semantics.flo -o new_semantics.json
```

Maintained SVG example:

```bash
uv run flo render examples/reference/new_semantics.flo \
  --export svg \
  --render-to new_semantics.svg \
  --diagram sppm
```

Human-readable text export examples:

```bash
uv run flo render examples/reference/new_semantics.flo --export items
uv run flo render examples/reference/chocolate_chip_cookies.flo --export movement
```

### 5) Core CLI Commands

For composed models, keep entry and included files as `.flo` files.
See Section 4.1.1 for include conventions.

### 5.1 Render

Parse, compile, validate, and render or export output.

```bash
uv run flo render path/to/model.flo --diagram sppm
```

Equivalent shorthand:

```bash
uv run flo path/to/model.flo --diagram sppm
```

### 5.2 Validate

Only validate model correctness.

```bash
uv run flo validate path/to/model.flo
```

### 5.3 Inspect

Inspect a validated process using deterministic static analysis. Timing is the
default; structural analysis reports handoffs, handoff candidates, rework,
non-rework path lengths, node kinds, and Lean value-class coverage. Model
inspection summarizes composition, entities, paths, named views, and requested
analysis or diagram readiness.

```bash
uv run flo inspect path/to/model.flo
uv run flo inspect path/to/model.flo --format json -o timing.json
uv run flo inspect path/to/model.flo --analysis structure
uv run flo inspect path/to/model.flo --analysis structure --format json -o structure.json
uv run flo inspect path/to/model.flo --analysis model
uv run flo inspect path/to/model.flo --analysis model --for-analysis timing
uv run flo inspect path/to/model.flo --analysis model --for-diagram spaghetti --format json
```

Timing JSON uses seconds as the canonical unit and includes per-node
contributions, path summaries, timing coverage, and explicit diagnostics.
Cyclic and parallel models do not receive a guessed lead time.

Structural analysis treats explicit handoffs as authoritative and reports an
unmarked lane change only as a candidate. It reports explicit rework separately
from actual cyclic regions and self-loops. Source declaration order does not
imply either a cycle or rework; cycle regions include their entry/exit transitions. Path length means edge count and excludes
identified rework edges; unresolved ordinary cycles and parallel flow produce
diagnostics instead of misleading path-length claims.

Model inspection runs only after successful validation. Readiness reports
`ready`, `partial`, or `unavailable` and distinguishes missing required data,
missing optional data, semantic limitations, and unsupported capabilities.
Entry filenames and includes are portable rather than absolute checkout paths.
`--for-analysis` and `--for-diagram` are accepted only with
`--analysis model`.

### 5.4 Export

Export as JSON by default, or choose SVG, Typst publication source, item/resource
text, movement text, or a print-ready HTML measurement report.

```bash
uv run flo export path/to/model.flo
uv run flo export path/to/model.flo --export items
uv run flo export path/to/model.flo --export movement
uv run flo export path/to/model.flo --export measurements -o measurements.html
uv run flo export path/to/model.flo --export svg
```

SVG is typically requested from `render` when diagram options or `--render-to` are needed.

The measurement report lists the complete authored timing profiles, including
secondary results, method parameters, units, basis, sample context, and evidence
references. It identifies the primary display result and the analytical selector
separately. Missing measurements are marked unknown, explicit zero stays visible,
and a shared waiting reference identifies the step that owns the evidence.
Open the HTML locally to read or print it. Python callers can use
`flo.export(source, export_format="measurements")`.

For the default canonical JSON export in Python, pass the authored YAML text
to `flo.export(source)`. Check `result.ok` before reading the JSON string in
`result.value`. The [source schema](../schema/flo_source.json) describes the
author’s steps and transitions. The [exchange schema](../schema/flo_ir.json)
describes the exported nodes and edges. See the [0.5 migration guide](user_guide.md#migrate-to-flo-05)
for changes to both contracts.

### 5.5 Review bundles

```bash
uv run flo bundle path/to/model.flo -o review.zip
uv run flo bundle path/to/model.flo --view overview --view responsibility -o review.zip
```

With no `--view`, FLO renders the authored named views in declaration order, or
the default view for a model without named views. Explicit selections use the
order of the flags. `--view default` uses the model's default render settings
and its `default` view if one is declared. Each selected view uses the same
options and diagnostics as a standalone SVG render. The output must be a new
`.zip` file in an existing directory.

The ZIP contains `model.json`, `measurements.html`, the standalone SVGs, and
`manifest.json`. The manifest records FLO's version, the model identity and
revision, the entry source text's SHA-256, portable include paths, view-to-file
mappings, structured diagnostics, and SHA-256 hashes of every other file in the
ZIP. With identical inputs, resolved render options, and renderer versions on
the same platform, repeated runs produce the same ZIP bytes.

### 6) Options

Common options:

- `-o, --output <file>`: write text or JSON output to file
- `-v, --verbose`: verbose logging
- `--export {svg,typst,json,items,movement,measurements}`: choose output format

Inspect options:

- `--analysis {timing}`: choose the static analysis; timing is the default
- `--format {text,json}`: choose human-readable text or deterministic JSON

Diagram render options:

- `--view <name>`: select a named view from the model's render intent
- `--diagram {swimlane,spaghetti,sppm,value_stream}`
- `--render-backend {svg}`
- `--spaghetti-channel {both,material,people}`
- `--spaghetti-people-mode {worker,aggregate}`
- `--spaghetti-strict-spatial`
- `--sppm-theme {default,flatly,mpi-lms,print,monochrome}` or a config-defined theme name
- `--theme <name>`
- `--background-color <color>`
- `--font-family <family[,fallback...]>`
- `--typography-scale <0.75..1.5>`
- `--layout-wrap {auto,off}`
- `--layout-fit {fit-preferred,fit-strict}`
- `--layout-width <dimension>`
- `--layout-height <dimension>`
- `--layout-overflow {safe-fit,error,expand,scale,paginate}`
- `--layout-spacing {standard,compact}`
- `--sppm-step-numbering {off,node,edge}`
- `--sppm-label-density {full,compact,teaching}`
- `--sppm-wrap-strategy {word,balanced,hard}`
- `--sppm-truncation-policy {ellipsis,clip,none}`
- `--layout-max-width-px <dimension>`
- `--layout-target-columns <int>`
- `--publication-page-format {letter,a4,legal,tabloid}`
- `--sppm-max-label-step-name <int>`
- `--sppm-max-label-workers <int>`
- `--sppm-max-label-ctwt <int>`
- `--sppm-output-profile {default,book,web,print,slide}`
- `--profile {default,analysis}`
- `--detail {summary,standard,verbose}`
- `--orientation {lr,tb}` (`tb` means top-to-bottom)
- `--show-notes`
- `--subprocess-view {expanded,parent-only}`
- `--sppm-projection {top-level,child-map,inline}`
- `--sppm-focus-subprocess <node-id>`
- `--render-to <file>`

`--render-to` behavior:

- With `--export svg`, FLO writes maintained direct SVG to the target `.svg` file.
- With `--export typst --diagram sppm`, FLO writes Typst source to the target `.typ` file and page-local SVG figure assets beside it.
- Typst pagination currently splits only one unambiguous linear path. Page bands
  identify both the adjacent page and boundary step. A branching, cyclic, or
  otherwise non-linear map stays on one page with a warning under
  `fit-preferred`; `--layout-fit fit-strict` rejects the ambiguous request.
- Raster and PDF output are not emitted directly by FLO; convert SVG with an external tool if needed.

Examples:

```bash
uv run flo render examples/reference/swimlane.flo --export svg --render-to swimlane.svg --diagram swimlane
uv run flo render examples/reference/new_semantics.flo --export json
uv run flo render examples/reference/chocolate_chip_cookies.flo --export items
uv run flo render examples/reference/chocolate_chip_cookies.flo --export movement
uv run flo render examples/reference/washnfold.flo --export svg --render-to washnfold_sppm.svg --diagram sppm --sppm-output-profile book --layout-target-columns 4
uv run flo render examples/reference/washnfold.flo --export typst --render-to washnfold.typ --diagram sppm --layout-overflow paginate --layout-target-columns 4
```

#### Direct SVG geometry

`--layout-width` and `--layout-height` apply to one render. They accept positive
values in `px`, `in`, `cm`, or `mm`; bare numbers remain pixel-compatible. Both
dimensions declare an exact SVG canvas. One dimension preserves the natural
aspect ratio by deriving the other, and omitting both retains natural renderer
bounds.

For example, this creates a 6-by-4-inch SVG canvas (576 by 384 pixels at FLO's
96-pixel-per-inch conversion):

```bash
flo render process.flo \
  --layout-width 6in \
  --layout-height 4in \
  --render-to process-6x4.svg
```

Requested SPPM width becomes a reflow constraint before any scaling. The
default `safe-fit` policy preserves aspect ratio and scales only when the result
stays at or above the `0.75` legibility floor. If readable content cannot fit,
FLO returns a render error with the natural bounds, requested bounds, required
scale, and floor. Choose `error` for no scaling, `expand` to let the canvas grow,
or `scale` to allow deliberate shrinking below the floor. `paginate` applies to
composed publication output rather than direct SVG.

Fixed PDF workflows can request a physical page box such as `8.5in` by `11in`.
Responsive HTML should retain the SVG `viewBox` and use CSS to control displayed
width; a fixed canvas is not required for every render.

Important:

- Render-only flags are invalid with JSON, item/resource, or movement export modes.
- If you pass render-only flags together with JSON, item/resource, or movement export, FLO returns usage error code `1`.
- Profile-driven direct-SVG row wrapping applies automatically to unambiguous
  linear LR SPPM sequences. Supplying an explicit `--layout-width` also opts a
  branching or rework map into width-constrained wrapping; rework stays on a
  secondary row below the wrapped mainline.
- Wrapped LR SPPM SVG routes each row boundary through a deterministic clear
  corridor from the previous row's bottom port to the next row's top port.

White Belt book asset:

```bash
## Build the reviewed SVG at the default reference-output path.
uv run --locked python scripts/rendering/build_white_belt_book_artifact.py

## Copy it directly into a book checkout.
uv run --locked python scripts/rendering/build_white_belt_book_artifact.py --output /path/to/book/diagrams/washnfold.svg

## Release/CI check: reject a missing, stale, or manually edited book asset.
uv run --locked python scripts/rendering/build_white_belt_book_artifact.py --check --output /path/to/book/diagrams/washnfold.svg
```

The command first regenerates `washnfold_white_belt` and requires it to match
the committed SPPM golden byte-for-byte. It then copies or verifies that exact
generated SVG; the book image must not be edited manually.

SPPM subprocess projection contract:

- `--subprocess-view parent-only` keeps subprocesses collapsed on the parent map and hides nested child nodes.
- `--sppm-projection top-level` is the default SPPM projection and renders the top-level map.
- `--sppm-projection child-map` focuses one subprocess and includes entry and exit context nodes.
- `--sppm-projection inline` tries to expand child steps inline near the parent context.
- Discovery cues for collapsed subprocesses are always explicit in SPPM node labels.

Renderer policy decisions:

- Rework edges are always dashed.
- Rework classification uses the explicit structured relation before any inferred back-edge finding.
- Cross-lane rework uses composite behavior.
- Layout fit modes are policy-defined as fit-preferred and fit-strict.

SPPM preset and config defaults:

- Built-in `--sppm-output-profile` presets set baseline SPPM defaults for orientation, wrapping, density, and named page formats.
- If a `diagrams.toml` file exists beside the source `.flo` file or in the current working directory, FLO loads `[sppm]` defaults automatically.
- Precedence is CLI flags, then the selected `diagrams.toml` preset, then global
  `diagrams.toml` defaults, then built-in defaults.
- FLO checks table structure when reading defaults, then validates effective
  fields after selecting a preset and applying CLI overrides. Unselected presets
  and overridden field values do not block rendering. Malformed configuration
  reports the file and field path as a usage error (exit 1).
  Positive integer settings accept integers, integer strings, and whole-number
  floats such as `6.0`; booleans and fractional numbers are rejected.
  Dimensions accept positive finite values
  with the existing px, in, cm, and mm syntax. Existing option aliases remain
  supported, and unknown configuration keys retain their existing handling.
  Theme contents and typography ranges continue to use the render theme validator.

The same render-input validation and alias normalization apply to CLI/configuration
and Python `RenderOptions.from_mapping` inputs. `RenderOptions` remains an immutable
dataclass inside renderers. Source compilation also validates process context,
recursive step structure, and transition/branch fields through typed models;
nested failures retain their authored field paths and source excerpts. This does
not convert authored numeric strings into process numbers or replace graph and
domain validation.

SPPM label policy matrix:

- `--sppm-wrap-strategy` selects wrapping behavior.
- `--sppm-truncation-policy` selects overflow behavior.
- Task node names, decision labels, subprocess titles, queue badges, decision and branch labels, and publication header and footer text all use `--sppm-max-label-step-name`.
- Performer-line text uses `--sppm-max-label-workers`.
- P/T and W/T metric lines and footer metric values use `--sppm-max-label-ctwt`.

SPPM time semantics:

- `wait_time` models queue delay.
- `changeover_time` models setup or changeover time.
- These metrics are intentionally distinct because they imply different operational problems and different improvement methods.
- Work-step shapes display declared setup or changeover as `S/T`; queue shapes
  display queue delay as `W/T`.
- When timing is declared for the complete visible process, the footer shows
  processing, waiting, setup, and modeled lead time from the same static-analysis
  result used by `flo inspect`. Alternative paths show a range; unresolved
  timing shows `Unavailable` and points to inspect diagnostics.
- Static timing consumes only
  the named `analysis_input` result; it will not calculate descriptive
  statistics or use the primary display result implicitly.
- Arithmetic over selected node statistics remains a modeled timing result and
  is never labeled as an empirical end-to-end mean, median, minimum, maximum,
  or percentile.

### 7) Input and Output Streams

FLO supports POSIX-style streams:

- Input path `-` means read from stdin
- Output path `-` means write to stdout
- Telemetry and debug output is kept off stdout payload streams so SVG, JSON, and text exports remain parse-safe.

Examples:

```bash
cat examples/reference/linear.flo | uv run flo -
uv run flo render examples/reference/linear.flo -o -
cat examples/reference/washnfold.flo | uv run flo inspect - --format json
```

### 8) Exit Codes

See the [CLI contract](#flo-cli-error-contract) for the full rules.

- `0`: success
- `1`: usage/argument error
- `2`: parse error
- `3`: compile error
- `4`: validation error
- `5`: render/export IO error
- `70`: internal error

### 9) Validation Rules (v0.1)

See the [language reference](#flo-core-language) for the full rules.

Current semantic constraints include:

- Exactly one `start` node
- At least one `end` node
- All transition endpoints must resolve to declared node IDs
- Every non-`start` node must have at least one predecessor
- Every non-`end` node must have at least one successor
- Every node reachable from `start`
- Every node can reach at least one `end`
- Every `decision` has at least two outgoing transitions
- `parallel_split` nodes need at least two outgoing edges and must reach a `parallel_join`
- `parallel_join` nodes need at least two incoming edges and must be reachable from a `parallel_split`
- Canonical `consumes` and `produces` references must resolve to declared `items` when `items` are present
- Canonical `performed_by` and `uses` references must resolve to declared `resources` with the correct kind when `resources` are present
- `handoff` and `rework` use structured relation objects
- `wait_time` carries waiting evidence on work and queue/wait nodes
- Promoted queue waits must reference the work measurements they project
- Queue nodes must not carry active work or setup-time fields such as `cycle_time` or `changeover_time`

### 10) Diagrams and Rendering

Preferred maintained SVG rendering:

```bash
uv run flo render examples/reference/new_semantics.flo \
  --export svg \
  --render-to /tmp/new_semantics.svg \
  --diagram sppm
```

Swimlane rendering:

```bash
uv run flo render examples/reference/swimlane.flo \
  --export svg \
  --render-to /tmp/swimlane.svg \
  --diagram swimlane
```

### 11) Build All Example Artifacts

Regenerate curated render artifacts for all examples:

```bash
uv run python scripts/rendering/build_all.py
```

Include intentionally invalid fixtures:

```bash
uv run python scripts/rendering/build_all.py --include-invalid
```

Output is written under `renders/` with the same relative structure as `examples/`.

The build includes default and variant SVG artifacts, including chocolate chip cookie variants:

- `renders/reference/chocolate_chip_cookies.svg`
- top-to-bottom orientation: `renders/reference/chocolate_chip_cookies_tb.svg`

### 12) Common Workflows

### 12.1 Author and validate quickly

```bash
uv run flo validate path/to/model.flo
```

### 12.2 Generate diagram for review

```bash
uv run flo render path/to/model.flo --export svg --render-to review.svg --diagram sppm
```

### 12.3 Inspect declared timing or structure before interpreting a diagram

```bash
uv run flo inspect path/to/model.flo
uv run flo inspect path/to/model.flo --analysis structure
uv run flo inspect path/to/model.flo --analysis model --for-diagram spaghetti
```

### 12.4 Generate machine-readable JSON for downstream tooling

```bash
uv run flo export path/to/model.flo -o model.json
```

### 13) Troubleshooting

Problem: "Render options ... require a diagram render output"

- Cause: diagram render flags were used with JSON, item/resource, or movement export.
- Fix: remove render flags or switch to `--export svg`.

Problem: validation errors like missing predecessor/successor

- Cause: disconnected or dangling nodes.
- Fix: ensure every non-start has incoming flow and every non-end has outgoing flow.

### 14) Reference Files

Useful project references:

- `README.md`
- `docs/user_guide.md`
- `docs/README.md`
- `schema/flo_ir.json`
- `examples/README.md`

## FLO Core Language

FLO describes process facts and compiles them into one canonical graph for
validation, analysis, export and rendering. The [book-aligned contract](user_guide.md#book-aligned-contract)
and [field inventory](user_guide.md#book-aligned-supported-fields) define the supported fields.
Generated authored and exchange schemas are `schema/flo_source.json` and
`schema/flo_ir.json`.

### Intent

Ordered work, waiting, ownership and control flow are authored facts. Derived
metrics and renderer geometry are projections of those facts. FLO does not
infer missing evidence or execute a process simulation.

### Source document conventions

A complete YAML mapping declares `spec_version: "0.1"`, a process with nonblank
`id` and `name`, and a nonempty `steps` list. Optional top-level fields are
`transitions`, `lanes`, `include` and `includes`. Unknown fields are rejected.
Opaque annotations belong under `extensions` and contain finite JSON data.

### Authoring model

Each step has a unique `id` and a supported `kind`. Without explicit
`transitions`, adjacent non-end steps receive sequential connections. A step
with local `outcomes` or `routes` receives those connections instead of an
additional sequential connection. Explicit `transitions`, including an empty
list, replace implicit synthesis completely.

A decision declares named `outcomes`. A generic branch declares `branch.mode`
and may declare named `routes`. A named target is either a step-ID string or an
object with `target` and optional transition evidence. YAML Boolean outcome
names map to yes/no. Explicit transitions use `source` and `target`.

#### Top-level conventions

`include` names one file; `includes` is a nonempty list of file paths. Fragments
may omit process identity and version, but every supplied field is validated
before composition. Paths resolve relative to the including file and must stay
inside the entry file's directory, including symlink resolution. Cycles,
duplicate identities and unsupported or conflicting versions fail. Includes
are bounded by file count, nesting depth and expanded byte size.

Steps, transitions and lanes merge additively. Process collections merge as
list/list or grouped-object/grouped-object; mixed forms fail. Local process
context overrides included context. Extensions merge as opaque annotations.
Source locations and include chains survive composition and validation.

### Canonical authored primitives

Collections occur only under `process`, including in fragments and canonical
exchange. `items` have kind material/information; `resources` have kind
person/equipment; `locations` name operational places. Collections may be flat
lists or recursively grouped objects with an optional display `name`. Entity
IDs are unique across all groups of a collection.

Work refers to entities through `consumes`, `produces`, `performed_by`, `uses`
and `location`. Lanes describe responsibility grouping. See the field inventory
for each field's owner and consumer.

### Core entities

The compiled IR consists of process context, flattened nodes and directed
edges. Process context includes optional version, owner, business units,
collections, supplied lead-time evidence, render intent and extensions. All
operational node and edge fields are first-class. Internal constructors require
Node/Edge instances; internal dictionary restoration uses their declared fields
and rejects unknown arguments rather than discarding them.

### Node types

| Kind | Meaning |
| --- | --- |
| start / end | Entry / termination boundary |
| task / system_task | Human or system work |
| subprocess | Work with optional nested `steps` |
| queue / wait | Waiting evidence or a direct waiting reference |
| decision | Evaluated condition with distinct outcomes |
| branch | Route selection with dispatch, probabilistic, external or unspecified mode |
| parallel_split / parallel_join | Concurrent activation / synchronization |

Only subprocesses may contain nested `steps`. Flattened children retain
`subprocess_parent`; parents must exist, be subprocesses and form an acyclic
hierarchy. Work kinds support operational relations, value classification,
cycle, waiting and changeover evidence. Queue/wait kinds support location and
waiting evidence. Control nodes do not carry operational fields. The
[applicability matrix](user_guide.md#node-applicability-matrix) is exhaustive.

### Canonical relation semantics

`handoff` and `rework` are structured transition objects. Handoff may state its
transfer type. Rework may state reason, frequency, note and extensions.
Frequency supplies basis, nonnegative numerator, positive integer denominator
and observation unit; numerator cannot exceed denominator. Optional evidence
references are nonblank. Full relation evidence survives exchange and inspection.
Explicit rework changes structural analysis and routing; it does not imply an
iteration count for modeled elapsed time.

### Timing semantics

`cycle_time` means active work; `wait_time` means waiting; `changeover_time`
means setup. Process `lead_time` is supplied observed, simulated, estimated,
planned or target evidence. `modeled_lead_time` is derived, never an authored
node timing field.

A measurement profile has basis, nonempty named results and a `primary` result
selector. Optional `analysis_input` names the analytical result. Observation
count and unit occur together; cohort, aggregation level, window, evidence
reference and extensions preserve supporting context. Methods use supported
core names or explicit namespaced extension names.

Renderers select primary; analyses select analysis_input. An absent analytical
selector does not inherit primary. Omitted evidence, explicit unknown
classification and measured zero retain distinct meanings. Supplied process
lead time never fills a missing modeled total.

Queue/wait evidence may use `{ref: work_step.wait_time}`. The target must be an
existing work step with a waiting profile. References do not chain or copy
measurements. Analysis avoids counting projected waiting twice and checks
coverage separately on every path. Presentation resolves references on copies.

### Scalar timing values

Each selected result must have a finite nonnegative numeric value and an explicit
supported unit: s, m, min, hr or d. Duration m means minutes. Conversion to
seconds must remain finite. Numeric text, Boolean and nonscalar selected values
fail; unselected supported statistics retain their supplied form. Presentation-only
profiles still require a valid primary duration.

### Normative semantic rules

- Supplied transition IDs are unique within the process and optional. Their
  namespace is separate from node IDs. Repeated identical canonical transition
  records are rejected, comparing every field including ID and evidence;
  mapping order does not matter and Boolean/numeric evidence stays distinct.
  Different IDs, outcomes, routes, labels or annotations may distinguish
  transitions sharing endpoints. FLO never silently deduplicates transitions.
- Lane IDs are unique in authored source, composed includes and canonical IR.
  Omitted or optional null lanes leave the collection unspecified and permit
  free-form node lane labels. An explicit `lanes: []` declares no valid lane IDs,
  so any node lane reference fails E1316. Nonempty declarations require every
  lane reference to resolve. Includes merge lane lists additively; omission,
  null or an empty list cannot erase existing declarations. Internal serialization
  retains unspecified as null and declared-empty as []; exchange omits
  unspecified lanes and preserves declared-empty lanes.
- Exactly one start and at least one end are required. Edges cannot enter start
  or leave end. Every endpoint resolves to a declared node.
- Every non-start node has a predecessor; every non-end has a successor. Every
  node is reachable from start and can reach an end.
- A decision has at least two outgoing edges with distinct nonblank outcomes.
  Only decisions use outcomes; only generic branches use route names.
- A generic branch has at least two outgoing edges, a valid mode and distinct
  supplied route names. Optional eligible resources resolve when declared.
- Fan-out belongs to decision, branch or parallel_split. Parallel split/join
  degree and paired reachability rules apply. Cycles remain valid graphs, but
  elapsed-time analysis refuses an unsupported iteration policy.
- Value classification belongs only to work kinds and is VA, RNVA, NVA or
  explicit unknown. Omission stays unclassified; FLO does not infer correctness
  of the author's classification.
- When collections are declared, references resolve even if the collection is
  empty. performed_by requires person resources; uses requires equipment.
  Lane/location references resolve against their declarations.
- Quantities are either positive integral counts (optional each unit and
  qualifier), or finite positive measured amounts. Optional canonical amount
  and unit occur together, share a dimension and describe the same amount at
  relative tolerance 1e-9, absolute tolerance 0. Conversion must remain positive
  and finite. Supported measure units are mg, g, kg, ml, l, mm, cm and m.
- Location `spatial` holds finite x/y coordinates and optional unit mm, cm, m,
  in or ft. Mixed supported units normalize to one physical frame for distances.

### Serialization relationship

Authored source uses steps/transitions; canonical exchange uses nodes/edges.
Every first-class field and supplied evidence profile survives internal
serialization. Generated exchange validation and schema drift checks protect
that boundary. Projections never manufacture edges from annotations or promote
operational values from metadata.

### Scope boundaries

Graph semantics, cross-references, provenance, unit conversions and derived
analysis remain domain-owned. Pydantic owns local shape and scalar contracts.
Renderer options remain separate from process semantics. Display annotations
use explicit extensions: `flo:publication` for footer_metrics/footer_notes and
publication_date; `flo:continuation` for outgoing/incoming edge tokens;
`flo:spaghetti` for a boundary overlay. Owner/version come from process fields.
Subprocess extensions may provide `detail_map_ref` as display text.

### Relationship to other documents

See [static analysis](engineering/compiler.md#static-analysis), [CLI diagnostics](user_guide.md#flo-cli-error-contract),
[the manual](user_guide.md#flo-reference-guide).

## Book-aligned contract

Status: accepted and implemented; final acceptance verified 2026-10-29.

This specification records the breaking contract accepted by the
[book-alignment conventions](user_guide.md#book-aligned-language-conventions).
The rules below govern timing, value classification, handoffs, rework and semantic metadata for the 0.5 series.

This breaking contract ships in package **0.5.0**, superseding published 0.4.3.
The document language marker remains `spec_version: "0.1"`; it is not a package
version or a guarantee that a 0.4.x consumer supports the new contract. Consumers
must target 0.5.0 explicitly and migrate their sources/projections; FLO does not
restore retired aliases. See the [migration guide](user_guide.md#migrate-to-flo-05).

### Terminology and instructional evidence

The current book's Wash n' Fold case is
simulated Friday 91: 39 orders, 65 Wash loads, 65 Dry loads, and five correction
records. Staging and readiness notification are separate activities.

| Book concept | Canonical FLO term | Meaning or deliberate distinction |
| --- | --- | --- |
| Active processing, P/T | `cycle_time` | Active work duration; not inter-departure cadence or total elapsed time. |
| Waiting, W/T | `wait_time` | Time before work or in an explicit waiting state. |
| Setup, S/T | `changeover_time` | Active setup/changeover, separate from waiting and processing. |
| Observed end-to-end lead time | process `lead_time` | Supplied profile with its own population, window, and basis. |
| Static modeled elapsed time | `modeled_lead_time` | Derived analytical result, never an authored work field. |
| Value-added, required non-value-added, non-value-added | `VA`, `RNVA`, `NVA` | Work classification. `unknown` is an explicit classification; omission is unclassified. |
| Comparable activity records, n | `observation_count`, `observation_unit` | Loads and orders are different populations; never substitute one count for another. |
| Statistical result | named `results` | Retain method, value, and unit; statistics are supplied, not computed by FLO. |
| Evidence and observation period | `evidence_ref`, `observation_window`, `cohort`, `aggregation_level` | Preserve provenance without fetching external event data. |
| Visible queue | `queue`, `wait_time.ref` | A structural waiting state; a direct reference projects another step's wait without adding a copy to totals. |
| Transfer of responsibility, information, material, or custody | `handoff` | Structured transition relation, with optional type. |
| Correction/repetition | `rework` | Structured transition relation, with reason and optional frequency population. |
| Flow objects | `items`, `consumes`, `produces` | Material or information objects and their work relations. |
| Performers and supporting equipment | `resources`, `performed_by`, `uses` | Person and equipment identities, distinct from flow objects. |
| Responsibility grouping and operational place | `lane`, `location` | Display responsibility versus physical operational location. |
| Non-language annotations | `extensions` | Explicit containment; no implicit analytical meaning. |

Human-facing summaries and diagrams use P/T (processing) and S/T (setup).
The machine keys `cycle_time` and `changeover_time` retain the meanings above.
FLO does not infer completion cadence (book C/T) or a product/mode transition
(book C/O) from these profiles, including when setup is measured zero.

The maintained acceptance fixture is `examples/reference/book_washnfold.flo`.
Its timing means and supporting statistics come from
`washnfold_representative_activity_summary.csv` in the book repository, checked
on the date above. `basis: simulated` reflects the case generator; these are
not observations of an actual laundry. The independent 39-order release wait
is not the 65-load Wash wait. Notification and correction queues reference
the corresponding work waits. The fixture preserves measured zero setup.

### Measurement profiles

A profile requires `basis`, a non-empty `results` mapping, and `primary`.
`basis` is `observed`, `simulated`, `estimated`, `planned`, or `target`.
`primary` and optional `analysis_input` name existing results. Renderers select
`primary`; analyses select `analysis_input`, without substituting the primary
when the analytical selector is absent.

Each named result has `method`, `value`, and `unit`. Core methods are `count`,
`sum`, `minimum`, `maximum`, `mean`, `median`, `mode`, `percentile`, and
`standard_deviation`. Other methods require a lowercase namespace and name,
for example `lss4py:trimmed_mean`. A percentile supplies
`parameters.percentile` from 0 through 100. Other method-specific parameters
belong in `parameters`. Non-scalar statistics can be retained; a selected
result that a duration consumer cannot interpret must fail or report an
explicit capability limitation, never become zero.

All results, including unselected ones, and their parameters must contain
portable JSON data: finite numbers, strings, booleans, null, lists and objects
with string keys. Sets, tuples, non-string keys and nonfinite nested numbers
are rejected rather than coerced or deferred to export.

`observation_count` is a positive integer and is paired with nonblank
`observation_unit`. Optional `cohort`, `aggregation_level`,
`observation_window`, and `evidence_ref` retain sample context. They do not
prove two measurements share a population. `extensions` is an explicit object.

A waiting reference is exactly `{ref: step_id.wait_time}`. Only queue/wait
nodes may project a work step's waiting profile. Targets must resolve directly;
references do not chain. The prefix preserves the complete nonblank step ID,
including Unicode, spaces and dots. Split at the final dot; no ASCII restriction
or slug conversion is applied. The field suffix remains the literal `wait_time`.
A reference contributes the underlying waiting evidence at most once on an
analytical path. Independent profiles remain independent.

`wait_before`, `crossover_time`, `transfer_time`, node `lead_time`,
`sla_target_seconds`, and timing under `metadata` are retired, with no runtime
translation. Process `lead_time` is a profile, not a reference. Selected duration
results require finite nonnegative numeric values and explicit supported units.

### Field inventory and ownership

Pydantic owns external shape, scalar constraints, and field applicability.
Domain validators own identities, graph meaning, reference resolution, unit
compatibility, analytical contribution, and provenance. Generated
`schema/flo_source.json` and `schema/flo_ir.json` describe authored and exchange
shapes. Internal IR stays plain dataclasses. JSON Schema captures structural
constraints; selector validity, field applicability, graph/reference rules, and
unit semantics also require FLO validation. Schema validation alone does not
establish semantic validity.

| Surface | Supported fields | Canonical representation and consumer |
| --- | --- | --- |
| Document | `spec_version`, `process`, `steps`, `transitions`, `lanes`, `include`, `includes` | Source compiler and include composition; canonical IR flattens steps into nodes/edges. |
| Process | `id`, `name`, `version`, `owner`, `business_units`, `items`, `resources`, `locations`, `render`, `lead_time`, `extensions` | Exchange process context; identity/relations, render-intent resolver, and measurement consumers. Collections occur only under `process`, including include fragments; there is no placement precedence. |
| Identity | `id`, `name`, `extensions`; lane `type` | Identity/reference validators, headers and lane layout. Lane type: role, team, system. |
| Work | `id`, `kind`, `name`, `description`, `lane`, `location`, `subprocess_parent`, `consumes`, `produces`, `performed_by`, `uses`, `value_class`, `cycle_time`, `wait_time`, `changeover_time`, `extensions` | First-class node fields; graph, timing, movement, value-stream, inspection, exchange, and rendering. |
| Queue/wait | Identity/display/hierarchy, `location`, `wait_time`, `extensions` | Waiting/reference validation, timing and queue rendering; no work measurements, value classification, or item/resource relations. |
| Control | Identity/display/hierarchy, `branch`, `outcomes`, `routes`, `extensions` where applicable | Pure flow selection/synchronization; no operational measurements, work relations, or location. |
| Branch configuration | `mode`, `policy`, `eligible_resources` | Graph branch validation, eligible-resource references, branch inspection. Modes: dispatch, probabilistic, external, unspecified. |
| Transition | `source`, `target`, `id`, `label`, `outcome`, `route`, `handoff`, `rework`, `extensions` | First-class edge fields; graph/structure analysis and rendering. |
| Named target | `target`, `id`, `label`, `handoff`, `rework`, `extensions`, or target-ID string shorthand | Owning step supplies source; the outcome/route key supplies selection. Inner outcome/route overrides are rejected. |
| Handoff | `type`, `extensions` | Structural handoff analysis. Type: responsibility, information, material, system, location, mixed. |
| Rework | `reason`, `frequency`, `note`, `extensions` | Structural rework analysis and relation presentation. |
| Rework frequency | `basis`, `numerator`, `denominator`, `observation_unit`, `evidence_ref` | Explicit affected count and population; numerator cannot exceed denominator. |
| Item | `id`, `name`, `kind`, `quantity`, `extensions` | Relation resolution, material movement, quantity exports. Kind: material or information. |
| Resource | `id`, `name`, `kind`, `quantity`, `extensions` | Performer/equipment resolution and quantity exports. Kind: person or equipment. |
| Location | `id`, `name`, optional `kind`, `quantity`, spatial coordinates, `extensions` | Location references and movement distances; spatial evidence has one first-class spatial container. |
| Quantity | `kind`, `value`, `unit`, count `qualifier`, measure `canonical_value`/`canonical_unit` | Typed count/measure boundary; Pint domain conversion and equivalence checks. |
| Spatial evidence | `x`, `y`, `unit` | Finite coordinates; spatial dimensional conversion remains domain-owned. |

The exhaustive [field inventory and applicability matrix](user_guide.md#book-aligned-supported-fields)
records each supported field, its meaning, validation owner, canonical form and
consumer. A drift test requires every boundary field to appear in that inventory;
a semantic-metadata architecture gate prevents new opaque core-field reads.
Collections belong only under `process` in complete source, include fragments and
canonical exchange. Top-level and metadata placements and legacy collection names
are rejected rather than translated. `equipment` remains a resource kind.
Nested subprocesses use only steps. Named branch targets use target. Source
attrs, top-level edges, alternate endpoint keys and location metadata/coordinate
aliases are rejected. Canonical constructors retain invalid supplied evidence
for explicit validation and do not coerce dictionary entries or promote context.


Relation frequency counts must be finite, numerator nonnegative and denominator
a positive integer, with numerator no greater than denominator. Basis and
observation unit are explicit; a supplied evidence reference must be nonblank.
Zero frequency remains distinct from omission. Relation extensions contain only
portable finite JSON data and never supply core semantics. Inspection retains
the complete relation objects, including evidence and annotations.

All diagrams distinguish supplied process lead time (including its basis) from
modeled totals when publication text is enabled. Canonical export preserves the
supplied profile; derived modeled results belong to inspection, not authored
exchange. Value-stream cards select primary results while their analytical
timeline uses analysis_input. Diagram labels resolve entity display names on
presentation copies without changing references or analytical identities.

### Canonical input integrity

Plain canonical dataclasses retain malformed supplied relation and measurement
values until explicit validation rejects them. Invalid list containers or
members must not become empty relations; invalid measurements or Boolean
handoff/rework values must not become absent evidence. Construction detaches
mutable supplied values without changing their meaning. Internal JSON
round-trips and exchange projections must preserve malformed values rather than
hide them through truthiness filtering.

Canonical relation shape failures use `E1310` (container) or `E1311` (member);
measurement shape failures use `E1301`; invalid structured edge relations use
`E1401`. Process `lead_time` must have profile shape. Selected duration
semantics are validated separately with `E1303`, as specified below.

Validated source operations reject malformed compiler output before inspection,
export or rendering runs. Omitted measurements remain absent; measured integer
and floating-point zero remain supplied values; valid empty relation lists and
structured relations retain their intended shapes. Retired context paths are rejected rather than normalized.

### Selected duration validation

For node `cycle_time`, `wait_time`, and `changeover_time`, including queue
profiles, both `primary` and any supplied `analysis_input` must select usable
durations. The same rules apply to process `lead_time`. Presentation-only
profiles still require a usable primary duration. An absent or null
`analysis_input` does not inherit `primary` or become measured zero.

Selected durations require finite, nonnegative numeric values, explicit
supported time units, and conversion to a finite number of seconds. Numeric
text and non-scalar values cannot serve as selected durations. Invalid selected
results fail with `E1303` before validated downstream consumers run. References
retain their identity; the owning work profile is subject to the same rules.

Unselected results remain supplied evidence and may contain supported
non-scalar statistics or non-time counts. Validation does not rewrite selectors,
coerce results, or use supplied process lead time as a derived modeled total.
Display continues to use `primary`, while analysis uses `analysis_input`.

### Graph identity

Supplied transition IDs are optional and unique within the process, independently
of node IDs. Identical full canonical transition records are invalid; distinct
outcomes, routes, IDs, labels or evidence may share endpoints. Comparison includes
all canonical fields and preserves Boolean/numeric distinctions in extensions;
mapping order is irrelevant. Records are rejected rather than deduplicated.
Lane IDs are unique across source/includes and canonical IR. Omitted or
optional null lanes are unspecified and allow free-form node lane labels;
`lanes: []` is a declared-empty collection and rejects all node lane references
with E1316. Nonempty declarations resolve every reference. Include lane lists
merge additively; omission/null/empty declarations do not erase existing lanes.
IR uses None for unspecified and [] for declared-empty. Internal JSON retains
null versus []; canonical exchange omits unspecified lanes and emits [] for
an explicit empty declaration. These cross-record
invariants require FLO validation in addition to the generated shape schemas.

### Boundary diagnostics

Pydantic errors are adapted to FLO diagnostics with an authored field path,
source location, and stable code. Existing specific codes remain where defined.
Generic unsupported fields use `E0220`, missing fields `E0221`, and invalid
local shapes/values `E0222`. These are FLO categories independent of Pydantic's
internal union arms, type names, and validation dumps. Unknown error categories
use the stable invalid-value fallback. Domain errors retain their domain codes.

Malformed authored entity and quantity shapes fail during compilation (stage 3),
retaining their specific `E12xx` codes. Dimensional compatibility and canonical
quantity equivalence remain domain validation errors (stage 4), including
`E1222`, `E1223`, and `E1224`.

Graph identity failures use `E1033` for an identical transition record, `E1034`
for a repeated supplied transition ID, and `E1035` for a repeated lane ID.
When both transition rules apply, duplicate ID is reported first. Source lane
identity failures remain an early structural check (stage 3); canonical lane
identity and transition duplicates fail domain validation (stage 4).

## Book-aligned supported fields

Status: accepted inventory, audited 2026-10-29. This table is checked against the boundary
models by `test_supported_field_inventory.py`. Adding an authored field requires
reviewing its meaning, applicability, validation, representation and consumer.
Opaque extensions are preserved and exported; they never implicitly supply
core measurements, item/resource relations or value classification.

Collections occur **only under process** in source, include fragments and
canonical exchange. Includes merge lists and recursive groups additively;
duplicate IDs are rejected. Top-level and metadata collection declarations are
rejected. `equipment` remains a resource kind, not a collection spelling.

| Contract | Fields | Applicability | Meaning | Validation owner | Canonical representation | Consumer |
| --- | --- | --- | --- | --- | --- | --- |
| `SourceDocument` | `transitions`, `lanes`, `include`, `includes`, `spec_version`, `process`, `steps` | Document | Process identity, steps, flow and portable includes. | source/models.py; source/composition.py | Flattened IR plus composition sidecar. | source/compile.py; inspection composition/readiness |
| `SourceFragment` | `transitions`, `lanes`, `include`, `includes`, `spec_version`, `process`, `steps` | Include fragment | Supplied document fields only; process owns collections. | source/models.py; source/composition.py | Merged into the authored document before compilation. | source/composition.py |
| `SourceProcess` | `version`, `lead_time`, `render`, `extensions`, `owner`, `business_units`, `items`, `resources`, `locations`, `id`, `name` | Process | Identity, observed/target lead time, collections, publication settings and annotations. | source/models.py; ir/validate.py; validate_render_intent.py | IR process identity/context, lead_time, items/resources/locations, render_intent and extensions. | inspection; export; publication; movement and value-stream analyses |
| `FragmentProcess` | `version`, `lead_time`, `render`, `extensions`, `owner`, `business_units`, `items`, `resources`, `locations`, `id`, `name` | Partial process | Only supplied process fields participate in include composition. | source/models.py; source/composition.py | Same process fields after additive collection composition. | source/composition.py |
| `SourceStep` | `name`, `description`, `lane`, `location`, `consumes`, `produces`, `performed_by`, `uses`, `value_class`, `cycle_time`, `wait_time`, `changeover_time`, `extensions`, `subprocess_parent`, `branch`, `outcomes`, `routes`, `id`, `kind`, `steps` | Node kind matrix below | Identity, work/wait evidence, resource/item references, flow selection and subprocess containment. | source/models.py; process/field_applicability.py; ir/validate*.py | Node first-class fields; branch control context; flattened nested children and generated edges. | timing/structure/movement/value-stream analyses; inspection; export; diagram layout/content |
| `NamedIdentity` | `id`, `name`, `extensions` | Process owner | Stable owner identity, name and opaque annotations. | source/models.py | IR.process_owner. | model inspection and exchange export |
| `BusinessUnit` | `id`, `name`, `extensions` | Process business units | Named organizational context; no lane-type field. | source/models.py | IR.business_units. | model inspection and exchange export |
| `SourceLane` | `id`, `name`, `extensions`, `type` | Lanes | Stable responsibility grouping and optional role/team/system classification. | source/models.py; ir/validate_relations.py | IR.lanes; Node.lane references. | swimlane layout; structural handoff candidates; exchange and inspection |
| `BranchConfig` | `mode`, `policy`, `eligible_resources` | Branch nodes | Selection mechanism, descriptive policy and eligible resource identities; no stochastic simulation. | process/contracts.py; ir/validate_graph.py; ir/validate_relations.py | Node.branch. | structural branch inspection; graph/path analysis and diagram layout |
| `SourceTransition` | `id`, `label`, `route`, `outcome`, `handoff`, `rework`, `extensions`, `source`, `target` | Explicit transition | Identity, endpoints, outcome/route, display label, structured relations and opaque annotations. | source/models.py; process/contracts.py; ir/validate.py | Edge first-class fields. | graph/structural analysis; exchange; relation evidence presentation |
| `OutcomeBranch` | `id`, `label`, `handoff`, `rework`, `extensions`, `target` | Named outcome or route | Annotated target or string shorthand; source endpoint and branch name supplied by owner. | source/models.py; source/_adapter_normalization.py | Edge, with owning step as source and name as outcome or route. | source/_ir_assembly.py; graph/structure and rendering |
| `MeasurementProfile` | `basis`, `results`, `primary`, `analysis_input`, `observation_count`, `observation_unit`, `cohort`, `aggregation_level`, `observation_window`, `evidence_ref`, `extensions` | Work durations; wait profiles; process lead time | Basis, named statistics, presentation/analysis selectors and provenance; omitted analysis does not inherit primary. | process/contracts.py; ir/validate.py; validate_waits.py | Node measurement or IR.lead_time profile, preserved verbatim. | timing analysis selects analysis_input; presentation selects primary; export retains full evidence |
| `MeasurementResult` | `method`, `value`, `unit`, `parameters` | Named measurement result | Method, supplied value and unit; percentile parameters or explicitly namespaced methods. Unselected non-scalar evidence is retained. | process/contracts.py; process/durations.py; ir/validate.py | Profile.results entry. | selected duration consumers; exchange evidence preservation |
| `MeasurementReference` | `ref` | Queue/wait waiting only | Direct work-step wait_time reference; no chaining or duplicate analytical contribution. | process/contracts.py; ir/validate_waits.py | Node.wait_time reference object. | timing/path analysis; render/shared/node_waiting.py |
| `HandoffRelation` | `type`, `extensions` | Transitions | Explicit transfer type, optionally unspecified; annotations do not alter inference. | process/contracts.py; ir/validate.py | Edge.handoff. | structural inspection; exchange; diagram evidence |
| `ReworkRelation` | `reason`, `frequency`, `note`, `extensions` | Transitions | Explicit repetition/correction with reason, population evidence, note and opaque annotations. | process/contracts.py; ir/validate.py | Edge.rework. | structural analysis; exchange; rework routing and diagram evidence |
| `ReworkFrequency` | `basis`, `numerator`, `denominator`, `observation_unit`, `evidence_ref` | Structured rework | Finite nonnegative affected count and positive integral population; numerator <= denominator. Zero is observed evidence, not omission. | process/contracts.py; ir/validate.py | Edge.rework.frequency; retained basis/unit/evidence_ref. | rate/count/frequency inspection and diagram evidence |
| `ItemContract` | `id`, `name`, `quantity`, `extensions`, `kind` | process.items | Named material or information identity, quantity and opaque annotations. | process/contracts.py; source/models.py; ir/validate_entities.py; validate_relations.py | IR.items; exchange process.items. | item relations; movement; value-stream flows; item/resource/exchange export |
| `ResourceContract` | `id`, `name`, `quantity`, `extensions`, `kind` | process.resources | Named person or equipment identity, quantity and opaque annotations. | process/contracts.py; source/models.py; ir/validate_entities.py; validate_relations.py | IR.resources; exchange process.resources. | performer/equipment and eligibility references; movement; named task presentation; export |
| `LocationContract` | `id`, `name`, `quantity`, `extensions`, `kind`, `spatial` | process.locations | Named operational place, optional type, amount and physical coordinates; spatial evidence has one container. | process/contracts.py; source/models.py; ir/validate_entities.py; validate_relations.py | IR.locations; exchange process.locations. | location references; dimensional movement; spaghetti location display; exchange |
| `CountQuantity` | `kind`, `value`, `unit`, `qualifier` | Declared entity quantity | Positive integral count of indivisible entities, each unit, optional descriptive qualifier. | process/contracts.py; ir/validate.py | Entity.quantity. | item/resource text and exchange; quantity validation |
| `MeasureQuantity` | `kind`, `value`, `unit`, `canonical_value`, `canonical_unit` | Declared entity quantity | Positive finite amount/unit and optional equivalent canonical amount/unit. | process/contracts.py; ir/validate_quantities.py; process/units.py | Entity.quantity. | Pint equivalence/dimensional checks; authored-unit export |
| `SpatialContract` | `x`, `y`, `unit` | Location spatial evidence | Finite two-dimensional coordinates and optional spatial unit. | process/contracts.py; ir/validate_quantities.py; process/units.py | Location coordinates/spatial object. | movement distance and spaghetti projection |

| `CanonicalNamedIdentityContract` | `id`, `name`, `extensions` | Process owner and business units | Strict identity, display name and explicit annotations; no lane classification. | process/contracts.py; process/contract_validation.py; ir/validate*.py | IR.process_owner and IR.business_units. | context inspection; process headers; exchange |
| `CanonicalIdentityContract` | `id`, `name`, `extensions`, `type` | Canonical lanes | Responsibility lane identity, display name, optional role/team/system type and annotations. | process/contracts.py; process/contract_validation.py; ir/validate*.py | IR.lanes. | lane reference validation; layout; inspection; exchange |
| `CanonicalNodeContract` | `id`, `kind`, `name`, `description`, `lane`, `location`, `subprocess_parent`, `branch`, `consumes`, `produces`, `performed_by`, `uses`, `value_class`, `cycle_time`, `wait_time`, `changeover_time`, `extensions` | Flattened exchange nodes | Node identity, kind, applicable first-class context, work/wait evidence and branch configuration. | process/contracts.py; process/contract_validation.py; ir/validate*.py | Node fields; source child declarations compile to flat parent links and edges. | graph/reference validation; analysis; exchange; all maintained diagrams |
| `CanonicalEdgeContract` | `source`, `target`, `id`, `outcome`, `route`, `label`, `handoff`, `rework`, `extensions` | Exchange edges | Resolved endpoints, optional identity, named control selection and complete structured relation evidence. | process/contracts.py; process/contract_validation.py; ir/validate*.py | Edge fields. | graph/reference validation; structural/movement analysis; routing; exchange |
| `CanonicalProcessContract` | `id`, `name`, `version`, `owner`, `business_units`, `lead_time`, `items`, `resources`, `locations`, `render`, `extensions` | Exchange process | Process identity, typed context/entities, supplied lead-time evidence, render intent and explicit annotations. | process/contracts.py; process/contract_validation.py; ir/validate*.py | IR first-class process context and internal identity. | context/entity validation; analysis/inspection; headers; exchange |
| `CanonicalIRContract` | `process`, `nodes`, `edges`, `lanes` | Exchange document | Complete process, nonempty flattened graph and optional responsibility lanes. | process/contracts.py; process/contract_validation.py; ir/validate*.py | IR, Node and Edge dataclasses. | canonical exchange validation; generated schema; downstream integrations |

`EntityGroup` adds an optional nonblank `name` and nonblank group keys whose
values are nested groups or lists. Group names preserve organization, while
identity/reference consumers traverse entity entries independent of group depth.

### Node applicability matrix

All kinds support `id`, `kind`, `name`, `description`, `lane`,
`subprocess_parent` and `extensions`. `lane` describes responsibility, while
`location` describes physical place. Optional operational fields cannot be
declared on an unsupported kind, even when an empty list is supplied.

| Kinds | Additional semantic fields |
| --- | --- |
| task, system_task, subprocess | location, consumes, produces, performed_by, uses, value_class, cycle_time, wait_time, changeover_time |
| queue, wait | location, wait_time (profile or direct reference) |
| decision | outcomes |
| branch | branch, routes |
| start, end, parallel_split, parallel_join | None |

Only subprocess supports nested `steps`. Control declarations occur directly on
steps. Named branch targets use `target`; explicit connections use `source` and
`target` under `transitions`.

### Presentation and analytical limits

Process supplied lead time retains its basis and primary result. Modeled lead
time uses analytical selectors on steps, remains separate, and may be unavailable
or a range. Inspection includes both and retains complete supplied profiles.
Canonical exchange preserves supplied evidence and does not invent a modeled
profile; derived results belong to inspection. Every diagram exposes distinct
supplied and modeled labels when supplied lead time exists and publication text
is enabled. Hiding headers/footers is an explicit display choice.

Relation inspection retains the complete handoff/rework objects, including
frequency population, basis, evidence, notes and extensions. Diagrams show human
relation summaries; extensions remain annotations in canonical exchange and
inspection rather than arbitrary text on a diagram. Performer/item/location
labels resolve declared names while reference IDs and analytical identities stay
unchanged. Quantities, spatial coordinates and evidence units are not inferred.

Graph identity is owned by `process/identity.py` (lane IDs) and
`ir/validate_identity.py` (transition IDs and full-record duplicates). Source
composition/compilation shares lane uniqueness; source diagnostics maps canonical
edge indices to explicit or named authored transitions. Distinct outcomes and
evidence on shared endpoints remain separate canonical records.

Lane declaration presence is semantic: `IR.lanes` is None when unspecified
(omitted or optional null source lanes), [] when explicitly declared empty, or
a nonempty list of declarations. `source/compile.py`, `source/composition.py`
and `ir/schema_projection.py` preserve this distinction;
`ir/validate_relations.py` enforces E1316 against any declared collection,
including []. Omitted/null declarations allow existing free-form lane labels.
Includes merge supplied lists additively; unspecified/empty input cannot erase
other declarations. Inspection may summarize no declared lane IDs for either
state, but does not manufacture declarations; exchange/internal output retains
the presence distinction.

## FLO CLI Error Contract

Purpose: define the normative CLI-facing error classes, exit-code meanings, and
stream/output behavior for FLO commands.

### Error class hierarchy

Implemented in `src/flo/errors.py`:

- `DomainError`
  - Base class for expected domain-level errors.
- `CLIError`
  - CLI-facing error wrapper with exit code mapping.
- `ParseError`
  - Parse/loading failures.
- `CompileError`
  - Adapter-to-model compilation failures.
- `ValidationError`
  - Semantic/schema validation failures.
- `RenderError`
  - Output rendering failures.

### Exit codes

Current mappings:

- `0` (`EXIT_SUCCESS`): success
- `1` (`EXIT_USAGE`): CLI usage or argument issues
- `2` (`EXIT_PARSE_ERROR`): parse error
- `3` (`EXIT_COMPILE_ERROR`): compile error
- `4` (`EXIT_VALIDATION_ERROR`): validation error
- `5` (`EXIT_RENDER_ERROR`): render or export I/O/rendering error
- `70` (`EXIT_INTERNAL_ERROR`): unexpected internal failure

### Stream conventions

- Primary command output and artifacts are written to `stdout` unless an
  explicit output destination is used.
- Diagnostics and errors are written through the CLI error path, which is
  `stderr`-oriented.
- Telemetry or logging output must not be emitted on `stdout` when commands
  return payloads such as SVG or JSON.
- Process-event inputs and raw attributes must not appear in stdout payloads,
  stderr diagnostics, logs, runtime spans, or ordinary artifacts except through
  an explicit telemetry-derived export permitted by the privacy policy.
- Input `-` means read from `stdin`.
- Output `-` means write to `stdout`.

### Render vs export contract

- Renderers and exporters are separate concerns and use separate registries.
  - Renderers (human-readable visualization) live under `src/flo/render`.
  - Exporters (machine-readable or report-style projections) live under
    `src/flo/process/export`.
- `--diagram` supports `swimlane`, `spaghetti`, and `sppm` for render output.
- With no explicit diagram or source render default, `flo render` selects
  `sppm`.
- `--profile`, `--detail`, `--orientation {lr,tb}`, `--show-notes`,
  `--subprocess-view`, shared autoformat controls (`--layout-wrap`,
  `--layout-max-width-px`, `--layout-target-columns`, `--layout-width`,
  `--layout-height`, `--layout-overflow`), and all SPPM render controls are
  render-only options.
- If `--export json`, `--export items`, or `--export movement` is
  selected, render-only options are rejected with usage exit code `1`.

### Renderer policy contract (pre-1.0)

- Rework edges render as dashed lines.
- Rework classification precedence is the explicit structured relation first, inferred back-edge
  findings second.
- Explicit rework semantics override inferred classification when they differ.
- Exact single-page SPPM bounds reflow before scaling. The default `safe-fit`
  policy preserves aspect ratio, scales only to the `0.75` legibility floor,
  and otherwise returns exit code `5` with requested bounds, natural bounds,
  required scale, and the floor. `error`, `expand`, and unrestricted `scale`
  remain explicit alternatives; `paginate` is publication-only.

### Validation diagnostics

#### Operation diagnostic report

`--diagnostics-format text|json` applies to render, export, validate, and inspect
commands and the implicit render entry point. Text is the default: actionable
warnings are visible on stderr without verbose mode; informational findings are
visible with verbose mode. JSON emits one report to stderr, including an empty
report for a successful operation with no findings. Artifact/report stdout
remains independently parseable. The existing `validate --format json` source
diagnostic record remains supported; the explicit operation-report flag takes
precedence when both JSON switches are selected.

The report has `report_version: "0.1"`, warning/error/info counts, and a
deterministically ordered `diagnostics` array. Each record contains code (which
can be null for an uncoded existing failure), severity, stage, message, optional
source/line/column/excerpt/field-path/suggestion, include chain, and `details`
retaining producer-specific data. Equivalent records differing only in delivery
stage are emitted once. Existing diagnostic codes and fatal exit mappings remain
unchanged; warning-only success remains exit 0.

`timing-incomplete` aggregates omitted applicable processing, queue/hold waiting,
pre-task waiting, and setup fields into one warning per operation. Details list
affected node IDs and fields. Explicit integer/floating-point zero is measured;
invalid declared values retain fatal source validation instead of becoming
missing-value warnings. Footer visibility and strict geometry do not suppress
or promote this warning.

Python operation results expose the same report and treat only error severity
as diagnostic failure. Render artifacts retain producer metadata and add an
`operation_diagnostics` report; programmatic rendering does not print it.
The legacy application `run_content` tuple remains available, with warning text
in its third element; structured command consumers use `run_operation`.

Semantic validation uses stable diagnostic-style prefixes in messages (for
example `E1003`, `E1101`) so failures are easier to script against and triage.

Graph identity diagnostics:

| Code | Meaning | Stage / exit code |
| --- | --- | --- |
| E1033 | Repeated identical full canonical transition record. | Validation / 4. |
| E1034 | Repeated supplied transition ID. | Validation / 4. |
| E1035 | Repeated lane ID. | Source structural compilation / 3; canonical domain validation / 4. |

These diagnostics locate the second declaration, including its originating file
when composed through includes. Transition records and lane declarations are
never silently removed. Canonical failures without a matching authored field
retain `edges[index]`, `edges[index].id` or `lanes[index].id` and do not invent a
source line. Explicit or named authored transitions use their authored path when
available. These checks apply before validated inspect, export and render output.

#### Structured diagnostic contract effective in 0.4

The 0.4 MVP extends parser, include, compiler, and validator diagnostics to one
typed record containing, where applicable:

- stable code and severity
- source file, line, and column
- FLO field path
- source excerpt
- suggested correction
- include chain

Human stderr and machine-readable output must be generated from the same typed
record so automation does not need to scrape prose. Sensitive telemetry input
and raw attributes remain excluded under the telemetry privacy policy.

Source structural failures carry authored field paths, including indices in
nested `steps` and first-class evidence fields. When that path is present
in the entry document, its YAML source mark supplies the location and excerpt.
Missing fields use the closest available enclosing mark. Existing compiler
codes and compile-error exit status remain in effect; model-library error dumps
are not the user-facing diagnostic format. Other producers retain their existing
location enrichment when adapted into the common operation report.
Included fragments undergo present-field shape validation before composition;
these structural failures retain compile exit `3`, originating-file paths,
authored indices, excerpts, and include chains. The complete composed model
still undergoes ordinary compiler and semantic/schema validation.

`flo validate --format json` emits this record as deterministic JSON through
the diagnostic stream. The default `--format text` renders the same record in
the compiler-style source excerpt format.

### Resource quantity diagnostics

Measured quantity canonical pairs retain the existing source/JSON syntax but
must now represent an equivalent amount. `E1222` reports incompatible
dimensions at `quantity.canonical_unit`; `E1223` reports unequal amounts at
`quantity.canonical_value` (relative tolerance `1e-9`, absolute tolerance `0`);
`E1224` reports a converted amount that overflows or underflows to zero.
These are validation failures (exit `4`), not warnings. The common report
retains authored collection/group paths, source excerpts, and repair guidance.
Existing malformed-value/unit codes remain unchanged. Export, inspect, and
render stop before producing a payload for invalid canonical quantities.

### Waiting evidence diagnostics

`E1504` rejects a wait_time reference on a non-waiting kind. `E1507` rejects
missing or invalid work-profile targets. `E1510` rejects reference chains.
These semantic validation failures retain source context and repair guidance.

`timing-projection-incomplete` warns when a queue-traversing path lacks the full
referenced work waiting evidence. Affected path elapsed totals and a complete
process lead-time range are unavailable. An unmeasured explicit hold joins the
aggregated `timing-incomplete` warning. These warnings do not turn otherwise
successful validate, inspect, export, or render operations into failures.

### Projection capability diagnostics

Unsupported diagram/backend projection requests are usage errors and must:

- return exit code `1` (`EXIT_USAGE`)
- include requested diagram and backend
- include supported backends for the requested diagram
- fail early before renderer dispatch

### Relationship to other documents

- Core language semantics live in `docs/user_guide.md`.
- Diagram meaning lives in the other files under `docs/engineering/`.
- This contract is the normative CLI/interface companion to the implementation
  in `src/flo/errors.py`.
- Process-event semantics live in `docs/engineering/interchange.md`; privacy and
  disclosure rules live in `SECURITY.md`.

## Model Inspection And Readiness

The model-inspection report is a deterministic summary of validated canonical
IR plus portable parser-owned source-composition context. It does not mutate
the model, execute the process, or turn source provenance and renderer advice
into canonical process semantics.

### Report contract

The initial report version is `0.1`. It includes:

- process identity, version, owner, business units, lanes, node count, and edge
  count;
- the entry source and root-relative included source paths;
- declared item, resource, and location counts and stable IDs;
- deterministic non-rework paths supplied by structural analysis;
- cyclic regions and self-loops with canonical internal and boundary-edge
  evidence, using the static-analysis cycle-region contract;
- the default view and sorted named render-intent views; and
- complete supplied process lead-time evidence, modeled timing and structured
  handoff/rework relation evidence; and
- structural diagnostics plus readiness for any explicitly requested analysis
  or diagram.

The report emits sorted, indented JSON with a trailing newline or concise text.
Identical validated input, portable source composition, and request options
produce byte-identical JSON.

### Validation and missing data

Ordinary parsing, composition, compilation, semantic validation, and schema
validation complete before a report is built. Invalid authored data therefore
fails through the ordinary structured error path rather than appearing as a
successful readiness result.

A valid model can still be incomplete for a projection. Readiness uses three
statuses:

- `ready`: required data and supported semantics are available;
- `partial`: the operation remains meaningful but optional data or a bounded
  semantic limitation affects completeness; and
- `unavailable`: required data or runtime support is absent.

Findings classify missing required data, missing optional data, semantic
limitations, and unsupported capabilities separately. Readiness advice is a
derived analysis result and never changes authored handoff, rework, location,
timing, or flow semantics.

### CLI

`flo inspect <path> --analysis model` emits the report. Optional
`--for-analysis timing|structure` and
`--for-diagram sppm|swimlane|spaghetti|value_stream` requests add readiness
results. Those options are rejected for timing and structural reports so their
meaning cannot silently change based on command context.

The entry source is reported as a portable filename, `<stdin>`, or `<memory>`.
Includes are root-relative paths in stable order; absolute checkout paths are
not part of deterministic report identity.

## FLO Render Capabilities

Purpose: define the normative projection capability contract for supported
diagram render surfaces.

### Scope

This specification defines which diagram surfaces are supported by each render
backend and how unsupported combinations must be handled.

Core language semantics are out of scope; this spec only covers projection
capability.

### Capability Matrix

Current support matrix:

| Diagram | Backend | Current tier | Release acceptance boundary |
| --- | --- | --- | --- |
| swimlane | svg | maintained | Yellow Belt 0.5 |
| spaghetti | svg | maintained | Yellow Belt 0.5 |
| sppm | svg | stable for single-page White Belt; maintained beyond that scope | White Belt 0.4 |
| value_stream | svg | maintained | Green Belt 0.6 |

Swimlane, spaghetti, SPPM, and value stream are the maintained renderer
families.

### Runtime Contract

When a user requests a diagram and backend pair:

1. If the pair is supported, rendering may proceed.
2. If the pair is unsupported, FLO must fail early with a usage-level CLI error.
3. FLO must not silently downgrade or switch backends for unsupported requests.
4. The only supported render backend is `svg`.

### Authority

Machine-readable runtime matrix is implemented in:

- src/flo/render/capability_matrix.py

This document is the normative human-readable specification that mirrors the
runtime matrix.

### Diagnostics Contract

Unsupported projection requests must emit actionable messages that include:

- requested diagram
- requested backend
- supported backends for that diagram

This keeps CLI behavior scriptable and understandable for both local use and CI.

### Single-page SPPM compatibility and promotion

The White Belt acceptance surface covers canonical process projection, LR/TB
orientation, decision and queue shapes, work cards, explicit rework and handoffs,
subprocess projection, parallel structure, timing labels, built-in themes, and
single-page SVG geometry. Dedicated generic-branch geometry, multi-page
publication, and child-map publication acceptance remain outside this promotion.

- Identical canonical input, resolved options, renderer/ELK versions, and supported
  platform must yield identical SVG bytes. Equivalent physical size requests
  resolve consistently at 96 CSS pixels per inch.
- Explicit width/height requests use px, in, cm, or mm. Default safe fitting
  preserves aspect ratio and fails below the 0.75 fit scale; authors can explicitly
  choose expansion or unrestricted scaling. Unrestricted scaling is not a
  legibility guarantee.
- A patch may improve layout and typography with reviewed golden changes. Exact
  coordinates and font-dependent glyph bounds are not cross-version compatibility
  promises; process identities, edges, labels, and measured timing meanings must
  remain intact.
- Built-in themes retain non-color cues: distinct queue/decision shapes, labeled
  branches, dotted correction connectors, and visible VA/RNVA/NVA class text when
  a work card declares that class. The monochrome SPPM surface uses neutral grays.
- Semantic validation, final-SVG geometry, deterministic artifacts, theme contrast,
  physical sizing, installed-package, and SVG-consumer checks are acceptance
  gates. Passing goldens alone does not promote a renderer.

Single-page promotion is supported by the
[candidate acceptance record](../tests/evidence/white_belt/white_belt_candidate_acceptance.md),
including clean Linux/macOS installed-wheel and browser glyph measurements.
Broader publication surfaces retain their existing maintained status.

## Book-Aligned Language Conventions

FLO language design follows the domain concepts and practitioner terminology
established in the modern process-improvement book.

This decision applies to:

- authored field names and nesting;
- process, step, relation, and measurement concepts;
- definitions shown in user documentation and diagnostics;
- analysis and renderer labels;
- maintained examples and conformance fixtures; and
- the order in which belt-specific language capabilities are introduced.

The book is the domain-convention authority, while FLO specifications remain
the normative machine contract. Book terminology must be translated into an
explicit FLO specification, schema, validation rule, and acceptance example
before it becomes implemented language behavior. A book revision does not
silently mutate a released FLO contract.

When an existing FLO term differs from the book:

1. use the book term unless a documented semantic distinction requires a
   separate FLO concept;
2. record that distinction in a normative specification;
3. avoid compatibility aliases whose only purpose is to preserve pre-1.0 FLO
   terminology; and
4. update source, canonical exchange, analysis, rendering, examples, and
   documentation as one coordinated semantic change.

Core book concepts that participate in validation, analysis, rendering, or
public exchange are first-class typed language fields rather than unstructured
metadata. FLO may retain an explicit extension boundary for non-language data,
but extension fields do not acquire process meaning implicitly.

The [reference process](../examples/reference/book_washnfold.flo) demonstrates these conventions.

### Consequences

Positive consequences:

- book readers encounter familiar language in source files, diagnostics, and
  diagrams;
- teaching material, examples, validation, and analysis share one vocabulary;
- pre-1.0 aliases and unused fields can be removed instead of becoming
  permanent compatibility obligations;
- semantic differences must be deliberate and documented rather than emerging
  from implementation details; and
- belt-specific language work remains tied to accepted instructional needs.

Costs and constraints:

- aligning existing syntax is intentionally breaking;
- repository examples, schemas, tests, renderers, and documentation must move
  together when terminology changes;
- the book extraction must be maintained as the instructional source evolves;
  and
- FLO still needs formal definitions where practitioner terminology alone is
  insufficient for deterministic validation or analysis.

## Quantity Validation And Units

Configuration uses one Pydantic model at the existing application validation
boundary. A declarative TOML mapping replaces the procedural flatteners. Values
are validated after preset selection and CLI overrides; consumed containers must
still be tables. Integer strings and whole-number floats are accepted; booleans,
fractional integer values, and non-finite dimensions are rejected. Existing
option aliases, precedence, omission, and theme ownership remain intact.

Pint owns spatial, duration, and measured-quantity conversion through
`flo.process.units`. FLO retains the supported-unit vocabulary. One lazily
initialized registry serves these consumers;
ordinary application import does not import Pint or create a registry.

The shared derived location index converts mixed supported units to metres.
Both movement inference and SVG projection consume that index. Homogeneous maps
retain their existing scale, and canonical quantities are never rewritten.
The contract is specified in [Spaghetti Map](engineering/rendering.md#spaghetti-map).

### Trial assessment

Keep the spatial trial: it replaces the identical-unit limitation and produces
identical SVG for equivalent mixed-unit and metre coordinates. Tests cover both
movement channels, nonzero endpoints, all supported conversions, reverse routes,
input immutability, unsupported units, invalid numeric evidence, and overflow.
The cost is one runtime dependency plus its `flexcache` and `flexparser`
dependencies and registry initialization on the first conversion.
This assessment does not claim a measured performance improvement.

### Duration integration

After common diagnostic delivery, the duration migration uses that same lazy
registry. The boundary explicitly maps FLO's `s`, `m`, `min`, `hr`, and `d` to
Pint time units. Duration `m` means minutes; spatial `m` remains metres.
Pint's additional unit names, expressions, and dimensions do not become
accepted FLO duration syntax.

The conversion inventory and ownership are:

| Surface | Responsibility after migration |
| --- | --- |
| `flo.process.units` | Duration allowlist, explicit aliases, and Pint conversion through the existing registry. |
| `flo.process.durations` | Finite nonnegative scalar checks and normalization to seconds; the handwritten seconds-per-unit table is removed. |
| IR validation and timing analysis | Retain existing validation codes, timing states, and analysis arithmetic while consuming the shared normalization boundary. |
| SPPM timing metadata and publication footer | Use shared conversions for minute labels; retain authored processing/setup labels and footer unit-selection policy. |
| Inspect text and value-stream SVG | Use shared conversions while retaining their existing seconds/minutes/hours selection and formatting. |

The canonical `{value, unit}` records, measurement identity/references, omissions,
and authored numeric types are not rewritten. Explicit zero remains measured.
Invalid or non-finite values, including conversion overflow, follow the existing
source-aware error or analysis-diagnostic paths rather than being treated as
missing data or leaking library exceptions. This duration change alone does not
alter resource quantity validation.

Compatibility fixtures cover every supported source/target duration unit,
the minute/metre distinction, case/whitespace handling at the existing scalar
boundary, rejected library-only units, zeros, overflow, authored exchange,
CLI/API reports, display policy, and lazy/shared registry use. Existing timing,
diagnostic-delivery, and SPPM artifact baselines remain verification gates.

### Measured resource quantity integration

The canonical-equivalence policy was selected on 2026-10-25: a measured
quantity's optional `canonical_value` and `canonical_unit` must describe the
same amount as its authored `value` and `unit`, not merely a compatible
dimension. The comparison uses relative tolerance `1e-9` and absolute
tolerance `0`, measured against the larger absolute amount. Tiny positive
quantities do not acquire a fixed absolute-error allowance.

The supported measure vocabulary remains `mg`, `g`, `kg`, `ml`, `l`, `mm`, `cm`,
and `m`. Pint converts only within a dimension through the existing registry.
No new FLO syntax, unit expressions, or Pint objects enter source or JSON.
Measured/spatial `m` means metres; duration `m` remains minutes.

This is an intentional validation-semantics tightening, not a syntax change:

- `250 g` with canonical `0.25 kg` is valid and remains authored that way.
- `250 g` with canonical `99 kg` fails with `E1223`.
- `250 g` with canonical `0.25 l` fails with `E1222`; no material density or
  mass-to-volume conversion is inferred.
- A canonical conversion that overflows or underflows to zero fails with
  `E1224` rather than being compared as infinity or zero.
- Omitting both canonical fields remains valid; validation does not synthesize
  them or rewrite either pair. Existing malformed-value and unit codes remain.
- Count quantities retain integer `value >= 1`, optional `unit: each`, and
  qualifiers. Measured values remain finite and strictly positive, unlike
  durations where zero is a valid observation.

The same checks apply to items, resources, locations with quantities, and
legacy material/equipment/worker collections, including nested groups.
New failures carry the authored quantity field path, excerpt, repair guidance,
and validation exit code 4 through the common CLI/API report. The normative
contract is in [Core Language](user_guide.md#flo-core-language).

Consumers retain authored evidence: canonical JSON preserves both quantity
pairs, and ingredient/resource text continues to display the authored amount.
Schemas keep the existing shapes; cross-field dimensional/equivalence checks
are semantic validation, like reference and graph rules.

### Remaining boundaries

The next source-model design should preserve explicit `{value, unit}` exchange
records and authored units. Pydantic should replace handwritten shape and field
checks. Pint should perform dimensional compatibility checks and conversions
inside measured-quantity consumers. No Pint objects or library-specific strings
should become the JSON interchange contract.

Keep dimension and process meaning separate: processing and waiting durations
share a time dimension but have different roles; worker and material counts
retain entity meaning even when physically dimensionless. Continue explicit
reference, graph, timing-state, and measurement-provenance validation.

The duration boundary maps FLO's `m` alias explicitly to minutes; measured and
spatial `m` mean metres. Canonical measured quantities use the equivalence
policy above. Mass-to-volume conversion would require a separate accepted
material-information contract and is not implemented.

Source shape validation and duration conversion preserve existing language
behavior. Measured quantities add the explicit semantic checks above without
changing syntax. Internal geometry and analysis dataclasses remain appropriate;
a general Pydantic/Pint wrapper framework is not needed. Any later migration must delete superseded validation/conversion
code and preserve source-aware diagnostics and schema conformance.

## Wait Time vs Changeover Time Semantics

Waiting measures time before setup or work begins.
Changeover measures preparation for the next job.
Record a queue explicitly when the delay belongs to a shared buffer.
Counting the same interval on a queue and its receiving task inflates lead time.

## Migrate to FLO 0.5

Package **0.5.0** introduces the breaking book-aligned source and exchange
contract. Published **0.4.3** remains the old contract; the two package versions
must not be treated as interchangeable. Source documents still declare
`spec_version: "0.1"`. Package identity, not that language marker alone,
distinguishes these producer/consumer revisions.

### Authoring changes

Use first-class fields on steps: `value_class`, measurement profiles,
`performed_by`, `uses`, `consumes`, `produces`, and `location`. Define items,
resources and locations under `process`. Move non-language annotations into
explicit `extensions`; semantic `metadata`, scalar timing, `workers` and retired
collection/endpoint aliases are rejected rather than promoted at runtime.

A duration is a supplied profile, for example:

```yaml
cycle_time:
  basis: observed
  results:
    mean: {method: mean, value: 1, unit: min}
  primary: mean
  analysis_input: mean
```

Choose the actual basis, population and statistics from your evidence. Do not
invent them during migration. `primary` selects presentation; optional
`analysis_input` independently selects modeling. Retain supporting results,
observation counts/units, cohorts, windows and provenance. Preserve measured
zero, unknown and omitted values as distinct states. Every result and parameter
must be finite portable JSON data, even when unselected.

Queue/wait references use `{ref: step_id.wait_time}` and resolve directly to a
work step's waiting profile. Full nonblank IDs, including Unicode and dots, are
preserved; references split at the final dot. References cannot chain.

Transitions use structured `handoff` and `rework` objects. An explicitly authored
empty object such as `rework: {}` denotes a relation; omission denotes none.
Boolean relation flags are rejected. Keep any supplied type, reason, frequency,
denominator, basis, note and extensions intact.

See the [normative contract](user_guide.md#book-aligned-contract),
[field inventory](user_guide.md#book-aligned-supported-fields) and maintained
`examples/reference/book_washnfold.flo` fixture for complete shapes and semantics.

### Export consumers

Target and test against `flo-lang==0.5.0` when adopting this contract. Update
consumer projection models for structured relations and first-class
`value_class`; do not read retired classification metadata. Check presence with
`is not None`, not truthiness: `{}` retains its relation meaning. Consume the
supplied profiles and explicit selectors without silently replacing missing
analytical evidence with a displayed statistic.

The machine fields `cycle_time` and `changeover_time` retain their documented
processing/setup meanings. Human output uses **P/T** and **S/T**, not completion
cadence C/T or product/mode transition C/O. Numerical values and machine keys
are preserved.

### Acceptance and team boundaries

Before upgrading a consumer, validate native source fixtures, render and export
with the installed 0.5.0 wheel, then run the consumer's actual projection and
policy tests on those exports. Include empty relations, profile selectors,
Unicode waiting references and measured zero. FLO's own tests preserve these
producer contracts; they do not certify an independently maintained consumer.

The book and lss4py teams own their respective source and integration migrations.
Their acceptance remains pending until they test the target package. MPI
presentation ownership and the pinned palette comparison procedure are recorded
in [render themes](engineering/rendering.md#mpi-palette-ownership). No peer
repository migration or new asset redistribution is performed by this release.
