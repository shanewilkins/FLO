# What FLO should let people do

Status: proposed

A team should be able to follow one customer's order through the work, explain
a delay with evidence, propose a change and later check what happened. A learner
should be able to start on paper. An analyst should be able to reproduce the
claim. A process owner should be able to recognize the operation and correct
the account. All three should be able to point to the same work.

This guide evaluates [process refinement](../adr/process_refinement.md) and
future language proposals. It groups needs by outcome across the
[user requirements](../../requirements/user_requirements.csv). It does not
assign release gates or claim that every capability exists. **Foundation**
means necessary for ordinary use. **Distinctive** means essential to the
combined book, analytics and management ambition. **Later** means preserve
the possibility and require a demonstrated use before adding complexity.
These are proposed priorities, independent of the register's delivery states.

See the [gap analysis](language_gap_analysis.md) for remaining work, evidence and proposed ownership.

## One description, many views

**For a given account of a process, aim for one obvious way to state each
fact, one canonical interpretation and many faithful, reproducible views.**
Two people may legitimately study different boundaries, revisions or levels
of detail. Ending at notification and ending at pickup answer different
questions. FLO should make that difference easy to discover and compare.

Aim for one recommended source form for each modeling intent. If two forms
remain useful, explain what job each does and give a rule for comparing
them. A formatter can standardize spelling. Only a process owner can confirm
that the account describes the work accurately.

| Foundation | Test for a candidate language |
|---|---|
| Unambiguous reading | Give two readers the same source and ask them to trace an exception before showing the map. Their predictions should agree with each other and with the compiler. An explicit unknown or a set of possible outcomes can have one precise meaning. |
| [Elicitation of tacit knowledge](../flo_white_paper.md#elicitation-of-tacit-knowledge) | Does describing wash before dry prompt the author to say whether one load must wait for another? Can the diagnostic identify what to investigate without forcing a guess? |
| One authority per fact | A route has one place to edit. Prevent competing declarations or diagnose both sites. Preserve genuinely conflicting observations with their provenance. |
| Canonical representation | Specify which differences in source are immaterial. Equivalent descriptions must yield the same canonical process facts. A comparison must expose a changed outcome, owner, occurrence, handoff or evidence binding. |
| Deterministic projection | Fix the model, view, evidence selection, options and toolchain. Repeated runs must reproduce the agreed artifact. Changing layout alone must leave process facts and analytical inputs unchanged. |
| Correct projection | Check each view against independently stated expectations. Trace each displayed claim to the model or a documented derivation. Make material omissions or unsupported detail apparent. A repeatable rendering can still be wrong. |

The [core language](../../specs/core_language.md#authoring-model) already
compiles to one graph. The [showcase](../../../examples/reference/sppm_feature_showcase.flo)
illustrates the remaining problem. A reader following the local yes outcome
at `triage` goes to `process`. The explicit transitions send that case to
`process_queue`. The current precedence rule gives the compiler a unique
answer. A candidate language should also make the answer obvious to the
person changing the route.

### How to test equivalence

Use paired examples. State the facts that must agree and the smallest
change that should make the comparison fail.

- **Same account.** Extract Prepare order into a named process used once,
  keeping the same occurrence IDs, membership and outcome bindings. Compare
  inline and referenced forms. Keep source locations available for diagnostics.
  Redirect just the corrected return and require the comparison to flag it.
- **Different resolution.** Compare flat and grouped descriptions at their
  shared boundary. Preserve the new grouping in the detailed model. Both
  returns to the notification queue still matter. A shared destination
  cannot erase correction evidence.
- **Different views.** Write the expected routes for a process map, ownership
  for a swimlane and contribution counts for an analytical table before
  generating them. Trace the same corrected order across all three. An
  overview may hide the correction steps. It must never imply that all 39
  simulated orders passed inspection first time.

The [MiniFLO trial](../miniflo/README.md#where-smaller-alternatives-break)
found six exports differing only in edge order. Decide which order carries
meaning and how remaining ties are resolved before claiming canonical
equality. Keep repeated edges, meaningful sequence and revision provenance
intact. Sorting a comparison copy alone cannot settle that decision.

## 1. Genuinely useful

| Priority | Capability | What a practitioner can verify |
|---|---|---|
| Foundation | Bound the process | Name the customer, purpose, work unit, owner, entry, completion and relevant exceptions. Distinguish notification from customer pickup. |
| Foundation | Follow a case | Walk one ordinary order and one exception from beginning to end. Distinguish sequence, evaluated choice, routing, concurrent work, reunion, return and termination. Allow irregular paths. |
| Foundation | See what flows | Relate material and information to work, people, equipment and places. Distinguish who owns a process from who performs an activity. |
| Foundation | Locate delay and waste | Distinguish queues before work from holds in progress. See work, setup, movement, handoffs, correction and value classifications separately. A lane change can suggest a handoff. It cannot prove one. |
| Foundation | Describe actual practice honestly | Record that batching occurs even when nobody can specify the release rule. Distinguish an unknown interior, a path with no extra work and a measured zero. |
| Foundation | Challenge a model | Find disconnected work, dangling references, ambiguous routes, loops and missing evidence. Distinguish invalid structure from a valid model that cannot answer a particular question. |
| Foundation | Ask several questions of one model | Inspect sequence, responsibility, movement, timing and value through appropriate maps and tables. Changing a view cannot change the facts. |
| Distinctive | Constructive closure | Can a process built from processes itself occupy a compatible activity position, even inside a branch or another compound process? Preserve entry, outcomes, work identity and evidence. Naming a group adds no work. Arbitrary subsets of a map need not form processes. |
| Distinctive | Follow changes in work unit | Explain how an order relates to several loads and when it can be reunited. Distinguish membership, overlap in time and required completion. |
| Distinctive | Manage change | Compare current and proposed work by stable identity. Identify affected roles, handoffs, dependencies and measures. Keep forecasts separate from later observations. |
| Later | Understand a portfolio | Trace a changed input or output across owned processes and site variants. Distinguish a shared definition from each use, revision and observed case. |

Relevant register entries include UR-003–017, 034, 044–046, 065–069 and 073–082.

## 2. Easy to learn, read and maintain

| Priority | Capability | Acceptance question |
|---|---|---|
| Foundation | Conceptual economy | How many independent kinds of thing, relationships and rules must an author understand? Can an existing concept do the work of a proposed one? |
| Foundation | Economy of expression | How much vocabulary and repetition does it take to say something precisely? Can the author state each fact once and the reader find it where it matters? |
| Foundation | Mathematical economy | Can we give each fundamental construction a direct interpretation in terms of its parts and their declared interfaces? Which cases require additional context or special rules? |
| Foundation | Expressiveness and domain fit | Can an author describe ordinary work directly and combine familiar forms for a correction, a hold or a reunion, without inventing a task or supplying an execution policy? |
| Foundation | Consistency and predictability | Can a learner who understands a top-level sequence predict continuation inside a branch or a referenced process? What exceptions require another rule? |
| Foundation | Locality | Can a reader predict what happens next from the surrounding work and its declared boundary? Which distant declarations can change that answer? |
| Foundation | Start small | Can a first-time mapper go from a supported installation and quickstart to a named, validated, rendered and shared process without a checkout or graph terminology? |
| Foundation | Read in work order | Can a colleague read ordinary sequence aloud and follow exceptions locally without tracing every connection through a separate list? |
| Foundation | Add detail gradually | Can the author add roles, waits, decisions, measurements and presentation independently, keeping ordinary work easy to find? |
| Foundation | Use one familiar vocabulary | Do the worksheet, source, diagnostic, map and notebook use the same practitioner terms and definitions? Does a synonym earn the learning cost? |
| Foundation | Edit safely | Can someone rename a label, move a section or revise a branch with a small reviewable diff and intact references? Can tools assist with stable IDs? |
| Foundation | Recover from mistakes | Can a novice locate the source file, line and offending field, understand the consequence and repair it without reading a traceback? |
| Foundation | Share without the author present | Can a reviewer read the default map in monochrome at book size, locate omitted detail and inspect evidence without an interactive application? |
| Foundation | Keep work portable | Can a team version plain text, validate independently, exchange deterministic artifacts, format without losing comments and migrate with a reviewable diff? |
| Distinctive | Reason locally | Can the owner explain what enters and leaves Prepare order without opening it, while an attendant can correct its internals without rewiring the shop? |

### Three kinds of economy

**Conceptual economy** concerns the ontology and rules of the language.
If an entire process can serve as a part of another process, the author
may be able to use one idea at both scales. That would be a gain even if
the description took exactly as many lines.

**Economy of expression** concerns the vocabulary and notation authors use.
Leaving ordinary sequence implicit can save many repeated destinations.
If a distant declaration silently changes how to read that sequence,
the shorter expression costs the reader an extra rule.

**Mathematical economy** concerns the correspondence between the abstract
syntax and its interpretation. For each operator, state what it preserves,
which facts it needs from its parts and whether the same rule works under
nesting. Compare the cost of exceptions, global reasoning and translations.
Prefer rules that would support a proof by structural induction. Record
the conjectured law, its assumptions and any counterexample separately.

Distinguish the number of categories from the richness of each category.
One classification can have many useful values. A queue before work and a
hold during processing deserve distinct names because they lead to different
improvement questions. Counting each name as another primitive obscures
what the author actually has to learn. If a value introduces a special
composition or interpretation rule, count that rule in its own right.

Apply the [vocabulary audit](language_economy.md) to existing and proposed
forms alike. For each alternative record separately what authors can stop
learning, what they can stop writing, what interpretation rules disappear
or become necessary, and which domain distinctions survive.
Preserve identity, explicit evidence and actionable errors.

### How to test the authoring experience

Use the [first-run protocol](../../usability/wb_first_run_observation.md) and
[diagram review](../../usability/diagram_accessibility_and_practitioner_review.md).
Compare current and candidate forms with equivalent evidence. Record unaided
completion, wrong answers, requests for help, repair attempts, time and unrelated
edits. A shorter file that produces more mistaken explanations fails the test.

| Trial | Evidence to collect |
|---|---|
| Learn and transfer | Teach one Wash & Fold route. Ask a new reader to predict, edit and explain the Riverside clarification return unaided. Record repeated misconceptions across readers and revisit the rule that prompted them. |
| Locate and repair an error | Seed a misspelled reference, a conflicting route and an entry into private detail separately. Check that each diagnostic identifies the source location, explains the process consequence and suggests a safe repair. Show related locations when needed. Verify the learner restores the intended route. |
| Make a local change | Redirect one inspection outcome at one of two uses. Count definitions consulted and lines edited. Check that the other use, its evidence and unrelated paths are unchanged. |
| Maintain a shared model | Repeat on a larger model split across files. Have a second author lint, format twice, rename a label and review the diff. Check stable diagnostic locations for unchanged input, idempotent formatting, preserved comments and references, and no unrelated layout churn in source. |

Treat unavailable tooling as an open capability. A manual walkthrough can
reveal a language obstacle but cannot establish that the tool works.

Relevant entries include UR-001–007, 018–021, 024–042 and 049–064.

## 3. Distinctive value across teaching, improvement and management

The design bet is continuity of meaning from a hand calculation to a management
decision. Each link below should be demonstrable. This is a product hypothesis,
not a claim of market uniqueness.

| Essential outcome | What the ecosystem must deliver |
|---|---|
| Teach observation before automation | A White Belt learner can reconstruct one order, group comparable records, make a worksheet, calculate a measure and explain what the selective map leaves out. The published figure and analytical example agree with the exercise. |
| Teach transfer | A Yellow Belt learner can repeat the reasoning on Riverside referrals, correct a model, defend a current-condition claim in A3 Box 3 and apply it to an unfamiliar case. |
| Give every claim a traceable basis | Link a displayed result to its definition, start/end, unit, statistic, population, exclusions, observation window, basis, model revision and evidence reference. Keep raw sensitive records outside ordinary maps. |
| Preserve different kinds of knowledge | Keep authored structure, observed records, simulated samples, estimates, targets and derived results distinguishable. A discovered pattern can challenge the map without silently rewriting it. |
| Preserve analytical meaning | Distinguish cases from occurrences, eligible from unresolved cases, elapsed from working time and display from analysis selection. Never infer probabilities, causality, repeated visits or additive medians from a drawing. |
| Preserve analytical continuity under refinement | For unchanged records, scope and policy, recover the same case contributions, exclusions and results at the shared resolution. Preserve provenance and say which finer questions remain unanswerable. |
| Explain measurement scope | Can a learner point to the work each observation covers, tell a shared reference from overlapping evidence, and explain why a finer duration is unknown? Test the [two wash waits](../miniflo/measurement_scope.md#three-kinds-of-waiting-evidence). |
| Make handoffs between tools reliable | Export versioned public data with stable identities and explicit activity mappings. Detect missing, stale or unsupported mappings. Keep observations alongside the model without replacing modeled values. |
| Support improvement decisions | Point from a proposed countermeasure to affected work, expected mechanism, responsible owner, outcome and balancing measure. Revisit the same boundary after the pilot and disclose changed definitions. |
| Support sustained management | Reuse a dated model with successive evidence windows. Tell a performance change from a model revision or a changed population. Let reviewers find the accountable owner and the evidence behind a challenge. |
| Reproduce the argument | Another reader can regenerate the map and result with identified inputs, versions and policies, trace exclusions, and see which conclusions remain unsupported. |

### Where each responsibility belongs

- **FLO language** owns process facts, identity, relationships, boundaries,
  measurement meaning and references needed to interpret them.
- **FLO tools** own editing assistance, validation, static inspection, views,
  accessible publication and stable exchange. A visual convenience alone needs
  no language primitive.
- **Course notebook and lss4py** own explicit activity mapping, cohort and
  accounting choices, reconstruction, calculations and inspectable results.
  Reuse FLO classifications where applicable. Never substitute diagram durations
  for missing observations.
- **Book, course and process owner** own instruction, exercises, operational
  definitions, hypotheses, authority, pilot decisions and follow-up. A stable
  link to work can support an A3 without embedding an A3 system in FLO.

## Three demonstrations for deciding the refinement ADR

1. **Wash & Fold, same work at two scales.** Trace an acceptable order and
   a correction through Prepare order. Both reach the notification queue.
   Preserve 5 of 39 affected orders without inventing another inspection.
   Hide and reveal details. Check the map, evidence, external edges and
   analytical mapping. Repeat with a 12-minute whole and 10 minutes of parts.
   Keep the disagreement visible. Show independent setup still counts.
2. **Wash & Fold, one order and many loads.** Reproduce the pinned lss4py
   baseline first. WNF-003 has two wash and two dry loads and 82.7 value-added
   minutes under the example's accounting policy. Explain why the cohort has
   39 orders but only 21 eligible for the deadline result. Then test the
   refined model as a separate revision with explicit mapping. Compare
   per-order results under unchanged policy, preserving the original baseline.
3. **Riverside, from classroom to management.** Reproduce the two-day hand
   check from referral order to first recorded administrative completion.
   Keep one row per referral, unresolved referrals visible and the interval
   distinct from touch time. Trace the result to the relevant model step and
   A3. Propose a handoff change and specify what follow-up would show delay
   moved downstream. Do not report an improvement without follow-up evidence.

### Decision rule

Reject any candidate that silently resolves contradictory process instructions,
lets a view redefine process facts, silently changes a boundary, loses a correction,
counts evidence twice or breaks a supported analytical claim. An explicit
unsupported result protects users but leaves the integration goal unmet.
Among candidates that preserve meaning, prefer the one readers can explain
and repair with fewer concepts. Add a primitive only when composition,
tooling or an external reference cannot express a recurring domain distinction.

UR-034 covers subprocess **views**. It does not settle refinement semantics.
The lss4py projection reviewed here rejects subprocess hierarchy. Compare
a view over stable leaf activities, a checked flat analytical export retaining
a separate identity mapping, and explicit hierarchy support. Test whether
each preserves every fact needed by the selected analysis. Do not silently
strip hierarchy. Defer parameters, reusable libraries, separate evidence
files and name-only source documents until a demonstration requires them.

### Evidence used for this guide

- [White Belt mapping chapter](https://github.com/shanewilkins/modern-process-improvement/blob/f184a5175ab3056ffc6147e7d5ba0b845c4f3c20/book/content/white_belt/building_the_map.qmd)
  and [Yellow Belt workflow](https://github.com/shanewilkins/modern-process-improvement/blob/f184a5175ab3056ffc6147e7d5ba0b845c4f3c20/docs/specifications/yellow_belt_workflow_contract.md).
- [lss4py exchange limits](https://github.com/shanewilkins/lss4py/blob/4cc592c6c80b2d15ca7de45627494385e5b3239c/docs/ecosystem-integration.md)
  and [White Belt reproduction targets](https://github.com/shanewilkins/lss4py/blob/4cc592c6c80b2d15ca7de45627494385e5b3239c/docs/flo-book-workflow.md).
  These are documented targets. The demonstrations above remain proposed.
