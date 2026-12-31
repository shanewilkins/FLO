# Formal semantics

These studies examine what a FLO description entails.
Earlier trials retain their experimental vocabulary.
The [specification](../language_specification.md) settles current rules.

- [Elaboration and observable behavior in FLO](#elaboration-and-observable-behavior-in-flo)
- [FLO semantics — Findings from Studies I–IV](#flo-semantics--findings-from-studies-iiv)
- [Process refinement and composition](#process-refinement-and-composition)
- [First-Class Process Families And Variants](#first-class-process-families-and-variants)
- [Study IV — What survives composition?](#study-iv--what-survives-composition)
- [Study III — When do two descriptions mean the same thing?](#study-iii--when-do-two-descriptions-mean-the-same-thing)
- [Collection syntax, Experiment II — What does “each” tell us?](#collection-syntax-experiment-ii--what-does-each-tell-us)
- [Study II — What does silence mean?](#study-ii--what-does-silence-mean)
- [Study I — When is it a process variant?](#study-i--when-is-it-a-process-variant)
- [FLO semantics working notes](#flo-semantics-working-notes)

## Elaboration and observable behavior in FLO

Formal paper outline · All propositions below are conjectures for review.

### 1. Scope

Start with finite acyclic [S1](../language_specification.md). Treat input as an ordered stream of already parsed YAML nodes with positions. A theorem beginning here says nothing about agreement between YAML parsers. Extend to fixed parallel arms before considering iteration or repetition.

### 2. Syntax and binding

Define the file environment, lexical use paths and the resolved expression. State a uniqueness theorem for well-formed inputs up to representation sharing and source annotations. Prove uniqueness of lookup from key constraints and uniqueness of elaboration by induction on the acyclic dependency order. Use [D and the negative cases](../../tests/fixtures/compiler/s1/README.md) to test the hypotheses. Analyze totality and error selection separately.

### 3. Meaning of a completed visit

Give each atomic occurrence a use path and visit identity. Define order on occurrences and retain process entry and exit as separate observations. Specify which objects, outcomes and times a projection observes. Distinguish an incomplete prefix from a failed completion.

### 4. Equivalence under projection

Compare (P then Q) then R with P then (Q then R). Attempt associativity for completed atomic order after erasing anonymous grouping and matching corresponding leaves. Retaining intermediate boundaries may distinguish the terms. Exhibit that counterexample before claiming unrestricted equality.

### 5. Substitution and refinement

Define an interface map on entry, exit, objects and results. Investigate preservation of external order and elapsed time under substitution with matching boundaries and clock. Show how adding parent time a second time breaks the measurement claim. Test an observer that distinguishes two results with the same destination.

### 6. Evidence and lowering

For fixed assumptions and a fixed claim, model stronger evidence by inclusion of compatible history sets. Investigate preservation of decisive judgments when the smaller set remains nonempty. Treat changing assumptions and inconsistent evidence separately. Reserve a compiler preservation theorem until the target IR has an independent semantics.

### 7. Proof record

For each proposition record quantified domains, side conditions, proof status and a smallest failed case if known. Link [controlled studies](formal_semantics.md#flo-semantics--findings-from-studies-iiv) as sources of counterexamples. State separately which properties were proved, checked on finite instances or left open.

## FLO semantics — Findings from Studies I–IV

**0.5.3 design record.** The [white paper](../white_paper.md#the-semantics-of-flo)
summarizes the [detailed semantics](../language_specification.md#the-semantics-of-flo). Read the
[philosophical conclusions](#philosophical-conclusions) for the reasoning
behind them and the [proof record](#7-proof-record) for research questions.
Studies I–IV are complete. They used simulated records, reference descriptions
and controlled counterexamples. They establish limits of particular
interpretations. They do not establish practitioner comprehension or
the superiority of one mathematical formalism.

### Seven semantic structures

**Settled for the white paper.** FLO uses a tree of process expressions
for composition. The seven structures below identify the questions the
semantics must support. They do not prescribe seven syntax forms or an
implementation architecture.

| Structure | Question | Commitment |
|---|---|---|
| Composition | What is the work made of? | Interpret a compound process from its constituent processes and their manner of combination. Preserve named boundaries and outcomes. |
| History | What happened? | A run has a history of particular occurrences, objects and relationships. It may be incomplete, unsuccessful or deviant. |
| Identity | Which work are we talking about? | Establish which undertaking a run belongs to independently of whether it meets a standard. Identify the objects and occurrences involved. |
| Equivalence | In what respects are these cases alike? | State the criterion under which distinctions can be ignored. Observed variants depend on that criterion. |
| Conformance | Did the work meet expectations? | Assess a history against a specified, applicable reference. Evidence may leave the verdict open. |
| Refinement | What survives a change of detail? | Specify the correspondence between levels and the properties it must preserve. Naming a group adds no work. |
| Observation | How do we know? | Relate evidence to what it concerns, with provenance, coverage and uncertainty. Measurement specializes this relationship by specifying a quantity and a procedure. |

A well-formed description can identify a process that gets stuck. Workflow
soundness is a property to investigate. A run remains an instance of the
undertaking even when its history contradicts the applicable standard.

Consider one question a laundry manager might ask. *Can we notify this
customer yet?* An answer depends on the order's loads, the meaning of
ready, any required checks, the applicable standard and what is known
about this order. A diagram of activity order alone cannot settle it.
FLO should let the reader identify which fact is missing.

### Philosophical conclusions

#### What a map claims

A process exists independently of the map. A current-state map proposes
an empirical account of the world. The author can sincerely believe it
and still be mistaken. Describing a standard identifies an expectation.
Describing a proposal identifies a possible change. Keep the purpose of
the account distinct from the meaning of the work it describes.

Adopt a **compositional, model-theoretic** account. A tree gives the way
expressions are assembled. A path down it shows containment. The
operators determine ordering, alternatives and reunion. A description
combines that expression with claims about the work. Its denotation is
the class of possible models satisfying those claims in scope. Models
include facts about rules as well as histories. Otherwise ignorance
about permitted order collapses into permission to choose either order.

An instance is an undertaking with an origin and continuity. The order
ticket can help establish that undertaking. One order can also be the
subject of a complaint and a refund. A single wash can serve multiple
orders. Distinguish process, variant, revision, run, occurrence and object
identities. A case ID in a particular log is evidence for a correspondence.

#### How to avoid defining away a deviation

Use an applicability predicate $A_D(r)$ for scope and a separate behavioral
test $B_D(H(r))$ for case requirements. Establish scope independently of
the particular behavior being tested. Evidence may establish both, but
the inclusion rule must admit counterexamples. Classify an express
order by the service bought. Test whether it received priority. Keep it
in the population when it went through the ordinary queue.

Give composition operators precise meanings within that scope. Distinguish
“always”, “usually”, “required” and “observed here”. A known departure
challenges a universal account of practice. It need not challenge the
accuracy of a description of the standard. The description can also be
faithful when the business has no way to complete a particular case.

#### What adequacy requires

Judge form, consistency, reference to the right work, empirical adequacy,
measurement validity, analytical reasoning and fitness for purpose
separately. A description that says almost nothing may fit every record.
A good abstraction retains the distinctions the investigation needs.
An observed association can support a hypothesis. Assessing its causal
warrant belongs to empirical investigation.

An observation can be partial, uncertain or misleading. Questions about
what occurred must stay open when compatible histories disagree. Unknown
is a judgment about information. Begin with classical truth within
each model and diagnose conflicting assumptions separately.

Measurement specializes observation. Let $q$ be the intended quantity,
$o$ a deterministic recording procedure and $m$ a calculation on its
output. Exact recovery means $m(o(h))=q(h)$ for every relevant history.
Such a calculation exists on the observed range exactly when histories
with the same recorded evidence have the same quantity value. If the
instrument loses a distinction the quantity needs, calculation alone
cannot restore it. This gives measurement system analysis a concrete
question without adding a measurement operator. No assumption of perfect
or deterministic instruments is required for the general observation
relation.

#### What has to survive change

Name the transformation and the observation before asserting invariance.
Inline expansion, changing a service standard and replacing an instrument
have different obligations. Under refinement, compare the same run across
resolutions. For a quantity promised to survive, measuring before or
after forgetting the detail should agree. A new instrument or changed
population may warrant a new baseline. Breaking a step into parts cannot
manufacture measurements of those parts.

This is the common ground with lss4py. An analysis needs to know which
work, cases, boundaries, units and evidence a value concerns. Preserve
the distinction between a history and a reconstruction from records.
Decisions about package interfaces and future extensions remain deferred.

### Findings

#### I. What counts as a variant?

The same 39 simulated orders yielded four activity sequences, two after
counting wash and dry once per order, and one after also hiding correction.
Riverside's current and proposed descriptions share routing while timing
fields change on six steps. The two laundry revisions share a process ID
while ending at different customer milestones.

A declared alternative within a family, a pattern discovered in evidence
and a departure from an applicable standard answer different questions.
A team can investigate a recurring workaround, adopt it as standard work
or eliminate it. Describe work and observations independently and make
their correspondence explicit. A family relationship can carry selection
without adding a composition operator. Preserve observations that have
no match in the description.

[Study I and decision table](formal_semantics.md#study-i--when-is-it-a-process-variant) · [Results](../../scripts/studies/data/process_identity_study.json)

#### II. What does the description establish?

All 39 orders entered the folding queue when the last recorded load
finished drying. That regularity supports investigation of a release rule.
It cannot establish by deduction that earlier entry was forbidden. On
WNF-003, substituting the wrong load preserved every time and count.
Moving entry 0.6 minutes earlier preserved membership but left a load
unfinished. The question needs both the expected roster and the boundary
at which readiness matters.

An empty reinspection register settled nothing until its coverage was
certified. Even then, authorization remained open. Keep negative inferences
within the scope that warrants them. Start with classical reasoning over
compatible accounts. For a consistent description, agreement can settle
a question and disagreement leaves it open. Conflicting premises need a
diagnosis. A third truth value inside each account was unnecessary here.

Ask whether drying one load must wait for the last washer. Requiring
precision can surface tacit knowledge. Preserve an honest gap when the
answer requires investigation. Statistical and causal analysis can assess
the strength of evidence for a claim. FLO needs to express the claim and
its warrant precisely.

[Study II and decision table](formal_semantics.md#study-ii--what-does-silence-mean) · [Results](../../scripts/studies/data/knowledge_omission_study.json)

#### III. What does equivalence preserve?

Finance and technical review can finish in either order under both
parallel work and a choice between serial orders. Only parallel work
admits the four overlapping start and finish sequences in the trial.
Even restricting attention to serial work, knowing that either order
is allowed differs from having yet to establish the rule. Both leave
the same two sequences possible.

The other four comparisons distinguish inspection count from definition
count, assignments from a team roster, guaranteed completion from an
available exit, and compliance from the observed case alone. State the
question before treating descriptions as interchangeable. To ask what
happened, compare histories. To ask what freedom staff have, compare the
rules still compatible with the description.

[Study III and decision table](formal_semantics.md#study-iii--when-do-two-descriptions-mean-the-same-thing) · [Results](../../scripts/studies/data/equivalence_study.json)

#### IV. What can be composed or replaced?

Ordinary sequence associated in the trial. Empty work acted as a two-sided
identity for the tested paths. All twelve permutations of whole arms and
labeled alternatives preserved the tested facts. Inlining a use with its
identity intact preserved its caller. Four counterexamples bound those
results.

- Reversing two nested names changed immediate ownership even when both
  names contained exactly the same leaf.
- Swapping acceptable and corrected left the current destination unchanged.
  A caller that handled correction differently exposed the swap.
- Three arrows reached a join for three required arms even after one arm
  escaped. Another arm supplied two alternative incoming edges.
- Adding a retry kept every caller connection intact while introducing a
  possible infinite path.

Allow composition to build larger processes with compatible boundaries.
Regroup anonymous sequences only where the claimed observations survive.
A matching interface supports a local substitution claim. A promise of
eventual completion needs further justification.

[Study IV and candidate rules](formal_semantics.md#study-iv--what-survives-composition) · [Results](../../scripts/studies/data/composition_study.json)

### What the literature settles

Leemans, Fahland and van der Aalst define process trees recursively over
activities and silent work. They give trace interpretations for sequence,
exclusive choice, parallel composition and structured looping, and describe
their translation to sound block-structured workflow nets.
[Discovering Block-Structured Process Models From Event Logs, pp. 4–5](https://www.vdaalst.com/publications/p719.pdf#page=4)

Classical workflow soundness requires that completion remain reachable
from every reachable marking, that reaching the final place leave no
other work outstanding, and that each transition be usable on some run.
[Van der Aalst, Definition 5](https://www.vdaalst.com/publications/p471.pdf#page=8)

This clarifies the retry example. A process can always offer a way out
while allowing repeated retries forever. Study IV challenged guaranteed
termination. It did not demonstrate a violation of classical soundness.

**Reuse the established result for the matching fragment.** Specify which
FLO constructs correspond to those operators and under which assumptions.
If the correspondence is by definition, cite the result. If a rule changes
control flow, justify the correspondence before extending the guarantee.
In particular, a jump to an arbitrary earlier occurrence needs separate
treatment from a structured loop. A named result that redirects a caller
also needs a precise interpretation. Merely writing either as a tree
does not discharge those obligations.

A different question is whether a translation preserves what FLO says.
For a specified observation, one direction rules out invented behavior,
the other rules out lost behavior. Equality of completed activity traces
cannot establish preservation of named outcomes, ownership or overlap.
A claim of completeness for an inference system would need a specified
set of judgments and rules. None of these claims is necessary to define
the language in the white paper. Reserve proofs for specific guarantees
we actually offer.

## Process refinement and composition

**Research proposal.** The language specification governs adopted behavior.


### Release scope

FLO has committed to analytical continuity at Yellow Belt close (UR-087,
TR-120). The [0.5.3 sprint](../../.roadmap/issues/backlog/2652e34b-flo-0-5-3-language-decision-sprint.md) must select the
language design (TR-119). The outstanding refinement questions remain open.
These FLO commitments do not change the partner package roadmap.

### Context

Review alternatives against the [language desiderata](../white_paper.md)
and the three proposed demonstrations there. The [gap analysis](../../.roadmap/issues/backlog/523ce2aa-flo-language-gap-analysis.md)
records the integration baseline and proposed trials with lss4py.

A laundry owner calls it “prepare the order.” An attendant describes folding,
packaging, checking and sometimes correcting it. Can both describe the same
work at different levels of detail without changing what happened to the order?

The [primitive taxonomy](../language_specification.md) already gives authors
process vocabulary and leaves generic graph machinery to the compiler. It
doesn't specify when an activity and its decomposition stand for the same
work. The distinction matters even if FLO never gains any new syntax.

The [core language](../user_guide.md#flo-core-language) requires a complete process
and nonempty steps. A subprocess is work. The compiler retains its node,
flattens children with parent links and then builds edges. Explicit transitions
replace implicit flow for the entire document. The [hierarchy contract](../engineering/interchange.md#canonical-ir-metadata-and-subprocess-hierarchy)
is superseded. The [book-aligned contract](../user_guide.md#book-aligned-contract)
and current specifications govern this baseline.

#### A counterexample in v0.1

I compiled four in-memory models with implicit sequence between start and end,
validated the IR and ran static timing. Each supplied cycle time was an
estimated mean in minutes selected for both display and analysis.

| Work between start and end | Path cycle time | Complete |
|---|---:|---|
| Prepare (10) | 10 min | Yes |
| Gather (4), mix (6) | 10 min | Yes |
| Prepare (10) containing gather (4) and mix (6) | 20 min | Yes |
| Untimed prepare containing the same children | 10 min | No, prepare missing |

This follows today's semantics. If the ten minutes describe the whole,
nesting counts the same work twice. If preparation is independent setup,
twenty minutes may be correct. Neither indentation nor equal totals can
resolve the author's intent. Dropping the parent measurement loses evidence.

### Proposed decision

Adopt **refinement** as a design criterion for future language work. A process
names a unit of work at a chosen resolution. A flow describes how its parts
relate. These are conceptual roles. No new keywords or IR types are proposed.

1. **Preserve the boundary.** A more detailed description of the same work
   should fit in the same place when its incoming work, promised outputs and
   externally visible outcomes agree. Internal steps may change. An external
   transition into the middle of the detail requires an exposed boundary or
   a diagnostic before the detail can be hidden.
2. **Naming adds no work.** Grouping existing work under a name should add
   no extra visit, duration, consumption or handoff. Independent work must
   remain expressible. Preserve both whole and component evidence, including
   disagreement. Changing diagram detail alone must never change analysis.
3. **Preserve uncertainty.** An undescribed process, an explicitly empty
   alternative and measured zero express three different facts. A description
   may leave an operational policy unknown. Analysis should identify which
   conclusions require it.
4. **Require constructive closure.** A process built by combining processes
   can itself be used wherever its boundary fits, including within a branch
   or another compound process. Apply the same test again after nesting.
   Arbitrary decomposition is outside this requirement. For example, a
   return directly to review prevents hiding receipt and review behind a
   single entry at receipt. A diagnostic is correct in that case. See the
   [Riverside boundary test](../../scripts/experiments/miniflo/README.md#how-far-does-extraction-go).
   Closure implies neither interchangeable work units nor additive statistics.
5. **Preserve analytical continuity under refinement.** For unchanged evidence,
   boundaries and policy, compare contributions and results at the common
   resolution. Preserve distinct revisions and flag unsupported detail.

The practical test for new vocabulary is whether a practitioner can describe
a fact more accurately or reason about it more easily. A laundry employee can
report batching without specifying a scheduling algorithm. A model should
preserve that knowledge without asking how to execute the operation.

### Relationship to existing decisions

| Record | Implication |
|---|---|
| [Book conventions](../user_guide.md#book-aligned-language-conventions) and [taxonomy](../language_specification.md) | Keep practitioner terms, explicit step kinds, item and resource relations, and transition-level handoff and rework. A structured authoring form might compile to those constructs. Removing task/subprocess distinctions or changing rework into a work kind would reopen the taxonomy. |
| [Profiles](../engineering/interchange.md#measurement-profiles-and-evidence-provenance) and [projection](../engineering/compiler.md#measurement-projection-and-analysis-selection) | Keep basis, sample context, provenance, explicit display and analysis selections. Neither record decides how to select between overlapping levels of detail. Separate evidence files are an independent storage question. |
| [Rework frequency](../engineering/compiler.md#observed-branch-and-rework-frequency) | Preserve incidence on the relation and timing on correction work. The broader occurrence contract is planned. Five affected orders alone cannot establish the number of corrections. |
| [Observed events](../engineering/interchange.md#observed-events-discovery-and-conformance) and [architecture](../engineering/architecture.md#simplified-package-architecture-and-pm4py-boundary) | Test source conveniences in the compiler against validated process IR first. Keep observed object relationships separate from authored facts. A cohort cannot establish a universal routing rule. |
| [Variants](formal_semantics.md#first-class-process-families-and-variants), proposed | Distinguish detailing one activity, using it twice, selecting a site variant and taking an outcome. Additive includes do not provide scoped reuse. This proposal requires no variant mechanism. |

### Joint delivery with LSS4PY

The companion [LSS4PY ADR-0029](https://github.com/shanewilkins/lss4py/blob/master/docs/adr/0029-analytical-continuity.md)
covers analytical policy and evidence. FLO owns native validation, stable
identities, group boundaries, views and export. Trial a versioned grouping
over the operational graph. Compare it with native hierarchy before choosing
a public contract. Record failed checks as gaps in the joint recommendation.

#### Yellow Belt continuity checks

FLO 0.5.x and LSS4PY 0.3 share these checks. Retain the original pinned
Wash & Fold fixture. Record exact package versions, model revisions, mappings,
input identities, analysis policy, comparison tolerances and results for every
trial. A matching headline alone is insufficient.

- **YB-AC1 — Flat control.** Verify the pinned FLO 0.5.1 baseline and test
  0.5.2 as its own producer before claiming support. Reject unknown producers
  and stale mappings explicitly. Keep the course on a verified package pair.
- **YB-AC2 — Grouping.** FLO groups fold_package, packaging_check,
  correction_queue and fold_correction under Prepare order without adding a
  visit. Preserve both exits to notification_queue and correction evidence.
  LSS4PY validates the revision and membership, restores the projection and
  compares all 39 orders by ID, including WNF-003. Require identical eligibility,
  exclusions, missingness and correction counts, plus equivalent contributions,
  lead time, deadline results and cohort PCE under the same policy.
- **YB-AC3 — Limits and sensitivity.** Keep a combined folding observation
  usable at its original scope. Report unavailable component times with a
  reason. Never allocate or count the observation twice. A label edit preserves
  results. A separate VA-to-RNVA scenario for fold_package changes value-added
  time and leaves order lead time unchanged.
- **YB-AC4 — Teaching transfer.** Rerun Riverside Box 3 with the exact
  installed wheels and explicit mapping. Verify the two-day referral check,
  unresolved cases, selected source IDs and the A3 link. Keep elapsed days
  separate from measured touch time. Record the tested pair before course adoption.

### Experiments before choosing a contract

Use the [book Wash & Fold model](../../examples/reference/book_washnfold.flo)
as the reference. Its boundary ends with staging and notification. The
[original model](../../examples/reference/washnfold.flo) includes payment
and delivery, so it is a useful counterexample to substitution despite the
shared process ID. The following are proposed trials, beyond the timing probe
above.

The [measurement scope experiment](../../scripts/experiments/miniflo/measurement_scope.md) tests
the first two questions locally. Preserve the distinction between the scope
that was measured and the level currently displayed. An observation may
remain valid for a whole while no allocation to its parts is justified.
Distinguish shared evidence, partial overlap and independent contributions.
The external mapping tested here leaves the authoring form and partner
exchange open.

The [coverage challenge](../../scripts/experiments/miniflo/coverage.md) found that direct waiting
references express shared evidence. For a pure group, test selecting a
whole or disjoint parts separately per additive measure. Current subprocess
semantics cannot express that choice through selectors alone. Defer a general
coverage field. The [mixed evidence trial](../../scripts/experiments/miniflo/mixed_evidence.md)
supports starting a separate baseline for an affected measure when a changed
method lacks evidence of comparability. This is distinct from refinement
under unchanged evidence and policy. A matching total can
hide errors in both populations and occurrence bindings.

#### 1. Refine Prepare order first

The [three-way experiment](../../scripts/experiments/prepare_order_experiment.md) records the
initial comparison and the remaining integration and reader tests.

Compare a named region over existing steps with a distinct process definition
referenced at that position. Start at fold/package and put the packaging
check and correction inside. Keep the notification queue outside.

- Both acceptable and corrected orders reach the same notification queue.
  Preserve distinct boundary transitions, the rework return, labels and
  simulated frequency of 5 of 39 orders. There is no second inspection.
- Inspect the expanded graph, collapsed view and exported evidence. Renaming
  an internal step must require no edit to unrelated surrounding work. Add
  an external edge to correction as a negative case. Never silently reroute it.
- Repeat the timing probe with a whole of 12 minutes and children totaling
  10. Compare explicit whole selection, component selection and withholding
  a combined answer. Preserve both sources. Also test genuine extra setup.
  Do not infer a policy from matching numbers or use the renderer to choose.

Prefer the simpler representation if both preserve these facts. Record any
information the current IR cannot carry before proposing an exchange change.

#### 2. Follow one order through several loads

Trace a single-load order and a two-load order whose loads finish at different
times. Compare measurement context alone with an explicit order-to-load
relationship and reunion condition. Ask when folding can begin and which
claims remain unknown. Membership alone says nothing about simultaneous work.

Keep first-load release (501.7 min across 39 orders) distinct from wash wait
(500.9 min across 65 loads). Neither adding them nor equating them is justified.
Retain the notification queue's direct reference to staging wait as a control
where the model explicitly identifies shared evidence. Introduce new relations
only if they enable a specific otherwise unsupported question or diagnostic.

#### 3. Test readability against equivalent meaning

Give readers the existing map source and a structured sketch with the same
evidence available. Ask where corrected orders go, which wait dominates,
what releases a batch and where the process ends. Record wrong answers,
unknowns correctly identified and edits needed to change the correction path.
Compare the compiled paths and relation evidence as well as reader results.

Try an empty acceptable alternative, a process with unknown internals, a
nested choice inside parallel work and an irregular return edge. Keep explicit
transitions available. Reject shorthand that invents a join, retries work,
drops evidence or silently disables surrounding implicit sequence.

#### 4. Test reuse and defer generalization

The [inline and ref experiment](../../scripts/experiments/ref_experiment/README.md) exercises
one definition used twice and external outcomes without parameters.
Keep parameter binding and user-defined fields outside the Yellow Belt
trial. Reassess each separately during Green Belt planning.

Use the same inspection definition twice and change one local name. Check
identity, references, diagnostics, version selection and evidence attribution
at each use. Separately attach two cohorts to one unchanged definition and
test stale references after revision. Neither trial requires parameters,
inheritance or a new file format in advance.

### Consequences

Accepting these criteria would guide future proposals. It would leave v0.1,
including existing subprocess timing, unchanged. A name-only document, implicit
IDs, automatic boundaries, selection of aggregate evidence, scoped references
and any new syntax remain open. A successful inline refinement need not wait
for cross-file reuse.

Before adopting a language change, publish the competing examples, observed
results and rejected alternatives. Identify any superseded decision explicitly,
then align the normative specification, schemas, compiler, diagnostics,
analysis, projections and conformance fixtures for the selected behavior.

## First-Class Process Families And Variants

**Research proposal.** The language specification governs adopted behavior.


### Context

FLO currently compiles one authored process description into one canonical,
graph-shaped process model. It supports runtime branching through decisions,
source composition through includes, process revisions through intended process
versioning, and multiple visual projections through render views.

Those capabilities do not make related process definitions first-class. Real
process portfolios commonly contain site-specific, product-specific,
service-level, regulatory, and as-is/to-be variants that should share stable
lineage without being represented as runtime branches or unrelated copies.

Ordinary includes are intentionally additive. Included step lists are appended,
duplicate step IDs are rejected, and include order is not an inheritance or
override mechanism. Retaining that behavior protects readable and deterministic
composition.

Process-version preservation is also a prerequisite. [Study I](formal_semantics.md#study-i--when-is-it-a-process-variant)
confirmed that public JSON export preserves authored `process.version` on
both laundry and Riverside pairs. Other round trips remain to be checked.
The study also distinguishes family selection from operational adoption
and leaves open when a separate stable variant key is necessary.

### Proposed Decision

FLO should introduce process families as an authoring and resolution layer.

- A process family groups multiple explicitly declared concrete variants.
- Every variant has stable family, variant, concrete process, and version
  identity.
- Variant selection and composition complete before canonical compilation and
  semantic validation.
- A resolved variant is one ordinary canonical FLO process. Canonical nodes and
  edges never contain unresolved variant conditions or sets of alternatives.
- Existing renderers, analyzers, exporters, telemetry alignment, and
  publication consume the resolved canonical process without inventing
  variant-specific graph semantics.

The initial authoring contract should use a process-family manifest that
enumerates concrete variant entry files. Those entry files may reuse ordinary
FLO includes for shared fragments. The first contract should not include a
general inheritance, templating, parameter-substitution, or arbitrary merge
language.

### Proposed Identity Semantics

- `family_id` identifies the broader business process family.
- `variant_id` identifies one stable configuration or scenario within the
  family.
- `process.id` identifies the exact concrete designed process used by canonical
  artifacts and telemetry alignment.
- `process.version` identifies a historical revision of that concrete process.
- Variant dimensions such as site, product, region, or service level are
  descriptive and filterable. They do not implicitly generate variants or
  define identity.
- `spec_version` continues to identify FLO language syntax and is unrelated to
  process version.

Shared activities should retain the same step ID across variants only when they
retain the same process meaning. FLO comparison and telemetry alignment must
use stable IDs rather than names, source positions, or approximate matching.

### Proposed User Operations

FLO should support deterministic operations to:

- list variants in a family
- select one exact variant
- use an explicitly declared default variant
- inspect, validate, render, analyze, export, or publish one variant
- run supported operations for all variants with stable ordering and
  per-variant diagnostics
- compare two variants by stable identities

Omitting selection should succeed only when the family contains one variant or
declares an explicit default. Ambiguity must fail rather than silently choosing
a source-order or filename-based default.

### Initially Excluded

The first process-family contract should exclude:

- last-definition-wins step replacement
- arbitrary YAML merge behavior
- condition expressions embedded in canonical steps or transitions
- automatic Cartesian products of dimension values
- variant inference from filenames or directory layout
- parameter substitution in identifiers or process content
- general-purpose templating or scripting

If representative process-family corpora demonstrate that shared fragments are
insufficient, a later decision may add a small typed `add`, `replace`, and
`remove` change-set contract. Such operations would require exact ID targeting,
conflict detection, deterministic application, and an inspectable resolved
result.

### Open Decisions

Before acceptance, this proposal must resolve:

1. The process-family manifest filename convention and serialized schema.
2. The exact source and canonical IR shape for family, variant, version, and
   dimension fields.
3. Whether the family contract requires the next FLO `spec_version`.
4. CLI command names, selector syntax, default behavior, and all-variant failure
   policy.
5. Public Python API request and result types.
6. Artifact naming and provenance requirements.
7. The normalized variant-comparison report schema.
8. Whether family-level telemetry aggregation is part of the initial feature or
   a later analysis surface.

### Alternatives

#### Treat variants as decision branches

Rejected as the general model. A decision describes runtime control flow within
one concrete process; it does not identify a site, product, policy, or scenario
as an independently versioned process definition.

#### Use includes as implicit inheritance

Rejected. Silent override-by-order would weaken existing duplicate-ID safety
and make the resolved model harder to review and reproduce.

#### Store lineage only in free-form metadata

Rejected as the target. Metadata can support an interim convention, but
first-class enumeration, selection, diagnostics, interchange, and compatibility
need a governed structural contract.

#### Put unresolved variability in canonical IR

Rejected. It would force every renderer, analyzer, exporter, and telemetry path
to reinterpret the same variability and would undermine FLO's single canonical
process meaning.

### Consequences

Positive consequences:

- related process definitions gain stable, inspectable lineage
- existing downstream process consumers retain a simple one-process contract
- shared fragments reduce duplication without hidden mutation
- deterministic comparison and exact telemetry alignment become possible
- as-is/to-be and local/global reviews no longer rely on unrelated file copies

Costs and risks:

- FLO gains a second source artifact kind and a resolver lifecycle
- CLI, public API, writer, formatter, source schema, migration, sharing, and
  telemetry contracts all require coordinated updates
- artifact naming and batch failure behavior require careful compatibility
  design
- verify process-version propagation across all supported round trips

### Requirements Affected

New proposed user requirements: `UR-065` through `UR-069`.

New proposed technical requirements: `TR-091` through `TR-094`.

Existing requirements amended for cross-cutting compatibility: `UR-008`,
`UR-042`, `UR-045`, `UR-053`, `UR-055`, `UR-056`, `UR-058`, `UR-060`,
`UR-061`, `TR-012`, `TR-067`, `TR-069`, `TR-079`, `TR-080`, `TR-081`,
`TR-083`, `TR-085`, and `TR-086`.

### Release Posture

The identity, resolution, CLI, public API, source-writer, source-schema, editor,
migration, and comparison contracts remain proposed 1.0 work. They become
Black Belt or Master Black Belt release gates only if the corresponding
accepted belt specification requires them. Any accepted variant behavior must
meet the 1.0 compatibility and determinism gates.

## Study IV — What survives composition?

**0.5.3 bounded desk study, complete.** Keep the tree of process
expressions as the working choice. Preserve the immediate parent of every
use, the binding of every public result and the arms belonging to each
reunion. A replacement can fit its caller while changing which conclusions
the caller can draw about completion. State the promise before judging
the replacement.

### Candidate interpretation

For this trial, read a process expression in a context that supplies an
ordinary continuation and bindings for any named results. Each expression
describes an entry, work occurrences, the relations among them and the
ways out. Retain the tree of named uses alongside these facts. A use is
a position in the description. A case may visit it more than once.

These are descriptive rules. The continuation identifies what follows
on a given path. It supplies no scheduler, probability or elapsed time.

| Form | Interpretation in the enclosing context |
|---|---|
| Atomic work | Introduce one addressable occurrence with its kind, assignments and evidence. On ordinary completion continue to the supplied destination. A queue and a deliberate wait retain distinct kinds. |
| Start and end | Mark the scope's entry and terminal boundary. Reaching the end has no further continuation in that scope. |
| Empty work | Pass directly to the continuation, retaining the incoming outcome and relationship facts. An undescribed interior remains open. |
| Sequence P then Q | Interpret Q with the enclosing continuation. Give its entry to P as the ordinary continuation. Preserve explicit exits from P. |
| Evaluated choice | Retain the decision and its outcome labels. For each result interpret its associated body with the same enclosing continuation. One selected outcome determines the path for a visit. |
| Required parallel work | Give each arm its own entry and the same owned reunion. Require all arms of this occurrence before continuing once. Impose no order between arms. Separate constraints may limit overlap. |
| Named group | Keep its identity, immediate parent and entry. Interpret its body in that boundary. The group adds no work. A legacy parent with independent work needs separate treatment. |
| Reference | Resolve the definition at this use with distinct local identities and this caller's continuations. Preserve the link to the definition. |
| Public result | Bind the producing occurrence and any decision outcome to a result of the nearest enclosing use. Follow the caller's matching response. Naming the result adds no visit. |
| Explicit local continuation | Replace ordinary fall-through for this path with its declared local destination. Keep relationship evidence. A back edge permits another visit. It supplies no guarantee of eventual exit. |

The final rule requires references across the tree. Resolve local names
in their enclosing scope and check every crossing. A finite tree can
describe a repeating route without recursively expanding its visits.
The structured core covers construction of new combinations. It does
not promise that arbitrary pieces of an existing graph can be extracted.

### Decision table

The [trial](../../scripts/studies/composition_study.py) compiles paired miniFLO
sources and compares four observations. Operational comparison keeps all
exported facts and multiplicities while ignoring node and edge list order.
The group comparison retains entry, named members, definition and result
bindings while ignoring member and result-source listing order. The other
two comparisons check immediate ownership and split, join, arm entry and
membership. Equality here is limited to those observations.

| Distinction | Expected answer | Observed result | Design consequence |
|---|---|---|---|
| Sequence association | Moving parentheses preserves ordinary work and labeled paths. | Both nestings of receive, decide whether to wait, send matched the independent path calculation and each other operationally. The named pair changed members and owners. | Reassociate anonymous sequences. Keep named boundaries observable. |
| Empty work | An empty path is a two-sided identity for ordinary sequence. | Both path identities held. An empty decision outcome matched an explicit edge to the continuation. Adding a release label changed the export. | Eliminate empty work only if the relationship survives. |
| Order of branches | Reordering whole alternatives is harmless when labels, bodies and arm identities travel together. | All six arm orders crossed with both outcome orders preserved all four observations. Reassigning repair to the normal outcome changed the operational model. | Ignore presentation order for these constructs. Preserve label-to-body bindings. |
| Inline substitution | The same body under the same occurrence ID should yield the same facts. | Inlining the incoming inspection inside a choice preserved all four observations, including the outgoing use. | Support a local inline form and a named reference with the same interpretation. |
| Refinement | An additional seal check can fit the existing caller. | A nested verification group changed internal work but preserved external nodes, crossing and external edges, result bindings and the outgoing inspection. | Specify the caller's observable contract. Internal measures may need new evidence. |
| Progress | Matching result names alone should leave progress open. | A retry before the seal check preserved the same caller comparison. Only this replacement added a reachable internal cycle. | If a claim depends on eventual completion, recheck that claim after substitution. |
| Swapped results | A caller can distinguish results even when the current destination is shared. | Swapping acceptable and corrected preserved the flat laundry export and changed the group index. Redirecting only corrected past the queue made the operational difference visible. | Check result producers as well as targets. One caller can conceal a difference another caller exposes. |
| Escaped arm | All required branches must stay inside their own block until reunion. | Both a jump to the end and a jump into a sibling passed flat validation with **three incoming join edges for three arms**. The structured compiler rejected both. | Validate ownership and paths to the correct reunion before flattening. |
| Reversed nesting | Reversing named containment should be detectable. | The flat export, normalized group index and arms all matched. Only immediate ownership changed. | Carry direct parentage through any exchange claiming to preserve refinement. |

### Three consequences for the rewrite

#### A list of members loses hierarchy

Consider two ways of naming exactly one activity.

```text
order(pair(receive))
pair(order(receive))
```

In each description both groups enter at receive and contain exactly
the same leaf. A map showing only the leaves, or a comparison using the
two sets of descendants, cannot tell which group to open first. The
prototype already records the missing fact in its internal ownership
map. Preserve it when projecting or exchanging the resolved description.
The author already supplied it by nesting the expressions.

#### Matching the caller is a limited claim

The [inspection fixture](../../scripts/experiments/miniflo/inspection.mini) uses one definition at
receipt and again at shipment. The first replacement expands verification
to verify and check the seal. The second allows a return to verify before
the seal check. Both still expose acceptable and damaged with the same
producers and responses. Under Study III's assumption that every offered
outcome may recur indefinitely, the retry permits an infinite path.

This separates three useful judgments. Inlining can preserve the whole
description under the tested observations. Refinement can preserve a
particular external interface. A stronger promise such as guaranteed
completion needs its own argument. The caller comparison holds entry
and exit step IDs fixed here. It does not establish a general rule for
renaming, changed responsibility, timing or measurement coverage.

#### Counting arrows can give exactly the expected answer for the wrong reason

Arm C either goes straight to the join or first visits repair. It therefore
supplies two possible incoming edges for one required arm. When A escapes,
B supplies one and C supplies two. Counting three arrows appears to
confirm all three branches. Following their origins reveals the missing
arm. Even structural validation only establishes a route back from each
member. It cannot prove eventual arrival or identify the loads in an
observed order.

### Proof obligations and limits

1. For the ordinary fragment, show that composing continuations yields
   the same labeled paths under reassociation and empty work. The trial
   uses concatenation of finite labeled paths and the singleton set
   containing the empty path. It checks one acyclic example independently
   against both compiler outputs. Concatenation alone cannot express
   overlap, ownership or divergence.
2. Show that resolving uses preserves scope, prevents capture of private
   names and binds each public exit to the intended response, including
   nested forwarding. Establish the conditions under which a compatible
   replacement preserves the observations promised by every allowed caller.
3. Show that permuting whole arms preserves the required participants
   and partial order. Prove that the projection retains the correct
   reunion for each activation. The experiment compares static structure
   and leaves overlapping visits and variable load counts open.
4. For loops specify which progress assumptions justify completion claims.
   For each supported projection check that every projected behavior has
   a source explanation and every promised source behavior survives.
   Include result bindings, parentage and evidence in that check wherever
   the projection promises them.

No general soundness or completeness proof was attempted. The tests use
the existing experimental compiler and public export. They do not add
production syntax or establish that another formalism would fare worse.

**Conclusion.** This closes the four desk studies. The
[synthesis](formal_semantics.md#flo-semantics--findings-from-studies-iiv) distinguishes an available exit from
guaranteed termination and collects the questions for the white paper.

**Practitioner feedback.** None collected.

### Reproduction

From FLO with the repository environment active, run

```sh
python -m scripts.studies.composition_study | cmp - scripts/studies/data/composition_study.json
python -m pytest -q -n0 tests/unit/test_composition_study.py
```

The [saved comparisons](../../scripts/studies/data/composition_study.json) record equality by
observation. A false comparison can be the expected result of a negative
control. The [tests](../../tests/unit/test_composition_study.py) specify
those expectations. No sibling checkout is required.

## Study III — When do two descriptions mean the same thing?

**0.5.3 desk study H, complete.** Ask what a practitioner needs to recover
before calling two descriptions equivalent. A list of possible activity
sequences loses information even in a process with just two tasks.
Keep the structured description authoritative for composition. Define
what each view preserves and which questions need the original.

### Decision table

Each row starts with a question that a simpler view cannot answer. The
observed results come from the [paired comparisons](../../scripts/studies/data/equivalence_study.json).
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

### The smallest counterexample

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

This refines [Study II](formal_semantics.md#study-ii--what-does-silence-mean). For a question about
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

### Controls and limits

- **H1 and H3** take the two branches and performer assignments from
  [Riverside current](../../examples/reference/riverside/current.flo).
  Enumerate distinct start and finish positions with each start preceding
  its own finish. Serial work adds the condition that the first review
  finishes before the second starts. The sequence A starts, B starts,
  A finishes, B finishes witnesses the difference. Joint assignment is
  a synthetic change. Resource availability is outside the schedule test.
- **H2** follows the exported [inspection example](../../scripts/experiments/miniflo/inspection.mini)
  with acceptable results. It deliberately compares a list of uses with a
  set of definitions. A full event sequence already distinguishes the
  two counts. The use IDs additionally tell us *which* inspection occurred.
- **H4** is a finite thought experiment about permission. The script unions
  the orders across rules to find possibilities and intersects them to find
  established permissions. This is an instrument for testing meaning.
- **H5** follows [Riverside intake](../../scripts/experiments/miniflo/riverside.mini) from referral
  to scope end and compares it with a control that disables the incomplete
  packet outcome. Assume each step finishes and every available outcome
  can recur without limit. Under these assumptions a reachable cycle
  admits an infinite path. A separate test includes a dead end without
  a cycle. Real progress conditions, bounded retries or external delays
  could change the answer. This is a graph experiment, with no prediction
  of patient outcomes.
- **H6** stipulates complete evidence, applicable standards and no waiver.
  Under partial coverage the verdict could remain open as in Study II.

### Recommendation for Study IV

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

### Reproduction

Run from FLO with the repository environment active. No sibling checkout
is required.

```sh
python -m scripts.studies.equivalence_study | cmp - scripts/studies/data/equivalence_study.json
python -m pytest -q -n0 tests/unit/test_equivalence_study.py
```

See the [script](../../scripts/studies/equivalence_study.py) and
[tests](../../tests/unit/test_equivalence_study.py).

## Collection syntax, Experiment II — What does “each” tell us?

**Provisional recommendation.** Keep one way to associate a body of work with
each member of a collection. Keep the rule for combining those visits separately
identifiable. Carry **C+** forward as the first spelling to try with readers,
with **D** as the comparison. C alone leaves real work undescribed. Once
extended, C+ and D express the same distinctions in these eight cases.
The experiment gives us a reason to prefer a common interpretation and
little reason to commit to a particular spelling yet.

This is a syntax experiment following [Studies I–IV](formal_semantics.md#flo-semantics--findings-from-studies-iiv).
It makes no change to the white paper or the implemented language.

### The result that matters

A reviewer says “I finish one document before starting the next.”
Can a colleague take the most urgent document first? Ask who sets priority.
The answer may be “whichever I like” or “there is a rule but I don't know it”.
Both accounts allow us to imagine all six serial orders of three documents.

The [runner](../../scripts/studies/iteration_study.py) compares rules as
well as histories. For three distinct members A, B, C, try eight shop policies.
Six prescribe a particular serial order, one lets staff choose any serial
order and one permits independent work including overlap. Assume no other
constraints. A history here records the order of three starts and three ends,
each start before its own end. Receipt order is deliberately C, B, A.

| What we know | Compatible policies | Distinct histories across them | Is overlap permitted? | Is A then B then C permitted? |
|---|---:|---:|---|---|
| Follow receipt order | 1 | 1 | No | No |
| One at a time, reviewer chooses | 1 | 6 | No | Yes |
| One at a time, priority unknown | 7 | 6 | No | Open |
| Independent work explicitly permitted | 1 | 90 | Yes | Yes |
| Neither overlap nor priority established | 8 | 90 | Open | Open |

The third row is a control on the document case. Removing the assertion of
discretion changes which questions we can answer even when it leaves every
history intact. Likewise, silently compiling a missing policy as parallel
work gets all 90 histories right and gives the wrong answer about permission.
This is the [equivalence study's](formal_semantics.md#study-iii--when-do-two-descriptions-mean-the-same-thing) distinction between
freedom and ignorance, now consequential for an authoring default.

**Design consequence.** We can know the members, their individual work and
the requirement to finish all of them while leaving their order open.
Preserve that knowledge in the source and in any view that claims to show
the rule. A tool could ask “Can two reviews overlap?” and, if the answer is
no, “Who decides which comes next?” A timing analysis that needs a particular
answer should identify it. Counting the reviews can proceed without it.

### What we compared

The [eight fixtures](../../scripts/studies/data/iteration_cases.yaml) pair each business statement with
three headers and one shared body. The [saved results](../../scripts/studies/data/iteration_study.json)
contain the 24 expanded fragments, additions to each sketch, and observations
at sizes one, two and three. The fragments are proposed spellings for this trial.

| Candidate | Starts with | Additions exercised |
|---|---|---|
| C | Supply the arms of a parallel group from a collection | Borrow C+ for serial work. Add a way to leave the composition unresolved. |
| C+ | Supply the members of either a parallel group or a sequence from a collection | Specify which serial order, if known. Add a way to leave the composition unresolved. |
| D | Describe iteration directly and select parallel or sequential mode | Specify which serial order, if known. Add an unknown mode. |

We gave C the same extensions as C+ rather than recording a failure on
every nonparallel case. The two columns then coincide. In all three
candidates, each stage has an ID and the enclosing sequence continues once
all required visits finish. The trial leaves this reunion implicit. The
[white paper's fixed branches](../white_paper.md#working-in-parallel)
give it a name. Naming a reunion for evidence or display is a separate choice.

For example, here are the two extended readings of the document case.

```yaml
## C+ (also the extension used for C)
- sequence: review
  for_each: documents
  order: any
  steps:
    - process: review_document
```

```yaml
## D
- for_each: documents
  id: review
  mode: sequential
  order: any
  steps:
    - process: review_document
```

In this trial `order: any` explicitly grants discretion. Removing that field
retains the no-overlap rule alone. Setting `order: receipt` requires an
independently supplied receipt ranking. Shuffling the input records must
leave that rule intact. With no knowledge of overlap either, the fixtures
use `unresolved: inspection` under C+ and `mode: unknown` under D.
These are placeholders. Whether uncertainty is recorded on a claim or on
the expression itself remains open.

### Eight cases

The tests assume independent work explicitly allowed in cases 5, 7 and 8
to isolate reunion, branching and retry. If the owner merely said “every
department must respond”, case 6 supplies the weaker reading.

| Case | Question or attempted error | Observed result | What to preserve |
|---|---|---|---|
| 1. Laundry | Can A finish drying before B starts washing? | Yes in a single group over wash then dry. Substituting C for B at drying fails. | Match each wash and dry to the same member. |
| 2. Synchronized laundry | Can the same early dry survive two groups? | No. With two loads, 36 of 70 endpoint orders remain. | Keep the reunion between washing and drying. |
| 3. Invoices | Does changing file order change who goes first? | Three presentations all retain C, B, A. | The receipt ranking belongs to the business rule. |
| 4. Documents | Does one-at-a-time settle priority? | Each of six serial orders remains possible with or without stated discretion. | Retain the authority to choose separately. |
| 5. Consultation | Can we proceed after one department responds? | All three response paths feed their own shared join. Only the join leads onward. | Each member owes a response. |
| 6. Equipment | Can we infer overlap is permitted from a complete list of machines? | Both policies allowing overlap and policies forbidding it survive. | Membership can be complete while policy remains open. |
| 7. Damaged goods | Does a finding for A send B for repair? | Each damaged path enters its own repair. Each sound path goes directly to the join. | Bind outcomes to the member's decision. |
| 8. Quality assurance | Can a failure restart another component's test? | Each failure returns to the same member's test. Only a pass reaches the join. | Retry inside a member visit. Eventual success is unproved. |

#### How much difference does a reunion make?

Count strict orderings of wash starts, wash ends, dry starts and dry ends.
Ignore ties, machine availability and durations. For each member the four
events keep that local order. In the second arrangement all washing ends
before any drying starts. Both arrangements use the same roster.

| Loads | Wash then dry per load | All washes then all drying | Orders excluded by the additional reunion |
|---:|---:|---:|---:|
| 1 | 1 | 1 | 0 |
| 2 | 70 | 36 | 34 |
| 3 | 34,650 | 8,100 | 26,550 |

The runner enumerates the orders. The tests independently check the counts
against $(4n)!/(4!)^n$ and $((2n)!/2^n)^2$ and check set inclusion.
These counts measure the difference between the descriptions. They give
no estimate of how often an attendant would start drying early.
A single-load example cannot expose the mistake of moving the reunion.

### What the comparison buys us

- **Conceptual economy.** C+ lets readers start with the relationship they
  already know, then learn one way of supplying its parts. D lets them
  start with “for every member” and add what they know about the relationship.
  The latter fits particularly well when the order is unknown. In C+ a
  reader could mistake the standalone `sequence` for a predetermined order.
- **Economy of expression.** With identical bodies, named stages and the same
  YAML formatting, extended C and C+ each take 48 nonblank lines across the
  corpus and D takes 57. The entire difference is one header line per stage
  across nine stages. D spells the ID separately. This is weak evidence for
  choosing a language.
- **Mathematical economy.** After the recorded additions all three spellings
  yield the same collection, stage identity, ordering information and
  body in each case. All need member identity, an all-members completion
  rule and a distinction between observation and authority. Choosing D
  need not add a second execution mechanism. Choosing C+ does not make
  serial discretion fall out of ordinary written sequence.
- **Local reasoning and maps.** A decision and a retry both stay within a
  member. A map needs to show the scope of the repeated body and where
  everyone must finish. A useful reader test is to move the laundry reunion
  and ask what can now start earlier. No rendering or human comprehension
  was tested here.

**Decision boundary.** Stop extending C separately. Use C+ for the next
comparison because the paper already teaches parallel groups and ordinary
sequence. Prefer D if readers more reliably preserve the difference between
unknown policy and an explicit permission when starting from the collection.
There is no operational tie-breaker in this corpus. In either spelling,
never use display order as evidence of priority.

### Reproduction and limits

From the repository root, with the project environment installed, run

```sh
.venv/bin/python -m scripts.studies.iteration_study | cmp - scripts/studies/data/iteration_study.json
.venv/bin/python -m pytest -n 0 -q tests/unit/test_iteration_study.py
```

The runner checks equality of the interpreted fragments before using one
shared evaluator. The equivalence is conditional on the readings above.
The [tests](../../tests/unit/test_iteration_study.py) check separately
specified counts, event orders, member identities and edges. For the five
independent cases, the runner expands known members into fixed arms,
inlines each body and then uses a named definition instead. In all 15
case/size comparisons, the experimental compiler preserved the operational
export, group index, immediate owners and arm membership. A singleton
expands directly to its body. The double group uses the same roster twice.
Serial and unknown cases are finite policy calculations only. The graph
checks on choice and retry concern destinations, not all possible histories.

All cases are synthetic. Assumptions include distinct member IDs, a fixed
nonempty roster at entry, unambiguous receipt ranks and no resource
constraints. A roster denotes the expected objects, independently of which
ones happen to finish. The study does not resolve roster discovery, late
arrivals, empty sets, tied ranks, failures to finish, a general binding
syntax or tool support for incomplete descriptions.

## Study II — What does silence mean?

**0.5.3 desk study G, complete.** Treat a description as a set of claims
about work at a stated scope. Leave unanswered questions open. Let an
author close a particular question when the evidence or the meaning of
a construct warrants it. This matters even when every case in a sample
agrees.

### One order, progressively revealed

We used WNF-003 from the simulated Friday log. It has two loads, a fold
correction and no separate inspection event. Hold the case fixed and
reveal selected facts. Compare it with alternative histories that differ
in the hidden facts. Correction stays visible throughout. Ignore source
row order, timing gaps, other columns and any assumption that the order
conformed to the book model.

The [trial](../../scripts/studies/knowledge_omission_study.py) enumerates a small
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

### What the controls rule out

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
[book model](../../examples/reference/book_washnfold.flo) routes a failed
packaging check to correction. If this case followed that route, we
can explain the correction by failure. Inferring that it followed the
route merely because it had a correction would assume the very conformance
we might want to test. Conversely, a trusted failure result for a specific
check and a trusted assertion that the same check never occurred conflict.
The test rejects this combination instead of returning “unknown.”

### Recommendation for the semantic decision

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
record as [Study I](formal_semantics.md#study-i--when-is-it-a-process-variant) recommends.

**[Study III](formal_semantics.md#study-iii--when-do-two-descriptions-mean-the-same-thing) question.** Can the candidate distinguish “we have yet to
learn the order” from “either order is permitted” even when the same
individual sequences are consistent with both? The filter here answers
questions about individual histories. That alone cannot establish a
claim about the range of alternatives a process allows.

**Limits.** No practitioner feedback collected. The exercise tests
distinguishability, not how people read proposed syntax. The current
compiler was not changed. The enumeration is a research instrument,
with no commitment to a history-based production implementation.

### Reproduction

Run from FLO with the pinned sibling book fixtures available.

```sh
python -m scripts.studies.knowledge_omission_study ../lss4py | cmp - scripts/studies/data/knowledge_omission_study.json
```

The [saved report](../../scripts/studies/data/knowledge_omission_study.json) lists changes from an
initially unknown answer for every claim. Both authority branches start
from the certified empty register. The [unit tests](../../tests/unit/test_knowledge_omission_study.py)
use local intervals and need no sibling checkout.

## Study I — When is it a process variant?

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

### Method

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

### Decision table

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

### Two cases where the distinction matters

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

### Consequences for the language

Keep the [proposal’s](formal_semantics.md#first-class-process-families-and-variants) resolution to one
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

### Standardization and discovery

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
would inform the selection-key decision. [Study II](formal_semantics.md#study-ii--what-does-silence-mean) examines what follows from an
incomplete record.

### Reproduction

From FLO with the sibling lss4py book fixture available, run

```sh
python -m scripts.studies.process_identity_study ../lss4py | cmp - scripts/studies/data/process_identity_study.json
```

The [script](../../scripts/studies/process_identity_study.py) reuses the measurement
trial's checksum checks. The [saved result](../../scripts/studies/data/process_identity_study.json)
contains the computed comparisons. The [unit tests](../../tests/unit/test_process_identity_study.py)
exercise the models and projection logic without a sibling checkout.

## FLO semantics working notes

### 1. What does P followed by Q commit us to?

Discussion draft for [phase 1](../../.roadmap/issues/backlog/1a383c2e-finishing-the-semantics-of-flo.md). [Study II](formal_semantics.md#study-ii--what-does-silence-mean) leaves unanswered questions open while allowing a construct to settle particular questions. Which questions does sequence settle?

#### Three different assertions

Take P and Q to be distinct atomic uses for one order. Read the following as claims about an ordinarily completed visit to the region under discussion.

| Reading | P alone | P X Q | P P Q |
|---|---|---|---|
| Every Q has an earlier completed P | Fits vacuously | Fits | Fits |
| Some completed P precedes some Q | Fails | Fits | Fits |
| The visit realizes the sequence at the stated resolution | Fails | Depends on whether X survives abstraction | Fails if both P visits survive |

The first allows an entire completed visit with neither activity. The second allows Q P Q. The third requires us to explain how we recognize the work that counts.

#### Candidate default

An expression specifies a pattern. A current-state assertion applies that pattern to every applicable visit, unless qualified. Identify the undertaking and the boundaries of the region independently of the steps whose presence is at issue. At the root, an applicable order cannot escape the test by failing to enter its first step. Within a choice, only the selected branch is required.

For one ordinary completion of P followed by Q, require one visit to each use at this resolution, with P completing before or at the start of Q. Allow delay. Apply the rule to all work retained by the account of this region. Establish what counts independently of whether the resulting history fits.

For the simple serial examples only, let π retain the occurrences in view, map them to the roles being described and preserve their order and multiplicity. The proposed completed pattern is π(h) = ⟨P,Q⟩, together with the completion-before-start constraint. This illustration assumes known role assignments and boundaries. It is insufficient for concurrency or uncertain correlations.

| Actual work in one applicable visit | Consequence |
|---|---|
| P Q | Fits if the timing constraint holds. |
| P X Q | Fits if X lies outside the view or inside an atom. Fails if X is a separate retained step. |
| P alone, ongoing | Consistent so far. No assurance of eventual completion. |
| P alone, declared ordinarily complete | Fails. |
| Q without any preceding P | Fails as soon as Q starts. |
| Neither, declared ordinarily complete | Fails. |
| P P Q | Fails for two distinct visits to this P. Two internal attempts during one P can fit. |

These are histories, not log rows. A second record may report the same occurrence. A missing record may hide real work. A cancellation after P raises a separate question about allowed exits. A claim restricted to ordinary completions cannot by itself tell us whether any order ever finishes.

#### The test for the default

Take P as inspection and Q as notification. An attendant inspects, corrects a defect, reinspects and sends the message. A view of inspections and messages retains both inspections even if correction is hidden. A view of preparation and notification may contain one preparation with both checks inside. Calling both views “inspection followed by notification” would conceal a change of unit.

Should an author who knows only that notification requires prior inspection be able to say exactly that? A precedence claim can express this without committing to a visit count or promising a notification. Decide whether this weaker claim deserves its own form, and how a reader knows which occurrences a view retains. No surface syntax decision is needed yet.
