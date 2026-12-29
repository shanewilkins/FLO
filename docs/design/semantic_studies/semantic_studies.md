# FLO semantics — Findings from Studies I–IV

**0.5.3 design record.** The [white paper](../flo_white_paper.md#the-semantics-of-flo)
now contains a first draft of all six semantics sections. Read the
[philosophical conclusions](#philosophical-conclusions) for the reasoning
behind them and [resume here](#resume-here) for open decisions.
Studies I–IV are complete. They used simulated records, reference descriptions
and controlled counterexamples. They establish limits of particular
interpretations. They do not establish practitioner comprehension or
the superiority of one mathematical formalism.

## Seven semantic structures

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

## Philosophical conclusions

### What a map claims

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

### How to avoid defining away a deviation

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

### What adequacy requires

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

### What has to survive change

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

## Findings

### I. What counts as a variant?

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

[Study I and decision table](process_identity_study.md) · [Results](process_identity_study.json)

### II. What does the description establish?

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

[Study II and decision table](knowledge_omission_study.md) · [Results](knowledge_omission_study.json)

### III. What does equivalence preserve?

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

[Study III and decision table](equivalence_study.md) · [Results](equivalence_study.json)

### IV. What can be composed or replaced?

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

[Study IV and candidate rules](composition_study.md) · [Results](composition_study.json)

## What the literature settles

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

## Resume here

Read the [running example](../flo_white_paper.md#wash-n-fold)
and [semantics draft](../flo_white_paper.md#the-semantics-of-flo) first.
Follow the [semantics completion plan](semantics_completion_plan.md)
before drafting syntax and worked examples. The paper can grow as needed.
Defer research comparisons and compiler architecture. The production
grammar and proposed ADRs have not changed as a result of this draft.

- **Review scope first.** The default reading is a precise relationship
  within a declared scope. Decide how authors indicate applicability and
  whether an account is descriptive, proposed or authoritative. The
  express service is a hypothetical example, separate from the simulated
  Friday data.
- **Review operator boundaries.** The draft uses mathematical notation,
  including $\mathsf{skip}$ for empty work. One empty history differs
  from no possible history. Keep named results when destinations coincide.
  Fixed repetition derives from sequence. Check the proposed structured
  loop against the [Riverside return](../miniflo/riverside.mini) before
  settling the treatment of local jumps, missing continuations and work
  that gets stuck. The two-load example leaves variable membership open.
- **Review the claim of precision.** The draft outlines satisfaction and
  gives operator rules in prose. A full formal definition of models and
  satisfaction, incomplete draft handling and any preservation proofs
  remain open. Keep the [scope of borrowed results](#what-the-literature-settles)
  clear.
- **Keep the evidence reproducible.** Each study above links its report,
  controls and reproduction commands. No fifth study is planned. The
  [sprint checklist](../language/language_decision_053.md#working-checklist) tracks
  separate reader and release work.
