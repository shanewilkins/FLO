# FLO Language Specification

Yellow Belt · Draft 0.1 for compiler review · extracted from Shane M. Wilkins’s 28 December 2026 [white paper](white_paper.md), version 0.0

This specification records the design agreed for the Yellow Belt rewrite.
The [current core](user_guide.md#flo-core-language), [field contract](user_guide.md#book-aligned-contract) and [schemas](../schema) still govern released files.
Delivery issues TR-119, UR-087 and TR-120 track implementation and evidence.

## Semantic foundation

FLO uses **compositional, model-theoretic semantics**.
A process expression is a tree.
Each operator combines the meanings of its children.
A description makes scoped claims about the work.
Its [meaning](#claims-and-requirements) is the class of models satisfying those claims.
Models include organizational rules as well as histories.
Two teams can follow the same sequence even though only one has discretion to change it.

The [semantic studies](research/formal_semantics.md#flo-semantics--findings-from-studies-iiv) establish seven distinctions to preserve.
Composition describes how work fits together.
History records particular occurrences.
Identity determines which undertaking and objects are involved.
Equivalence states which differences a comparison ignores.
Conformance tests an applicable expectation.
Refinement identifies what survives a change of detail.
Observation connects evidence to what it can establish.

A valid description can expose a process that gets stuck.
Eligibility fixes the population before we check outcomes.
Every eligible order stays in the denominator, including those that miss the deadline.
A missing record alone cannot prove that an activity was skipped.
Graphs and traces are projections of the description.
Preserve the distinctions needed for each conclusion.

## Adopted language decisions

The decisions below apply to the rewrite.
The option letters refer to the alternatives considered for each question.
The rule text in this document gives the agreed behavior.
The rationale below explains the main tradeoffs.

| Rule | Choice | What an author or consumer can rely on |
|---|---|---|
| [FILE-01](#1-input-and-compatibility) | Transition · C | One new YAML source language. Old files migrate separately. A one-line process needs no version marker. |
| [USE-01](#4-objects-and-histories) | D1 · C | A revision and qualified path identify a use. Cross-revision correspondence stays external. |
| [RESULT-01](#control-transfers-and-scope) | D2 · C | A bare reference shares one continuation across ordinary results. An explicit mapping covers every public result exactly once. |
| [CONT-01](#control-transfers-and-scope) | D3 · C | Unknown and blocked continuations are distinct and valid at every document status. |
| [ITEM-02](#resolving-an-item-at-a-use) | D4 · C | Shared output bindings must be explicit. Different names alone cannot prove distinctness. |
| [SCOPE-01](#7-requirements-and-observation) | D5 · B | Source describes work and local conditions. External records establish adoption and operational authority. |
| [ITER-01](#collection-policy) | D6 · D | Use `for_each`. Leave concurrency and sequential priority unknown until stated. |

| Rule | Follow-up decision | What an author or consumer can rely on |
|---|---|---|
| [SELECT-01](#collection-policy) | Selection | Stage `order` describes practice. A requirement uses `selection_order` to test it. |
| [CLOCK-01](#8-measurement) | Clocks | Use `local` for civil time and `operating` or `elapsed` for durations. |
| [TYPE-01](#item-declarations-and-property-paths) | Property domains | Machine-tested properties declare Boolean or categorical domains. |
| [PROP-01](#item-declarations-and-property-paths) | Property references | A property reference contains exactly one item ID and one property ID separated by a dot. |
| [PATH-01](#4-objects-and-histories) | Anonymous collection stages | The compiler generates an internal address when a stage has no ID. |
| [EVID-01](#7-requirements-and-observation) | Findings | Each check reports one of seven findings. |

| Rule | Slate | What an author or consumer can rely on |
|---|---|---|
| [HIST-01](#4-objects-and-histories) | A · History | A definition, a use, a run and a visit have distinct identities. |
| [ITEM-01](#resolving-an-item-at-a-use) | B · Binding | Only public names can be bound. Omitted bindings use the caller’s same name. |
| [ITEM-03](#item-declarations-and-property-paths) | B · Item kinds | Kind is optional. Material and information are distinct. A collection declaration identifies its member type. |
| [EACH-01](#5-composition-beyond-s1) | D · Iteration | Each member receives its own body visit and bindings. |
| [ORDER-01](#5-composition-beyond-s1) | D · Authority | Serial work alone establishes neither priority nor discretion. |
| [COLLECT-01](#5-composition-beyond-s1) | D · Outputs | Collected items retain their associations with producing visits. |
| [MEMBER-01](#control-transfers-and-scope) | D · Membership | The roster is fixed at entry. Unknown membership differs from an empty roster. |
| [REFINE-01](#6-refinement) | E · Refinement | Preserve specified properties across corresponding boundaries. Grouping adds no performed work. |
| [CHECK-01](#7-requirements-and-observation) | F · Checking | Evaluate each requirement in its owning scope with the correct subject, condition and clock. |
| [TIME-01](#8-measurement) | F · Measurement | Preserve the measurement basis and evidence. Account for gaps and overlaps before summing. |
| [WAIT-01](#8-measurement) | F · Waiting | Waiting ends at setup start, or at work start when setup is known to be absent. |

| Rule | Slate C | What an author or consumer can rely on |
|---|---|---|
| [CHOICE-01](#5-composition-beyond-s1) | Exclusive choice | One completed decision selects one labelled alternative. |
| [REPEAT-01](#5-composition-beyond-s1) | Structured repetition | Another pass starts in the nearest enclosing process body. |
| [PAR-01](#5-composition-beyond-s1) | Parallel work | Every required arm must finish before the group continues once. |
| [EXIT-01](#control-transfers-and-scope) | Control transfers | Each route has one continuation state. A rework annotation does not redirect it. |

| Rule | S1 contract | What an author or consumer can rely on |
|---|---|---|
| [FILE-02](#1-input-and-compatibility) | Input | Restricted YAML 1.2 streams support comments and multiple documents. |
| [FORM-01](#2-source-and-abstract-syntax) | Grammar | Lowercase ASCII identifiers and Unicode display text serve different purposes. |
| [FORM-02](#2-source-and-abstract-syntax) | Structural errors | Diagnostics point to the smallest actionable source location. |
| [ATOM-01](#2-source-and-abstract-syntax) | Atomic work | Omitted detail describes one atom of unspecified duration. |
| [SEQ-01](#2-source-and-abstract-syntax) | Sequence | Children occur in list order and grouping adds no work. |
| [BIND-01](#3-resolution-and-diagnostics) | Resolution | Forward references within a file are valid. Recursive definitions are invalid throughout Yellow Belt. |
| [BIND-02](#3-resolution-and-diagnostics) | Reuse | One definition can have multiple uses with distinct paths. |
| [DIAG-01](#3-resolution-and-diagnostics) | Diagnostics | The primary diagnostic is deterministic. Additional independent findings from the same phase are optional. |
| [LOWER-01](#9-compiler-output-and-tests) | Output | The resolved description preserves boundaries, identities, order and provenance. |

### Why these defaults matter

A second interpretation of the same source would make results depend on which compiler read it.
Separate migration makes each interpretation reviewable.
A qualified path can distinguish repeated uses within a revision, but a rename alone cannot establish correspondence across revisions.
A shared continuation lets a caller ignore distinctions that do not change its next action.
An explicit result mapping gives reviewers a place to check completeness.
Unknown continuation records a limit of knowledge, while a blocked continuation describes the work.
Explicit sharing prevents accidental aliasing without treating different names as proof of distinctness.
Applicability requires evidence about the organization that a description alone cannot provide.
A collection can be known before anyone knows its schedule.
Using the same construct throughout lets an author add that information without restructuring the process.

## How to read the rules

Sections 1–9 contain the 37 rules adopted for the Yellow Belt rewrite.
S1 identifies the first implementation subset.
Adoption defines the design contract and makes no claim about support in a released compiler.

Within a rule’s scope, **MUST** states an obligation, **MUST NOT** a prohibition, **SHOULD** a recommendation with room for a justified exception and **MAY** an option.
A rule’s table carries the same status.
Section 10 tracks open and deferred work.
The [detailed reference](#detailed-reference) explains the rules and their rationale.
Its examples cannot add productions to the grammar or override a rule.
The document field `status: accepted` concerns a process document’s approval for adoption.

**S1 conformance.**
Apply FILE-01 to input selection, FILE-02, FORM-01–02, ATOM-01, SEQ-01, BIND-01–02, DIAG-01 and LOWER-01 to the prototype.
USE-01 governs references when an external consumer associates a revision with the resulting paths.
S1 requires no revision field in source.
All other numbered rules cover later capabilities.
The [14 case files](../tests/fixtures/compiler/s1/README.md) and [expected observations](../tests/fixtures/compiler/s1/expected.json) exercise this subset.

## Glossary

| Term | Meaning |
|---|---|
| Run or process instance | One undertaking of a process, identified independently of whether it succeeds or conforms. |
| Definition | A description of work that can appear at one or more uses. |
| Use | One structural position of a process in a resolved expression. |
| Visit | One occasion within a run on which work reaches a use. |
| Pass | One traversal of a process body within a visit, including a fresh traversal after a repeat. |
| Occurrence | One instance of performed work at the chosen resolution, which grouping alone cannot create. |
| History | The occurrences, events, objects and relationships that characterize what happened in a run. |
| Binding | An association connecting a local name to its referent, including through a caller’s substitution. |
| Interface | The boundary visible to a caller, including public inputs, outputs and named results. |
| Precedence | A required ordering relation under which the earlier visit must complete before or at entry to the later visit. |

An item is what the work concerns or changes.
A resource enables work and a location identifies where work occurs.
A drawing or a compiler-generated node is a representation of a claim, with no independent authority to add an occurrence.

## 1. Input and compatibility

**FILE-01 (Adopted).**
The [source transition](#why-these-defaults-matter) is a clean break.
The compiler MUST implement one YAML-based `.flo` language and one semantic model.
S1 names a development milestone.
It MUST NOT retry a failed file under a legacy grammar.
The following is a complete document.

```yaml
process: fulfil_order
```

No `spec_version` declaration is required.
The compiler identifies its language edition.
An optional edition declaration may constrain compatibility for reproducibility.
It cannot select a legacy parser.
Keep it separate from the author’s document revision.
Generated artifacts MUST record the language, compiler and applicable schema versions.

Preserve the previous compiler in a tagged release and its examples as regression inputs.
Provide a separate one-way migration utility.
Translate only established meanings.
For example, an old graph cycle could describe planned repetition, correction or a return to a queue.
Identify ambiguous source locations for human review before claiming equivalence.
Version downstream interchange independently and verify compatibility with consumers such as LSS4PY.

| Question | Released source | S1 |
|---|---|---|
| Root | Versioned mapping with process metadata and steps | First YAML document declares the root process by scalar ID |
| Work without detail | Follow the released step contract | Omitted body denotes an atom |
| Reuse | Follow current inclusion rules | Following documents supply file-local definitions |
| Output | Current canonical graph and exchange contract | Resolved expression with source locations, internal only |

**FILE-02 (Adopted).**
The reader MUST accept a nonempty UTF-8 YAML 1.2 stream using block or flow collections, comments and document separators.
It MUST reject syntax errors, duplicate mapping keys, explicit tags, anchors, aliases and merge keys during reading.
It MUST resolve scalars using the YAML 1.2 core schema.
Shape checking MUST reject empty documents, non-string keys or values in scalar positions, and forms outside FORM-01.
For example, `on` is a string, while plain `true` is Boolean and needs quoting to serve as an ID.

## 2. Source and abstract syntax

**FORM-01 (Adopted).**
An S1 file MUST match exactly the following productions over parsed YAML values.
Braces denote a closed mapping with unordered fields, question marks mark optional fields and plus means one or more.
A stream is an ordered sequence of documents.
A document is exactly one mapping.

~~~text
Stream     = Definition+
Definition = {process: ID, name?: Text, steps?: List}
List       = [Step+]
Step       = Definition | Reference
Reference  = {ref: ID, id?: ID}
ID         = string matching the entire ASCII pattern [a-z][a-z0-9_]*
Text       = Unicode string containing at least one non-whitespace character
~~~

Identifiers use lowercase ASCII snake_case as defined by ID.
Field names are contextual and MUST NOT be globally reserved as identifiers.
For example, `process: process` uses the first spelling as a field and the second as its value.
Names and descriptions MAY contain Unicode text.
The `description` field itself lies outside S1.

Only stream-level definitions enter the file table.
Each inline definition is a local process.
The checker MUST reject unknown fields, nulls, ambiguous steps and empty step lists.
The grammar ends here for S1.

**Wider examples.**
The detailed reference also uses `document`, event boundaries, items, properties, bindings, decisions, outcomes, queues, transfers, repetition, rework, parallel work, collections, timing and requirements.
These forms are outside S1, even when shown as complete Yellow Belt files.
In the wider language, an outcome may contain an empty branch (`acceptable: []`).
That branch denotes Skip.
It is a different syntactic position from `steps: []`, which remains invalid.

**FORM-02 (Adopted).**
Structural diagnostics MUST identify the smallest actionable location and SHOULD include related spans when useful.
The checker MUST locate a conflicting `process` and `ref` at the second discriminant key, or a missing discriminant at the mapping start.
Otherwise it MUST point to the first unsupported key or invalid value in source order.
For `steps: []` this is the opening bracket.

**ATOM-01 (Adopted).**
An omitted body MUST elaborate to Atom.
One ordinary visit contributes one occurrence.
Duration is unspecified.
The compiler MUST NOT infer zero duration.
Algebraic Skip contributes no occurrence and has no S1 spelling.

**SEQ-01 (Adopted).**
A present body MUST elaborate to Seq in list order, retaining the containing boundary even for one child.
Ordinary completion requires each child to complete once in list order.
Gaps are possible.
Grouping MUST NOT add a performed occurrence.
An unfinished prefix does not establish completion.

## 3. Resolution and diagnostics

**BIND-01 (Adopted).**
The resolver MUST index all stream definitions by process ID, including the root, and reject duplicates.
It MUST resolve references against that table regardless of textual order.
The local key is the inline process ID or the reference’s explicit `id`, defaulting to its target ID.
Sibling keys MUST be unique.
Display names and local keys cannot change the file table.
Throughout Yellow Belt the resolver MUST reject direct and indirect recursion, including cycles in unused definitions.
Structured repetition remains a separate language construct.

**BIND-02 (Adopted).**
The compiler MUST retain each definition once, identify inline children by containing definition and lexical path, and preserve a reference’s local key, target and both source spans.
Traversal MUST extend the caller’s path at each step.
A compiler MAY share a resolved body across uses.
Children under different use keys retain distinct paths.

**Diagnostic codes for DIAG-01 (Adopted)**

| Phase | Diagnostic | Primary location | Related location |
|---|---|---|---|
| Read | YAML_INVALID | Failing token or repeated key | First key for duplicate |
| Shape | FORM_INVALID | Offending field or value, enclosing mapping if missing | — |
| Index | DUP_DEF | Later process ID | First definition |
| Bind | DUP_USE | Later local key | First sibling key |
| Bind | UNKNOWN_REF | Target scalar | — |
| Resolve | REF_CYCLE | Reference closing the cycle | Chain of references |

**DIAG-01 (Adopted).**
The compiler MUST check the whole stream at each phase, including unused definitions, and select one deterministic primary diagnostic from the first failing phase in the table above.
It MUST use document and source order within each phase, checking sibling keys before target lookup at each use.
It MAY report additional independent diagnostics from that same phase after the primary diagnostic.
It SHOULD suppress cascading findings caused by an earlier failure.
Cycle detection MUST follow definitions and child edges in source order.
Related spans identify earlier reference targets on the cycle in traversal order.
A self-reference has no earlier edge.

Locations MUST identify the file and one-based start line and column, with an exclusive end.
Count Unicode code points per line and CRLF as one break.
Lines continue across document separators.
Wording MAY vary.
Compilation MUST NOT emit a successful model after an error.

**Resolution example.**
In [shared-body.flo](../tests/fixtures/compiler/s1/shared-body.flo) the table has two entries.
Its root is `round`.
Both reference nodes point to the same `inspect` definition.
Its lexical child `scan` has one declaration but two use paths.
Neither path is a record of an actual scan.

~~~text
round → Seq(Use(incoming, inspect), Use(outgoing, inspect))
inspect → Seq(Inline(scan, Atom), Inline(sign, Atom))
~~~

Collect all declarations before validating targets.
To detect cycles, traverse each definition once, marking it active on entry and finished on exit.
An edge to an active definition closes a cycle.
An edge to a finished one reuses a checked body.
In particular, the second inspection above is valid.
With indexed names and constant expected lookup time, this walk is linear in the number of source nodes and reference edges.
Enumerating every expanded use path may take much longer.
A chain of definitions each using its predecessor twice doubles the number of paths at each level.
Keep the shared representation available to analyses that do not need expansion.

## 4. Objects and histories

**USE-01 (Adopted).**
Consumers MUST address a use by model revision and qualified use path.
Build the path from the root and locally unique use keys.
Changing a display label leaves the path unchanged.
Regrouping can change it.
Keep [cross-revision correspondence](#why-these-defaults-matter) outside authored FLO.
Preserve each observation’s original reference.
Require an established correspondence and a separate check of the analytical claim before reusing evidence across revisions.
A path match alone is insufficient.
Authors need no permanent UUIDs.

For example, a grouping operation can map `fulfil_order/fold_package` in one revision to `fulfil_order/prepare/fold_package` in the next.
A refactoring tool MAY generate this correspondence.
Confirm mappings between independently edited revisions before transferring evidence.
Reject stale or ambiguous references.
Check the subject, boundaries, cohort, clock and policy separately.
If the new description separates folding and packaging, the old observation may still measure the whole.
It supplies no duration for either part.

**PATH-01 (Adopted).**
The compiler MUST use the collection stage’s explicit `id` when supplied.
Otherwise it MUST generate a deterministic internal address that distinguishes the stage from its siblings within the same revision.
Descendant use paths MUST preserve that enclosing scope.
Member identities belong to visits.
Authors MUST NOT be required to write generated addresses.

For example, an implementation might distinguish two stages as `clean/@each[1]/wash` and `clean/@each[2]/dry`.
The spelling and numbering are illustrative.
Tools MUST NOT rely on them as an interchange format.
Authors SHOULD give an explicit ID to a stage cited across edits.
USE-01 still governs correspondence across revisions.

**HIST-01 (Adopted).**
The model MUST keep the definition, use path, run and visit distinct.
A visit identifies a particular occasion at a use, including its enclosing visit and member or pass when applicable.
A record can concern part of a visit or several objects.
Row number and display name are insufficient identities.
Interpret inputs and outputs relative to their bindings.
Reusing an item name can carry an object through work without asserting that its properties remain unchanged.

Separate the composition tree from histories, identity criteria, equivalence criteria, conformance judgments, refinement mappings and observations.
The [study synthesis](research/formal_semantics.md#flo-semantics--findings-from-studies-iiv) motivates these seven distinctions.
A compiler need not create seven data structures.
See [inputs and outputs](#inputs-outputs-and-identity) and [variation](#identity-variation-and-conformance).

### Resolving an item at a use

**ITEM-01 (Adopted).**
The resolver MUST resolve the procedure before interpreting its bindings.
Let the public interface be the union of its input and output names.
Begin with an identity mapping on that interface and replace each explicitly bound name with its caller name.
A name that occurs in both directions receives one substitution.
Reject a left-hand name outside the interface, citing the binding and the target declaration.
A caller may introduce a right-hand name at this point.
The absence of an observed supplier is an evidence question.

**ITEM-02 (Adopted).**
At each use, the resolver MUST group distinct public output names by their resolved caller name after applying defaults.
For each group of two or more, require every member to have an [explicit binding](#why-these-defaults-matter).
Report an implicit collision at the use, identifying the conflicting outputs and their common target.
A single name exposed as both input and output still counts as one output.

Suppose inspection exposes `quality_report` and `compliance_report`.

| Explicit bindings at this use | Interpretation |
|---|---|
| Neither | Two caller names. Whether the documents are distinct remains open. |
| Only `quality_report: compliance_report` | Invalid. The second output defaults to that same target. |
| Both explicitly bound to `compliance_report` | Valid, including the explicit self-binding. Preserve two associations to one item. |

Different names alone do not establish distinct objects.
Syntax to require distinctness is **deferred**.
Keep counts of output roles, associations and distinct objects separate.

For the [manufacturing example](#using-the-same-procedure-on-different-items), an implementation should expose the following associations.
The last column illustrates identity, without prescribing an identifier encoding.

| Use | Input item | Output report | Private findings |
|---|---|---|---|
| incoming | component | incoming_report | incoming/findings |
| outgoing | assembly | outgoing_report | outgoing/findings |

Apply the substitution to requirements inherited from the definition.
Retain the use, rule origin and binding that produced each resolved reference.
A requirement attached at a use adds to the inherited ones.
It cannot replace them.
Changing the outgoing binding must leave the incoming rule untouched.
See [order and authority](#order-and-authority).

### Item declarations and property paths

**ITEM-03 (Adopted).**
An item declaration MAY omit its kind.
`kind: material` identifies a physical thing and `kind: information` identifies informational content independently of its carrier.
A declaration with `collection_of: T` denotes a collection whose members conform to the visible item declaration T.
The checker MUST resolve T and reject conflicting scalar and collection declarations.
A roster’s membership is established for the visit, never inferred from the member type.
Resource and quantity kinds belong to different vocabularies.

**PROP-01 (Adopted).**
In a property test the checker MUST parse the key as exactly `ID "." ID`.
Both components follow the ID production separately.
The first names a visible item in the current scope, after binding.
The second names a property declared on that item.
A dot is a separator here and remains illegal inside an ID.
Reject empty components, extra dots, unknown items and undeclared properties.

**TYPE-01 (Adopted).**
A property referenced by a machine-checkable requirement MUST declare `domain: boolean` or `domain: category`.
Boolean tests accept only Boolean values.
A category MUST declare a nonempty `values` list of distinct strings.
Match those strings exactly.
The checker MUST reject mismatched test literals without coercion.
Missing observations of a well-typed property are evidence gaps, never source errors.
These typed fields are outside S1.

## 5. Composition beyond S1

The control-flow and collection rules below are adopted for Yellow Belt.
Their complete concrete grammar and error catalog remain open.
See [the algebra](#the-process-algebra) for completion rules and [results](#definitions-uses-and-results) for how a use consumes them.

| Rule | Status | What a conforming implementation MUST preserve | Counterexample to reject or distinguish |
|---|---|---|---|
| CHOICE-01 | Adopted | Count one decision occurrence per completed visit. Require unique labels and select exactly one alternative. An empty branch adds no work. Preserve the finding after reunion. | Two outcomes leading to the same successor need not have the same result. |
| REPEAT-01 | Adopted | Restart the nearest enclosing process body. Preserve prior occurrences and keep the enclosing visit’s clock running. A repeat may recur indefinitely. | Restarting an enclosing parallel from an unfinished arm is invalid. |
| PAR-01 | Adopted | Require completion of every distinct arm of this visit before continuing once. Listing order gives no priority. Overlap is permitted, never required. | A first-finisher release fails this interpretation. |
| EACH-01 | Adopted | Associate one body visit with each established member. Preserve local bindings and the rule for combining visits. | Two observations of L1 cannot discharge L2. |
| ORDER-01 | Adopted | Separate seriality, order of selection and authority to choose. Omitted mode means unknown. | Seeing A reviewed before B cannot tell us whether a rule required A first or the reviewer chose A freely. |
| COLLECT-01 | Adopted | Preserve correspondence to the producing visit, including conditional production. | A missing record alone cannot establish that a visit produced nothing. |

### Collection policy

**ITER-01 (Adopted).**
Authors MUST describe a collection stage with [Option D](#why-these-defaults-matter).
The following fields belong to the stage.
See [member visits](#describing-work-for-each-member-of-a-collection) and [order and authority](#order-and-authority) for worked examples.

| Field | Meaning | If omitted |
|---|---|---|
| `for_each` | Collection supplying the roster | Required |
| `steps` | Work for each member | Required |
| `id` | Stage identifier | Generated path segment under PATH-01 |
| `as` | Local member name | No member name introduced |
| `mode` | `unknown`, `sequential` or `parallel` | Unknown |
| `order` | Sequential selection by `receipt` or `any` | No selection rule asserted |
| `collect` | Associations from body outputs to enclosing collections | No collection declared here |
| `requirements` | Conditions governing the stage | No additional local requirements |

A sequential stage prevents overlap.
Its `order: any` grants discretion to choose any remaining member.
Its `order: receipt` uses the business receipt ranking, independent of file order.
A requirement about selection is separate from a statement of actual practice.
Parallel mode imposes no cross-member order.
Omitted mode and explicit `unknown` leave that question open.
Neither permits a projection to invent parallelism.

Preserve the all-members completion boundary and the local identity of each visit.
Use the [eight study cases](research/formal_semantics.md#collection-syntax-experiment-ii--what-does-each-tell-us) to check these properties.
Richer selection rules, dynamic membership, partial completion thresholds and cancellation are deferred.

**SELECT-01 (Adopted).**
A stage MAY state `order` only with `mode: sequential`.
This field describes practice.
An entry in `requirements` MUST use `selection_order: receipt` to test receipt order.
The checker MUST reject `order` as a requirement key and MUST NOT infer actual practice from the test.
In the examples, `customer_order` is an item identifier.

### Control transfers and scope

**RESULT-01 (Adopted).**
At a procedure use, [handling named results](#why-these-defaults-matter) is optional.
Without `outcomes`, all ordinary results share the continuation.
Preserve the returned label in every case.
When present, the mapping MUST bind every distinct public result exactly once.
Only explicit returns expose results.
Reject missing, extra or duplicate bindings.
The checker MUST reject wildcard and default handlers.

| Caller’s handling of `prepare` | Is the caller valid for results `acceptable` and `corrected`? | Is the unchanged caller valid after adding `damaged`? |
|---|---|---|
| Bare reference | Valid, common continuation | Valid, flag interface change for review |
| Both labels mapped to empty lists | Valid, retain both labels | Invalid, missing new result |
| Only corrected mapped | Invalid, missing acceptable | Invalid, two missing results |
| Both labels plus private defective finding | Invalid, extra binding | Still invalid if defective stays private |

Removing a result also changes the interface.
Flag it for review and reject any remaining binding to that removed result.

**CONT-01 (Adopted).**
An [unknown or blocked continuation](#why-these-defaults-matter) is valid even in an approved or current description.
Unknown means the description leaves the continuation open.
Blocked asserts that the arrangement in scope provides no way forward from this point.
Projections MUST distinguish both states and MUST NOT invent an outgoing route.
Neither licenses fallthrough, a return or a completed parallel arm.
An unknown continuation also gives no grounds to infer that completion is impossible.

| After the damaged finding | What follows about notification on this route? |
|---|---|
| Empty branch, followed by notification | Continue to notification without additional work. |
| Queue with explicit unknown continuation | Entry to the queue is described. Whether notification follows remains open. |
| Queue with explicit blocked continuation | There is no way forward to notification under the described arrangement. |
| Missing damaged binding in an explicit result map | Reject the incomplete mapping under RESULT-01. |

Authors MUST write `next: unknown` for an explicitly unresolved continuation and `next: blocked` for an established dead end.
A blank value cannot express either.
An explicit branch leading to either state satisfies result coverage.
Knowing which branch applies does not require knowing how it ends.

**EXIT-01 (Adopted).**
At each transfer point the compiler MUST distinguish five mutually exclusive states.
Ordinary continuation follows the enclosing sequence.
An explicit `next` takes one of `{return: label}`, `{repeat: true}`, `unknown` or `blocked`.
An outcome can specify a return or repeat directly when no intervening activity is needed.
The compiler MUST reject competing transfers and arbitrary jumps to named steps.
A `rework` annotation identifies corrective work independently of the transfer.
A planned rinse can repeat without a defect.
A correction can finish without a repeat.

Resolve a transfer where the author wrote it.
A return completes the current process.
A repeat begins another pass through its body.
A handler written at a `ref` belongs to the caller.
The compiler MUST reject a transfer that escapes an unfinished parallel arm or collection member.
A nested process inside an arm or member can return to its local caller or repeat locally.
Neither action discharges another arm or member.

Keep the decision finding separate from the enclosing procedure’s result.
In [preparation](#definitions-uses-and-results), the route through `defective` followed by unfinished correction has no `corrected` result.
A successor table that sends both paths directly to notification loses this distinction.

| Source situation | Resolution | Required negative case |
|---|---|---|
| Empty list in an outcome | Skip just this branch body and continue in the enclosing sequence | Do not erase the preceding decision occurrence. |
| Return at a decision outcome | Complete the current procedure with that label | Do not execute later steps of this procedure on that route. |
| Return after an activity | Emit the result on completion of that activity | An entry record alone does not establish the result. |
| Repeat after correction | Find the nearest enclosing process body and start another pass | Reject a transfer that also returns, or crosses out of an unfinished parallel arm. |
| Rework annotation | Retain the reason for a route independently of its destination | Planned repetition alone does not imply a defect. |

**Required control-flow conformance case.**
Use the complete [nested inspection example](#when-do-we-fold-the-clothes-again) when implementing Slate C beyond S1.
The compiler MUST resolve the two repeat sites to different process bodies.
A trace through the resolved description with the following findings MUST yield two `fold_package` occurrences and three `check` occurrences.

| Finding at check | Transfer | Next work |
|---|---|---|
| inconclusive | Repeat inside `inspect_package` | Inspect again without folding |
| defective | Return to `prepare`, whose handler repeats with rework | Fold again, then inspect |
| acceptable | Return to `prepare`, whose empty handler adds no work | Complete preparation |

**MEMBER-01 (Adopted).**
The interpretation MUST fix the roster at iteration entry.
Maintain per-visit associations between each member and any outputs.
The collected set is the image of that relation under output identity.
Two associations may have one target.
A known empty roster admits immediate completion.
An unavailable roster cannot establish completion by vacuity.
Record whether the body made an output on a route separately from whether the analyst observed it.
The [inspection round](#when-only-some-visits-produce-an-output) tests this distinction.

## 6. Refinement

**REFINE-01 (Adopted).**
An author claiming preservation MUST declare the correspondence of coarse and detailed boundaries, objects, outcomes and observations before substituting a body.
Check the requested preservation property under that correspondence.
Grouping children cannot create a second charge for their work.
Independently performed work needs its own occurrence.
A projection hiding a correction must still expose a returned result if the caller distinguishes it.
See [refinement](#abstraction-and-refinement) and [adding detail](#adding-detail-where-it-matters).

## 7. Requirements and observation

**SCOPE-01 (Adopted).**
Consumers MUST keep [organizational applicability](#why-these-defaults-matter) external in Yellow Belt.
Source MAY describe roles, sites, work, requirements, local conditions and document lifecycle.
For conformance, identify the exact revision and the external basis for applying it to this unit, purpose and period.
A document approved Friday for adoption Monday cannot establish that it governed Saturday’s orders.
If applicability remains uncertain, preserve that uncertainty.
Once a reference is selected, evaluate its local conditions, such as the arrival cutoff for a promise.
Keep the approving authority, effective interval, site or team and trial scope in the external record.
A single revision can apply as standard work at one site and as a trial at another.
Keep evidence of actual practice separately attributable.
A native portfolio and governance language is deferred.

**EVID-01 (Adopted).**
This table defines the seven permitted findings for Yellow Belt.
A checker MUST identify the reference revision, requirement, occasion, evidence and assumptions.
It MUST return one finding per check.
Serialization remains open.

| Finding | Grounds |
|---|---|
| Satisfied | The rule applies and the evidence establishes that the work met it. |
| Violated | The rule applies and the evidence establishes a breach. |
| Not applicable | We can establish that the case falls outside the rule. |
| Pending | The rule applies and we know the work is still awaiting an event that can settle the test in time. |
| Unknown | The available evidence leaves applicability or the result unresolved. |
| Conflict | No account of the relevant facts fits the evidence and assumptions together. |
| Not evaluated | The check has yet to be made, perhaps because the rule needs a person’s judgment. |

Use **Not evaluated** for a check that has not been performed.
For an attempted check, first resolve applicability.
Report **Conflict** if the relevant evidence admits no consistent account, **Unknown** with reason “applicability” if eligibility is unresolved, or **Not applicable** if excluded.
For an eligible case assess the test evidence for conflict, then for a decisive result.
Use **Pending** only with positive evidence that resolution is still possible in time.
Otherwise an inconclusive outcome is **Unknown** with reason “outcome”.
Retain the conflicting records for review.

**CHECK-01 (Adopted).**
The checker MUST apply a rule at the visit that owns it and resolve subject, condition, test and clock before comparison.
For the [Friday records](white_paper.md#friday-records) all numeric readings below are **operating minutes from Friday 07:00 shop-local time**.
The clock pauses during closure.
On that Friday, 09:00 corresponds to 120 and 17:00 to 600.
Both endpoints are inclusive.

| Evidence on the Friday operating clock | Finding for the same-day promise |
|---|---|
| Arrival 120, notification 600 | Satisfied |
| Arrival 120, notification 601 | Violated |
| Arrival 121, notification 601 | Not applicable |
| Arrival unavailable, notification 601, no other eligibility evidence | Unknown (applicability) |
| Eligible, known to be awaiting notification at 540, deadline still reachable | Pending |
| Eligible, no message record after the deadline, coverage unknown | Unknown (outcome) |
| Check deferred for human review | Not evaluated |
| Incompatible readings for the same unique arrival, both assumed exact | Conflict |

A missed deadline does not establish that the order was unready.
A finding about readiness requires a separate observation at the specified instant.

## 8. Measurement

**TIME-01 (Adopted).**
A measurement projection MUST carry the measured object, boundary events, clock, unit, cohort, statistic and provenance through projection.
For a particular interval subtract readings on a common clock.
Require coverage and absence of double counting before substituting a sum of parts.
Preserve setup separately from waiting.
Check the [measurement register](../.roadmap/issues/backlog/77a16e17-flo-measurement-repairs-and-release-checks.md) before migrating legacy names.
See [clock](#lead-time-and-the-clock), [addition](#when-can-we-add-the-times) and [source fields](#timing-the-work).

**CLOCK-01 (Adopted).**
For a local start cutoff and a same-day deadline, authors MUST specify `clock: local` on both `when.start` and `deadline`.
Interpret quoted 24-hour `HH:MM` values in the applicable site’s civil time zone on the visit’s local start date.
A duration test MUST name `operating` (scheduled intervals only) or `elapsed` (continuous time).
Consumers MUST establish the relevant calendar and mapping before converting readings.
If a missing mapping prevents a verdict, report Unknown.
Never interpret operating minutes directly as local time of day.

**WAIT-01 (Adopted).**
Both W/T observations and `wait_time` tests MUST measure the interval from queue entry to the start of setup for the associated work, or to work start when setup is known to be absent.
The interval excludes setup and processing.
Missing evidence of setup does not establish its absence.
Without a supported endpoint the measured duration remains unknown.
Compare a known duration with the inclusive maximum on the declared clock.

## 9. Compiler output and tests

**LOWER-01 (Adopted).**
At minimum, a successful S1 result MUST expose process boundaries, the root ID, file definition table, ordered child keys, inline bodies or resolved targets, optional names and source spans.
Traversal yields the same paths and precedence as the source.
File order outside the root may change locations without changing reference targets.
Runtime timestamps, durations and visit counts are absent from compilation.
Predicted occurrences in the cases assume an ordinary completion.

Before committing to a general IR, run four comparisons.
If a projection loses a required distinction, preserve extra structure or decline that projection with a reason.

| Pair | Observation that must distinguish the pair |
|---|---|
| Per-load versus whole-order wash barrier | Can dry 1 start before wash 2 finishes? |
| Unknown priority versus delegated choice | May the reviewer choose freely? |
| Group versus independently performed parent work | Does expanding the group add another occurrence? |
| Concurrent versus disjoint intervals of equal duration | Can their durations be summed to recover elapsed time? |

## 10. Adoption record

The numbered rules above are adopted for the rewrite.
Their adoption does not certify implementation, the broader [refinement proposal](research/formal_semantics.md#process-refinement-and-composition) or the [decision milestone](../.roadmap/issues/backlog/2652e34b-flo-0-5-3-language-decision-sprint.md#exit-review).

### Open specification details

The remaining choices concern how to express or exchange agreed meanings.
They include the optional edition field, lexical limits beyond S1, interchange encoding of generated addresses and findings, migration mappings, public diagnostics and how projections report lost information.

### Explicitly deferred

- Inclusive choice, interruption of parallel work and partial joins.
  Arbitrary jumps are excluded by EXIT-01.
- Nested property paths and general expressions in property tests.
  Yellow Belt accepts exactly two path components.
- A general assertion that two items must be distinct.
  ITEM-02 already governs shared bindings.
- A native portfolio and organizational governance language (Option C, the alternative not chosen for D5).
  Yellow Belt uses external adoption records.
- Richer collection selection policies, membership changes during a stage, partial completion thresholds and cancellation.
  ITER-01 retains the all-members completion boundary.

### Implementation evidence

These references are relative to this specification in the FLO repository.
See [the design rationale](#why-these-defaults-matter) for the tradeoffs.
The numbered rules state the decisions in full.

| Evidence | What it checks | Limit |
|---|---|---|
| [14 prototype inputs](../tests/fixtures/compiler/s1/README.md) and [expected results](../tests/fixtures/compiler/s1/expected.json) | Four valid streams and ten errors, including resolution, cycles, scope and diagnostic positions | The [document tests](../tests/policy/test_yellow_belt_documents.py) check fixtures, not compiler conformance. |
| [Eight collection cases](../scripts/studies/data/iteration_cases.yaml), [saved results](../scripts/studies/data/iteration_study.json) and [tests](../tests/unit/test_iteration_study.py) | Two laundry arrangements, invoices, document review, consultation, equipment inspection, damaged goods and retesting | Experimental headers compare spellings. The trial does not validate the full Yellow Belt grammar or measure comprehension. |
| [Six worked cases](white_paper.md#worked-investigations) and [Friday control](../scripts/experiments/washnfold/washnfold_control.md) | Evidence mappings, measurement assumptions and derived claims | Simulated records cannot establish the actual policy of a working shop. |

Run all 14 inputs against the prototype before expanding S1.
Have an independent reader derive the outputs from §§1–3 and 9.
Resolve discrepancies here before implementing.
Record the implementation revision separately from design approval.
The current trials exercise expectations only.

For each extension supply a closed shape, a resolution rule, paired cases and the required observations before admitting it into the compiler subset.
Follow the [contributor guidance](../CONTRIBUTING.md#coding-and-documentation-expectations).
No released schema changes follow from this draft.

### Extension review order

These are dependencies for compiler design.
They confer no release commitment.

1. **Scope and identity.**
   Review ITEM-01 with the shared procedure case.
   Check explicit sharing and default collisions under ITEM-02.
2. **Control and results.**
   Review EXIT-01 before choosing a graph representation.
   Check bare and explicit callers against RESULT-01 after a public result changes.
   Check a retry inside an arm against a retry that escapes it.
3. **Membership and joins.**
   Preserve fixed arms separately from data-dependent member visits.
   Compare known-empty, unknown and two-member rosters.
   Test ITER-01 with omitted mode, explicit parallelism and each sequential policy.
4. **Evidence and export.**
   Compare the eight CHECK-01 cases and the overlap cases before freezing serialized observations.
   Document any distinctions that the current exchange graph cannot carry.
   Keep an explicit link from each observation back to its use and rule.

## Detailed reference

**Informative commentary and examples.**
The following chapters explain the wider design.
Use the numbered rules above to resolve implementation questions.
Read fragments in the surrounding example’s scope.
S1 is deliberately smaller.
The running case uses the [Friday records](white_paper.md#friday-records).
Suppose the shop sends its messages as soon as the dryer stops.
A shorter time to notification can then coexist with a longer wait at the counter.
The distinction between readiness and notification motivates the boundary tests below.

| To implement or review | Meaning | Source examples |
|---|---|---|
| Basic processes | [Processes and descriptions](#processes-and-descriptions) | [Minimal source](#writing-down-the-work), [metadata](#identifying-the-document) |
| Scope and binding | [Objects](#inputs-outputs-and-identity) | [Definitions](#definitions-uses-and-results), [reuse](#using-the-same-procedure-on-different-items) |
| Control flow | [Process algebra](#the-process-algebra) | [Repetition](#returning-to-work), [parallel arms](#working-in-parallel) |
| Collections | [Process algebra](#the-process-algebra) | [Member visits](#describing-work-for-each-member-of-a-collection), [collection results](#collecting-the-outputs-of-individual-visits), [order](#order-and-authority) |
| Measurement | [Clock](#lead-time-and-the-clock) | [Timing](#timing-the-work) |
| Conformance | [Claims](#claims-and-requirements), [guarantees](#semantic-guarantees) | [Tests](#what-yellow-belt-can-check), [scope](#what-belongs-to-yellow-belt) |

## The Semantics of FLO

FLO is a language for constructing precise, compositional, empirically accountable descriptions of organizational processes.
What do we commit ourselves to when we say that washing precedes drying?
The answer depends on whether we mean a load or an order, whether we are describing practice or stating a requirement, and how much we know about either.

The rules below explain how to read the constructions we use in this design.
We use mathematical notation where it helps distinguish competing readings or gives us a consequence we can check.
The examples use definitions in a single file.
Only S1 has a closed grammar and diagnostic contract at this stage.

### Processes and descriptions

A *process* is an organized pattern of work through which people and resources act on materials or information in pursuit of a result.
A shop may have developed that pattern over years without anyone having designed it.
An individual undertaking of the work is a *run* or *process instance*.
Once the attendant accepts WNF-003 for laundering, we have a run to investigate, even if the shop subsequently loses the clothes.

We can begin a *description* of the shop’s work with a single expression, $\mathsf{FulfilOrder}$.
For now we treat the process as a black box.
A team starting a value stream map might ask three questions.
What are we following?
Where do we start?
Where do we stop?

Our *unit of analysis* for fulfilment is one customer order.
We follow it from the moment the customer joins the drop-off queue until the shop finishes sending the readiness message.
The *start event* and *stop event* mark the boundaries of the work we have chosen to study.
An event marks an instant in the history of a run.
Sending the message takes time.
Finishing it marks the end of that interval.
We can agree on all three answers before we know how the shop cleans a shirt.

With a time for each event on the same clock we can already measure lead time for orders that reached notification.
To find out how much of that time the clothes spent waiting for a dryer, we will have to look inside.

We develop the description as the investigation proceeds.
We can identify the machines, record the distance between them and specify how long each wash program takes before we know how staff decide which load to release next.
We can also describe the release rule before anyone has timed a cycle.
An *atomic* expression leaves the internal arrangement of the work undescribed.
It puts no limit on what else we can say about that work.

The choice of unit matters when we open the box.
Friday’s 39 orders gave us 65 loads and 330 activity records.
If we time one wash per load, our *unit of observation* is a load and our *unit of measurement* might be a minute.
We still owe the customer one answer about the order.

The *history* of a run comprises what has happened so far.
It distinguishes individual occurrences of work, the people and objects involved, how the occurrences relate to one another in time and the results they produced.
For WNF-003 we need to distinguish two washes, associate each with its load and follow both loads back to the same order.
A washer’s record of a finishing time gives us evidence about one occurrence.
We may need the attendant’s account to establish whose clothes were in the machine.

A description combines a *process expression* with claims about the work.
The expression gives the structure we have chosen to show.
To interpret it we need to know which cases it concerns, where the work under discussion begins and ends, and which distinctions the description retains.

### Inputs, outputs and identity

What does the customer leave with the attendant?
What does the shop make available in return?
We can answer both questions while fulfilment is still a black box.

An *input* is something the work takes in or consults.
An attendant can consult a ticket at sorting and again at collection.
A baker can use up the flour weighed out for a batch.
Calling something an input leaves open what becomes of it.

An *output* is something the work makes available.
When we list the ticket as an output of receiving an order, we say that it is available by the time receipt finishes.
We may learn later exactly when the attendant issued it.

An *outcome* tells us how the work turned out.
An inspection can produce a report and find the package defective.
The report is an output and *defective* is the outcome that calls for correction.

Suppose the attendant sorts the garments into two loads and passes those loads to cleaning.
We have said more than that sorting supplies laundry and cleaning accepts laundry.
Substituting two loads of the same weight from another customer would contradict our account.
The handoff identifies the particular things involved in this run.
It tells us nothing yet about who carried them, how far they travelled or how long they waited.

The same load can be an input and an output of washing.
Its condition can change while its identity persists.
An attendant who takes a shirt out of the washer and finds a stain has good reason to distinguish “we washed it” from “we got it clean.”
We can record the wash, the shop’s standard for cleanliness and the result of the inspection separately.

A *property* gives us something we can ask about an identified item at a specified point in the work.
Was this order ready for collection when the attendant began sending the message?
The shop might count it as ready only if all the garments were accounted for, the package was acceptable and the customer could collect it.
That definition tells us what to look for.
We still need evidence about this order at that moment.
Even a reliable finding at the end of staging needs some grounds for carrying it forward to the start of the message.

**What does a name identify?**
A laundry load is a kind of thing.
When the attendant says “put this load in the dryer,” the instruction concerns one particular load.
In the records for Friday we can pick it out by giving both the order number and the load label, say WNF-003 and L2.
Another order can have an L2 of its own.

A *binding* connects a name in a description to the thing it denotes on a particular occasion.
We can say that the same load goes through washing and drying long before we have a ticket number or a machine record.
The description tells us which identities must agree.
The records help us establish whether they did.

The inputs and outputs of a process give us names we can follow across its boundary.
Inside the process we can introduce names for things that matter only there.
Suppose the attendant makes a sorting slip and discards it once the bags are tagged.
The person investigating sorting can follow the slip without asking everyone who describes receipt to account for it.
If the cleaning crew also consults that slip, we have learned something about the handoff and can expose it as an output of receipt and an input to cleaning.

### Claims and requirements

“Washing precedes drying” might mean that each load must finish washing before that load enters a dryer.
It takes a stronger rule to keep every load of an order out of the dryers until the last wash finishes.
Suppose we agree that the attendant means the stronger rule.
We still need to know what the attendant is telling us about the shop.

- “We always wait for the last wash.”
  This is a claim about current practice.
  One well-established early start on an order in scope would refute it.
- “We’re supposed to wait for the last wash.”
  This reports a requirement.
  An early start would violate the rule, which might still be in force.
- “We could try waiting for the last wash.”
  This is a proposal.
  We can investigate what adopting it would do to the time loads spend waiting for a dryer.

FLO always describes work.
The same diagram can hang on the wall while we ask “Is this what we do?”, “Is this what we agreed to do?” and “What if we did this?”
In each reading the last wash must finish before any drying can begin.
What changes is the use we make of that description.
A shop can adopt it as a standard and use it prescriptively without changing a line of FLO.
If the shop tries the proposal on Monday, an early start last Friday might help explain why the trial was worth undertaking.

An author makes a *claim* whenever they describe some aspect of the work.
Putting two steps in sequence makes a claim about order.
Assigning the work to an attendant makes a claim about responsibility.
An unqualified account of current practice commits the author to the relationships stated for every case in scope.
A claim about a particular order, a sample mean or a frequency has its own scope.

A *requirement* states a condition the work must meet.
We need to know when it applies and what would count as meeting it.
“Send a message within four hours” concerns the elapsed time between two events.
“Send a message only when the order is ready” concerns the state of the order when the message goes out.
A shop can meet either requirement while breaking the other.
An attendant who sends a message too soon has still sent a message.
We need that occurrence in the history to establish the breach.
If the shop also calls for a follow-up after a premature message, we describe that work separately.

We can describe a requirement as soon as we learn of it, even if all we can write down is the customer’s wording.
Turning that wording into a test is itself a piece of process improvement work.
Does “within four hours” include the hours the shop is closed?
The analyst and the people who made the promise need to settle that question before a tool can give them a useful answer.

We also need grounds for each claim.
The service instructions can establish which deadline applies.
A pair of timestamps can establish how much time elapsed.
A target in a planning worksheet supplies neither fact on its own.

FLO leaves a question open when the description and its consequences do not settle it.
For example, the shop may require staff to wait for both washes even though we have yet to learn whether they do.
Conversely, the activities we observed on Friday may tell us exactly when drying began while leaving the rule open.

A *model* $M$ represents one possible account of the work and its setting.
It identifies the runs and their histories, the people, equipment and objects involved, the rules in force and the observations made.
It distinguishes proposed arrangements from those in force.
Why include the rules as well as the histories?
Two shops could have identical records of washer starts.
Even if washer 1 always started first, one shop might permit either starting order while the other requires priority for washer 1.
Silence about priority leaves both possibilities open.

Write $M \models D$ when the claims in description $D$ hold in $M$ within their stated scope.
Suppose we report both that the shop requires staff to wait for all washes and that one attendant started a dryer early.
A model in which the rule was in force and the attendant broke it satisfies both claims.
If we also claim that everyone always waited during that period, no model can satisfy all three.
The meaning of $D$ is the collection of models that satisfy its claims.

$$
\llbracket D \rrbracket = \{M \mid M \models D\}.
$$

This gives us a practical test for what we can conclude from a description.
If two models fit the description but give different answers to our question, we can point to the difference and decide whether to investigate it.
To establish whether either washer has priority, we might learn more by asking the shift supervisor for the release instructions than by collecting another month of start times.

### The process algebra

When an attendant says “We wash the clothes, then we dry them,” it matters whether we follow a load or the whole order.
Sequence and parallel composition let us express both arrangements for a particular order.
Collection iteration lets us describe the work for as many loads as the order contains.
Choice and repetition let us describe how the shop responds when something needs attention.

We build a compound process from simpler processes and can use the result in turn wherever its boundaries and outcomes fit.
The expression forms a tree that shows which work belongs to each part of the process.
The rule at each branch tells us how to combine the work beneath it.
We use mathematical notation here, with $P$, $Q$ and $R$ standing for process expressions of any size.

A *definition* describes a process, a *use* locates it in a larger expression, and a *visit* is one occasion on which a run reaches that use.
Using the same inspection procedure at receipt and shipment gives two uses of one definition.
Suppose an order passes inspection at receipt and needs two inspections at shipment.
The tree shows the two uses of the inspection procedure.
The history of the run records three visits to it, one at receipt and two at shipment.

To check a visit against an expression, first fix which work counts at this resolution.
Account for every occurrence in that view, matching it to its use and to the objects involved.
For a compound expression, check each visited part in the same way and apply the rule that combines them.
A match so far leaves open whether the visit will finish.
We call a completion *ordinary* when the work reaches the point where the enclosing process can take its usual next step.
An inspection can complete ordinarily with a finding of *defective*.
These operators give no rule for interrupting an inspection and abandoning the order halfway through.

**The boundaries of a visit.**
Suppose the customer joins the queue at 8:58 and the attendant starts work on the ticket at 9:04.
Does receipt begin at 8:58 or 9:04?
If we include the queue in receipt, the customer’s arrival starts both receipt and fulfilment.
If we begin receipt when the attendant takes up the order, the first six minutes still belong to fulfilment.

Write $s(P)$ and $e(P)$ for the times of the start and stop events of a completed visit to $P$.
For a visit to $Q$ inside it, on the same clock,

$$
s(P) \leq s(Q) \leq e(Q) \leq e(P).
$$

The first step can begin after the enclosing process starts and the last step can finish before it ends.
We can say explicitly when a step and its enclosing process share a boundary event.
Two equal clock readings alone cannot establish that identity.
Two customers can join a queue in the same recorded minute.
Nor does a gap between two recorded activities tell us what occupied it.
It might contain a wait, a setup or work we have yet to describe.

A visit in progress has a start and may have no stop event yet.
That differs from a completed visit whose stop time we failed to record.

**Atomic and empty work.**
A visit to an atom $a$ contributes one occurrence of the work at the chosen resolution.
An inspection still counts as an occurrence if nobody timed it or if the clock recorded zero elapsed seconds.
The expression $\mathsf{skip}$ completes immediately and contributes no occurrence of work.
We use it when a particular result calls for nothing further before the process continues.

**Sequence.**
An ordinary completion of $P;Q$ requires one completed visit to $P$ followed by one to $Q$.
$Q$ may begin as soon as $P$ completes or some time later.
The sequence completes ordinarily when $Q$ does.
A process that contains this sequence can have a later stop event of its own.
If $P$ ends the current pass by calling for a repeat, we leave $Q$ unvisited on that pass.
An order waiting between the two is consistent with the sequence so far, even if we have no assurance that anyone will ever take the next step.

Suppose $\mathsf{Wash};\mathsf{Dry}$ describes the machine cycles for one load.
Wheeling a cart between machines falls outside that view.
A second wash cycle counts, and the sequence as written does not account for it.
If $\mathsf{Wash}$ instead denotes the entire washing stage, that stage might itself contain several cycles.
We need to settle what we are counting before we compare the description with the work.

Here $P \equiv Q$ means that for every ordinarily completed visit to either expression there is a completed visit to the other with the same occurrences of work in the same order at the chosen resolution.
For this comparison we set aside group names, measurement boundaries and durations.
Regrouping a sequence or inserting empty work then makes no difference.

$$
(P;Q);R \equiv P;(Q;R)
\qquad
P;\mathsf{skip} \equiv P \equiv \mathsf{skip};P.
$$

For example, grouping folding with packaging preserves the order of the work while giving us a new interval to measure.

**Parallel composition.**
In $\operatorname{parallel}\{P,Q\}$ both arms are required.
The operator imposes no order between them.
Their work may overlap, though a shortage of machines may prevent it.
When both arms of this visit complete, the pair completes once.
This gives the enclosing process one completion to act on, regardless of how many arms there were.
The operator assigns no machines and tells us nothing about their capacity.

For WNF-003 let $W_i$ and $D_i$ denote washing and drying load $i$.
Compare the two arrangements.

$$
\begin{aligned}
A &= \operatorname{parallel}\{W_1;D_1,\ W_2;D_2\}\\
B &= \operatorname{parallel}\{W_1,W_2\};
     \operatorname{parallel}\{D_1,D_2\}.
\end{aligned}
$$

Under $A$ the first load can enter a free dryer while the second is washing.
Under $B$ neither load can begin drying until both washes have finished.
A useful question for the attendant is “What would you do if the second washer stopped halfway through?”

If folding follows either arrangement in sequence, it must wait for both loads.
Finishing a load from another order cannot satisfy that condition.

**Collection iteration.**
On our simulated Friday, 13 orders filled one load each and 26 filled two.
We can describe the work for all 39 orders without knowing in advance how many loads any one customer will bring.

A *collection* is a finite set of individually distinguishable members.
Two loads of the same weight are still two loads.
Two records of the same load still concern one member.
Membership alone gives the loads no order of precedence.

Write $\operatorname{each}_{x\in S} P(x)$ for a visit to $P$ for each member $x$ of a collection $S$.
Each visit binds $x$ to its own member.
Names introduced within the body are local to that member visit.
Membership is fixed on entry to the iteration and may differ from one run to the next.
Each member gets one visit, which can itself include repetition.
The iteration completes once every visit has finished.
For an empty collection it completes immediately without visiting the body.
A missing list of members gives us no grounds to conclude that the collection was empty.
A second rinse of L1 cannot satisfy a requirement to rinse L2.

Let $L(o)$ be the loads identified at sorting for order $o$.
Suppose we know only that each load goes through washing and then drying.

$$
\operatorname{each}_{\ell\in L(o)} (W_\ell;D_\ell)
$$

If preparation follows this iteration, it must wait for every load to finish drying.
We still have to ask whether the first load can enter a dryer while another is washing.

The *mode* of an iteration describes how the member visits fit together.
By default the mode is unknown.
We specify the work for each member and the condition for completion while leaving open how the visits are ordered relative to one another.
In sequential mode one visit must finish before the next begins.
Which member goes first is a separate question.
In parallel mode the visits form the arms of a parallel composition.
The composition itself gives no arm priority.
Choosing parallel mode tells the reader that this part of the description imposes no order between members.
The shop may have a separate rule about which load gets the first available machine.

With parallel iteration we can now write both arrangements for an arbitrary order.

$$
\begin{aligned}
A(o) &= \mathop{\parallel}_{\ell\in L(o)} (W_\ell;D_\ell)\\
B(o) &= \left(\mathop{\parallel}_{\ell\in L(o)} W_\ell\right);
        \left(\mathop{\parallel}_{\ell\in L(o)} D_\ell\right).
\end{aligned}
$$

For WNF-003 these give the two expressions above.
For a single load they give the same sequence.
That is why we need a customer with more than one load to see the difference in practice.

**Collecting outputs.**
The loads that leave cleaning are the loads identified at sorting.
We already know which collection to follow.
Now consider an office that takes a batch of shipments and invoices each one.
Which invoices should the clerk reconcile when the batch is finished?

We can identify the collection by specifying which output of the individual visits contributes to it.
Suppose the clerk shows us the following account.

| Shipment | Invoice covering it |
|---|---|
| S1 | I1 |
| S2 | I1 |
| S3 | I2 |

The office has accounted for three shipments with two invoices.
A count of invoices alone would leave us unable to tell which shipment, if any, had been overlooked.

Let $S$ be the shipments.
For a completed iteration, let $R$ contain the pair $(s,i)$ when the visit for shipment $s$ makes invoice $i$ available as its named output.
The collection $I$ consists of the distinct invoices in those pairs.

$$
\begin{aligned}
R &= \{(\mathrm{S1},\mathrm{I1}),(\mathrm{S2},\mathrm{I1}),(\mathrm{S3},\mathrm{I2})\},\\
I &= \{i \mid \exists s \in S,\ (s,i)\in R\} = \{\mathrm{I1},\mathrm{I2}\}.
\end{aligned}
$$

We retain both the collection and the correspondence.
An inquiry about the amount billed should count I1 once.
An inquiry about coverage needs both its links to shipments.
A rule requiring a separate invoice for every shipment would add a further condition.

For each named output a completed member visit contributes either one item or none, according to the route taken.
Two separate invoices for the same amount still count twice.

Suppose a shop issues a maintenance request only when a machine fails inspection.
A machine that passes contributes no request.
If the shop claims that every failed inspection leads to a request, one confirmed omission would refute the claim.

The full collection becomes available to the enclosing process when the iteration completes.
An empty iteration supplies an empty collection for each output we collect.
Individual items may be available earlier.
Collecting their identities adds no ordering rule, work or elapsed time.
If the clerk has to gather paper invoices into a packet, we still need to describe that work.

**Choice.**
Each visit to a choice takes exactly one labelled alternative.
Suppose the result of inspecting a package determines what happens next.

$$
\mathsf{Check};
\operatorname{choice}\{
  \text{acceptable}\mapsto\mathsf{skip},\
  \text{defective}\mapsto\mathsf{Correct}
\}.
$$

An acceptable package can go straight to the notification queue.
A defective package takes the correction route, and the choice completes when correction finishes.
Both routes lead to the same queue.
We retain the inspection result so that we can still ask which orders needed correction.
Here the result of this particular check determines the route.
If we know only which routes staff take, the routes alone give us no grounds to attribute their choice to an inspection result.

**Repetition.**
“We put it right and try again.”
What exactly do we try again?
At Wash n’ Fold the answer matters to the person who just finished folding the clothes.

Suppose the attendant corrects the package and inspects it again.
Folding and packaging take place once.
Inspection and any correction it calls for belong together inside a process we will call *CheckPackage*.

A *pass* through a process begins at the start of its body.
If a route calls for a repeat, that pass ends and a fresh pass begins at the start of the same body.
The repeat belongs to the immediately enclosing process.
A single visit to that process can therefore include several passes.
Only the final pass completes the visit and makes any public result available to the caller.
The caller can respond to that result by repeating its own work.

Write $\operatorname{loop}(P)$ for a process whose body $P$ can call for another pass.
In the expression below, $\mathsf{repeat}$ ends the current pass and $\mathsf{skip}$ lets the acceptable route finish without further work.

$$
\begin{aligned}
\mathsf{Prepare} &= \mathsf{FoldPackage};\mathsf{CheckPackage},\\
\mathsf{CheckPackage} &= \operatorname{loop}(P),\\
P &= \mathsf{Check};\operatorname{choice}\{\\
&\quad \text{acceptable}\mapsto\mathsf{skip},\\
&\quad \text{defective}\mapsto\mathsf{Correct};\mathsf{repeat}\}.
\end{aligned}
$$

A repeat contributes no work of its own.
Each pass gives us fresh visits to the steps it reaches.
If the package fails twice and passes on the third attempt, we count three inspections, two corrections and one completed visit to *CheckPackage*.
The interval from the start of the first pass to the end of the last includes any waits in between.
The enclosing visit keeps its original start event throughout.
We are still following the same order and the same package, and we retain the record of each attempt.

We can check the count for any number of failures.
Write $P^0=\mathsf{skip}$ and $P^{n+1}=P^n;P$ for a fixed number of visits in sequence.
After $n$ failed checks followed by acceptance, the work inside *CheckPackage* is

$$
(\mathsf{Check};\mathsf{Correct})^n;\mathsf{Check}.
$$

The repeat rule supplies no upper bound on $n$ and gives us no assurance of eventual acceptance.
An order that goes straight from correction to the notification queue fits the earlier choice and violates the shop’s requirement to reinspect.
A log that records corrections but omits inspections cannot establish which route the order took.

The bindings at the boundary of the repeated process last for the whole visit.
Names introduced only inside its body are local to a pass.
Suppose each inspection involves a worksheet.
On the next pass the attendant might amend the first worksheet or start a fresh one.
Using the same local name on both passes leaves that question open.
If we know the same worksheet accompanies the package throughout, we can make it an input and an output of the repeated process.

This distinction matters when an inspection repeats within a collection.
Suppose twelve machines require fifteen tests and each completed inspection supplies one final report.
We have twelve contributions to the collection of reports.
The three extra tests belong to the history of the work.
Counting the final reports alone cannot tell us how many tests the inspectors performed.

The boundary also tells us what a repeat leaves alone.
A process inside a parallel branch can repeat while the other branches continue.
Inside a collection iteration the repeated process still concerns the same member.
A repeat cannot leave an unfinished branch or member visit to restart work outside it.
The reunion still requires every branch or member to finish.

There is a further question for the shop.
Must the order still be fit for collection when the message goes out?
A package might pass inspection and then be damaged in the queue.
A requirement that the package be fit for collection applies at the moment of notification.
The sequence alone cannot establish that the requirement was met.

### Abstraction and refinement

The customer wants to know how long the order took.
The attendant wants to know which load held it up.
We should be able to open up the cleaning step to investigate the second question and get the same answer to the first.

At the order level we might write

$$
\mathsf{FulfilOrder} =
\mathsf{Receive};\mathsf{Clean};\mathsf{Prepare};\mathsf{Notify}.
$$

Here *Notify* includes waiting for the notification batch, staging the order and sending the message.
Giving those activities a collective name adds no work.
It lets us refer to the whole interval even when we have described its parts.

An *abstraction* retains the distinctions we need for a particular inquiry.
For WNF-003 we can group the washing and drying of both loads into one visit to *Clean*.
We retain the identity of the order and the point at which the last of its loads finishes drying.
That tells us when all the drying is done.
Whether the order can enter preparation immediately depends on the shop’s release rule.

Moving a process boundary can change which work repeats.
Suppose the shop actually folds and packages the clothes again after each failed check.
Putting the repeat inside *CheckPackage* would leave that work out of every subsequent pass.
To preserve the original account we would have to repeat *Prepare*.

Some distinctions matter even when we hide the work that produced them.
Suppose the team wants to know how often a package needed correction.
We can let *Prepare* report *acceptable* if the package passed the initial check and *corrected* if it needed correction before release.
Both routes lead to the same queue.
Keeping the result lets us count corrected orders from the order-level view.

A *refinement* adds detail while preserving the claims of the earlier account.
Opening fulfilment leaves us following one order from drop-off to notification.
The shop’s promise still covers the whole interval, including any waiting we discover inside it.
Starting the clock at ticket issue instead would change the question.
It could even remove a customer from the group entitled to same-day service.

We can test the structural part of a proposed refinement by reading it back at the earlier resolution.
Let $\mathcal H_{\mathrm{detail}}$ and $\mathcal H_{\mathrm{coarse}}$ be the sets of histories we can describe at the two resolutions for the same undertaking.
The projection $\pi\colon\mathcal H_{\mathrm{detail}}\to\mathcal H_{\mathrm{coarse}}$ takes a detailed history $h$ and retains the distinctions visible at the earlier resolution.
For instance, it can replace the wash and dry visits for both loads with a single visit to *Clean* for the order.
Every history that fits the refined expression must project to one that fits the original.
In particular, the projection must preserve the unit we follow, the boundaries we name, the identities of the stated inputs and outputs and any outcomes the original exposes.
For instance, a detailed history that assigns I2 to S1 in place of I1 fails to preserve the original shipment–invoice correspondence, even if it lists exactly the same shipments and invoices.

A history that fits the earlier account need not fit the refinement.
Both washing arrangements $A$ and $B$ can refine a black box called *Clean*.
Once we specify $B$, we rule out histories in which one load begins drying while another is still washing.

Suppose *Clean* takes in the loads made up at sorting and passes those same loads to *Prepare*.
Here the shop identifies a load by the garments grouped together at sorting.
A more detailed account can identify the washer and dryer used for each load.
If we discover that staff routinely split heavy loads between dryers, we have another question to ask.
Do they put the original loads back together before handing them on?
If they do, we can keep the original account at the boundary and describe the split inside *Clean*.
If they hand on different groupings, we need to revise our earlier claim about what crosses that boundary.
We might still be able to follow the same garments.

For a measurement, we must also say which quantity survives the change of view.
On Friday 91 we measure operating lead time $T$ from the moment the customer joins the drop-off queue until the shop finishes sending the readiness message.
For WNF-003 that is $178.4-12.1=166.3$ operating minutes.
If $\pi$ preserves those two events and their readings on the same operating clock for the same order, then

$$
T_{\mathrm{detail}}(h)=T_{\mathrm{coarse}}(\pi(h)).
$$

This is analytical continuity under refinement.
Two washers running together for thirty minutes contribute sixty washer-minutes to equipment use.
Only thirty minutes pass for the customer.

Refining the description and refining the measurement are separate decisions.
The shop recorded 12.9 minutes of work for folding and packaging WNF-003 together on the first attempt.
Suppose we now show the two steps separately.
The original measurement still belongs to the combined work.
It tells us neither how long folding took nor how long packaging took.
If we subsequently obtain separate timings for that same visit, adding them to the combined figure would count the work twice.

Sometimes opening the box reveals a mistake.
If our account says the shop waits for both washes and we establish that staff routinely start drying the first load sooner, we need to correct the account.
If the shop used to wait and has since changed its release rule, we need to record when the new practice took effect.
The two revisions might produce the same map today and give quite different answers about last Friday.

### Lead time and the clock

How long did WNF-019 take?
On the Friday operating clock the customer arrived at minute 100.0 (08:40 local).
The shop closed at minute 690 (18:30 local).
The operating clock paused at 690 and resumed at reopening.
Notification finished at operating minute 782.0.
The total was 782.0 − 100.0 = 682.0 operating minutes.
That total includes 590 minutes before closing and 92 after reopening.
How long did the customer wait while the shop was closed?
The two readings leave that question open.

*Lead time* (L/T) measures the interval between the start and stop events for one work unit.
Unless we specify another clock, it includes all calendar time in that interval.
*Operating lead time* counts only the portions during which the process is scheduled to operate.
We report the operating calendar or the conventions of the supplied operating clock with the measure.

Let $s$ and $e$ be the two instants on a continuous timeline and let $O$ be the union of the scheduled operating intervals.
Writing $\mu$ for duration gives us

$$
T_{\mathrm{elapsed}}=e-s,\qquad
T_{\mathrm{operating}}=\mu([s,e]\cap O).
$$

A lunch closure, an overnight closure and a holiday all work the same way.
When a source already reports cumulative operating minutes we can take the difference directly.
Subtracting the closure again would understate the wait.

A *deadline* fixes a point on the calendar.
For WNF-016 the shop had until 5 p.m. on Friday.
The order arrived at minute 88.0 and notification finished at 686.3.
Its operating lead time was only 598.3 minutes, yet the shop missed the deadline by 86.3 minutes.
Minute 600 measured from opening and 600 minutes measured from the customer’s arrival answer different questions.

The Friday case tells us exactly where both cutoffs fall on its operating clock.
There is no scheduled closure between opening at 7 a.m. and the deadline at 5 p.m.
In general an operating clock has the same reading at closing and reopening.
If a deadline falls between those instants, that reading alone cannot tell us on which side of the deadline an event occurred.
Where the evidence permits both answers, the deadline finding is *unknown* even if we know the operating lead time exactly.

### When can we add the times?

“How long do the clothes wait for a washer?”

Friday’s records give us two good answers.
For each load, measure from entry to the washing queue until setup begins for that load.
The 65 waits average 500.9 operating minutes.
For each order, measure from the earliest queue entry among its loads until setup begins for the first of them.
Those 39 waits average 501.7 operating minutes.

Take WNF-003.
Both loads entered the queue at 21.5.
Setup began at 23.9 for L1 and 25.1 for L2.
The order spent 2.4 minutes in the batch release queue.
Those same 2.4 minutes are already in both load waits.
Putting the order-level queue on a map tells the reader where to look for delay.
Adding that time to either load’s wait would count those minutes twice.

Before adding durations, identify the unit we follow and the interval we want to explain.
Check that the parts concern that unit on the same clock, cover the interval and count each portion once.
Where we know the full interval, we can report how much time remains unaccounted for and ask what happened.
Where we know only the processing time, we can report that and leave the full lead time open.

A tool should distinguish the lead time we measured from one we calculated for a proposed arrangement.
Suppose the team allows five minutes for setup at a new station.
An estimate using that allowance should retain the assumption.
A missing observation of setup at the old station gives us no grounds for entering zero in the comparison.

A summary adds another question.
Were the observations made on the same cases?
If we have a complete partition of each order’s lead time, we can add the component means over those same orders to recover the mean lead time.
Even then, adding the component medians need not give the median for an order.
To find the 90th percentile, form the order intervals first, identify the cohort and state the percentile method.

For example, the 21 orders eligible for Friday’s promise give us 21 operating lead times.
In ascending order the nineteenth observation is 676.2 minutes.
That is the nearest-rank P90 for those orders.
To ask whether an individual order met its deadline, we still need its time of notification.

### Knowledge and evidence

Had both loads of WNF-003 finished washing when the first began drying?
On the simulation clock the two recorded washes ended at 55.1 and 56.3 minutes.
The first recorded drying began at 57.0.
If the records cover both loads, identify the right order and give us comparable times accurate enough to settle the sequence, we can answer yes.

Did the shop require the attendant to wait for both washes?
Let $w_i$ be the end of washing load $i$ and $d_i$ the start of drying that load.
For these two loads the timing tests are

$$
\begin{aligned}
A &: w_1 \le d_1 \quad\text{and}\quad w_2 \le d_2,\\
B &: \max(w_1,w_2) \le \min(d_1,d_2).
\end{aligned}
$$

The order passes the stronger test, $56.3 \le 57.0$, so it passes both.
The timing alone cannot tell us which rule applied.
Under $A$ the first load might have waited because no dryer was free.
Under $B$ it would have had to wait for the second wash even with a dryer standing idle.
We could ask the attendant what the shop permits in those circumstances.

An *observation procedure* determines what we can learn from a record.
Write $O_s(e,h)$ when procedure $s$ could have produced evidence $e$ from history $h$.
Several histories may yield the same evidence.
Let $K$ collect the assumptions we have grounds to make about the case, and write $K(h)$ when a history meets them.
The histories we need to consider are

$$
\mathcal H_s(e,K)=\{h\mid O_s(e,h)\land K(h)\}.
$$

To test a claim about the case, ask whether it holds in those histories.

| What we find | What we can conclude |
|---|---|
| At least one history fits and all agree the claim holds | The evidence establishes the claim under our assumptions. |
| At least one history fits and all contradict the claim | The evidence refutes the claim under our assumptions. |
| Some support the claim and others contradict it | The question remains open. |
| No history fits | The records, our account of how they were produced or our assumptions need investigation. |

If we are testing whether staff followed a rule, we must leave room for histories in which they broke it.
Imagine another order with the same wash times.
Suppose drying began at 56.0 for load 1 and 57.6 for load 2.
Each load would pass its own timing test under $A$, but $56.0 < 56.3$ would rule out $B$ as an account of that order.
It would leave open whether the shop permitted the early start.

Identity matters just as much as time.
Suppose we want to check a rule requiring every load to finish drying before the order enters the folding queue.
Taking the washed loads as the complete roster, we expect L1 and L2 on WNF-003.
They finished drying at 108.5 and 109.1, and the order entered the queue at 109.1.
Two drying records with those same times for L1 and L3 would leave L2 unaccounted for.
Checking the start of folding at 129.6 would answer a different question.

Suppose we have inspection results for eleven of twelve machines.
Three failed and we can trace a maintenance request to each of the three.
The missing result could belong to a machine that passed or to one that failed.
Three known requests therefore leave open whether we should look for another.
Even if we establish that the twelfth machine failed, we still have to check whether anyone issued a request for it.

The observation procedure matters especially when a record is missing.
Friday’s log contains five corrections and no separate entries for packaging checks.
The notes on all five corrections report a failed check.
An analysis restricted to activity names would discard that evidence.
For an order with no correction or inspection note, the same activity records could follow a successful check or no check at all.
Suppose instead that we have a complete register that would contain an entry for every check on that order during the period in question.
An empty search result now rules out every history containing such a check.
Whether anyone authorized the omission is a further question.

An event in a run and a record of that event are different things.
The team doing the analysis specifies how to match a record to the order, the visit and the event it concerns.
For Friday we matched `Arrival` in the summary to `Queue Entry` on the drop-off activity using `Order ID`.
For a second pass through an inspection we would need to distinguish the attempts as well.
A second record of the same arrival gives us another observation to compare.
If the sources disagree, we can investigate how each time was recorded without changing our definition of arrival.

The correspondence belongs with the evidence for the analysis.
A shop can replace its ticketing system and supply a new correspondence while keeping the same FLO description.
The same holds for the schedule used to interpret local timestamps or calculate operating time.

A *measurement* is an observation directed at a particular quantity.
Suppose the ticket records when the attendant entered the order and we want to measure turnaround from the customer’s arrival.
Two customers with identical entry and notification times could have waited different lengths of time before entry.
No calculation on those timestamps alone can recover both turnaround times exactly.
We can start recording arrivals, estimate the missing waits under explicit assumptions or report the interval we can measure and name its actual starting point.

### Identity, variation and conformance

Suppose Wash n’ Fold introduces an express service.
A customer pays for it and the attendant puts the order in the ordinary queue.
Is this an express order?
If we answer by looking at the queue, every express order sent to the wrong queue will disappear from our investigation.

We identify a run by the undertaking we are following.
For an accepted order we include the time the customer spent in the drop-off queue before acceptance.
If the customer later complains about the delay, handling the complaint is a second undertaking concerning the same order.
The ticket number helps us link the two runs.
If the shop handles two separate complaints about that order, counting distinct ticket numbers will count only one.

A *conformance* check compares a run with a description chosen for the inquiry.
A difference may expose an error in our account, a change in practice or an authorized exception.
To call it a violation we need to establish which rule was in force for that run and whether it applied.
Suppose the shop’s standard governs the first queue assignment for orders sold as express while the standard is in force.
At that assignment the attendant must select the priority queue.
Moving a misdirected order there later may save the customer a delay.
It cannot change where the order went first.

For a standard with several requirements we assess each requirement separately.
Let $D$ denote the first-assignment requirement and $H(r)$ the history of run $r$.
We can now state two separate tests.

- $A_D(r)$ asks whether the requirement applies.
  Did the customer buy express service for this order while the standard was in force?
- $B_D(H(r))$ asks whether the work met the requirement.
  Was the first queue assignment for this order to the priority queue?

This rule governs the choice of queue when an assignment occurs.
Until then, the choice is pending.
A requirement to assign every order within a given time would be a separate test.
Let $R_{\mathrm{assigned}}$ be the runs in which a first assignment has occurred.
The violations of the queue selection rule are

$$
\{r \in R_{\mathrm{assigned}} \mid A_D(r) \land \neg B_D(H(r))\}.
$$

The ticket can establish what the customer bought.
A record showing only the current queue may leave the first assignment unknown.
An order we know is awaiting assignment differs from one whose assignment records are missing.
Both belong in the review if the ticket establishes eligibility.
We report a finding for each requirement on each occasion we check.

Use the [seven findings in EVID-01](#7-requirements-and-observation).
Record whether an unknown finding concerns eligibility or the outcome.

Consider an eligible order due by 5 p.m.
At four, the attendant confirms that the message is still waiting to go out.
The check is pending.
At six, a reliable record that the message is still unsent establishes a violation.
A gap in the message log alone may leave the answer unknown at either hour.
And if two trusted records give incompatible times for the same event, we need to investigate the conflict.
A well-documented breach presents no such conflict.

Keep the finding with the case, the version of the rule used, the evidence, the assumptions and the reason for the finding.
Report the counts separately so readers can see how many cases we could assess and how many we could establish were eligible.
Otherwise a change in record keeping can look like an improvement in compliance.

Practitioners exercise judgment throughout this work.
They choose the boundaries, elicit the rule, decide which records to trust and check that the test asks the intended question.
A tool can help by showing them which orders a cutoff excludes and which records would settle an open question.

The express service also illustrates two uses of the word *variant*.
A *declared variant* is an alternative the organization recognizes and can select within a family of processes.
The shop offers standard and express service.
The customer selects one at purchase.
A package may subsequently need correction under either service.
Taking the correction branch does not change what the customer bought.

An *observed variant* groups runs according to a distinction an analyst chooses to retain.
Let $C(r)$ record the features of a run relevant to the comparison.
Two runs count as alike for that inquiry when $C(r_1)=C(r_2)$.

Consider the activity sequences recorded for the 39 orders on Friday 91.
Group the log by `Order ID`, sort each group by `Work Start`, break ties by the original row position and read down `Activity Name`.
Four distinct sequences occur.
They differ in the number of wash and dry cycles and whether *Fold correction* appears.

| Recorded loads per order | Without correction | With correction | Orders |
|---|---:|---:|---:|
| One | 12 | 1 | 13 |
| Two | 22 | 4 | 26 |
| Total | 34 | 5 | 39 |

If we keep only the first *Wash* and the first *Dry* in each sequence, two sequences remain, one with correction and one without.
Remove *Fold correction* as well and all 39 orders have the same sequence.
Sorting by start time gives us a reproducible list even when two washes overlap.
The position of a wash in that list tells us nothing about whether the other washer was still running.

An analyst investigating rework needs the distinction that disappears in the last comparison.
An analyst investigating express service would need evidence of the customer’s selection even if every order followed exactly the same route.

### Semantic guarantees

Suppose staff set a damaged package aside to await a supervisor’s decision and the map shows no way out of that queue.
The author may have omitted the release procedure.
The team may still be trying to find out who can release the order.
Or the shop may actually have left everyone without authority to do so.
Drawing an arrow back to preparation would give the map a route to completion in all three cases.
In the last case it would conceal a defect in the process.

**What follows from the expression?**
The rules of composition give us conclusions we can check locally.
Suppose we put folding in sequence after either washing arrangement, $A$ or $B$.
If one load is still drying, neither expression permits folding to begin.
We can reach that conclusion without knowing how many dryers the shop owns or how long a cycle takes.
A map that shows folding as available after the first load finishes has lost a requirement of the description.

**What must survive a change of view?**
Suppose a map hides sorting inside receipt.
If the map shows the handoff to cleaning, it must preserve the connection to the loads that leave receipt.
A count alone may be enough to estimate demand for washers.
It cannot tell us whether the right loads reached cleaning.

**Can the work finish?**
Adapt three questions from van der Aalst’s definition of classical soundness for reset workflow nets in [Discovery, Verification and Conformance of Workflows with Cancellation](https://www.vdaalst.com/publications/p471.pdf#page=8) (Definition 5, PDF page 8).

- From every state the work can reach, is there still a way to complete it?
- When the run reaches its end, is there exactly one completion and no outstanding work?
- Can each modelled transition occur in at least one run?

The distinction between possible and inevitable completion matters to the attendant inspecting a package.
After each correction the package might pass its next inspection.
The loop can therefore offer a way out on every attempt and still allow corrections to continue indefinitely.
A shop that wants a supervisor to intervene after the third failure needs to specify that rule.

Leemans, Fahland and van der Aalst describe a translation of four process tree operators into sound workflow nets in [Discovering Block-Structured Process Models From Event Logs](https://www.vdaalst.com/publications/p719.pdf#page=5) (PDF page 5, immediately below Figure 1).
That result applies to the operators and translation they describe.
Using a process boundary to say what repeats gives us a local rule we can check.
It gives us no general guarantee of soundness for a FLO description or of anyone’s ability to complete the work.
For the damaged package, even a map with a route out of the queue leaves us a practical question.
Is anyone on the shift authorized to release it?

**What can we conclude about the shop?**
A well-established early drying start on one applicable order refutes a claim that staff always wait for both washes.
To judge a claim that they *usually* wait, we need to specify which orders count, how often staff must wait for the claim to hold and how we establish that frequency.

Return to the shop that improved its reported turnaround by sending messages as soon as the dryer stopped.
The shorter interval from drop-off to notification may be perfectly accurate.
To find out whether customers could collect their orders sooner, we need to establish when each order was actually ready.
A description that keeps readiness and notification distinct gives the team a way to challenge its own measure of improvement.

## The Syntax of FLO

### Writing down the work

The shortest description we can write for the laundry is a single line.

```yaml
process: fulfil_order
```

Without `steps`, `process: fulfil_order` describes one atom.
A visit counts as one occurrence of fulfilment, however much work it involves.
The empty path $\mathsf{skip}$ counts as no work at all.

We can agree on how to measure lead time while leaving that box closed.

```yaml
process: fulfil_order
name: Fulfil an order
unit_of_analysis: customer_order
start: drop_off
end: message_sent
```

FLO files are plain text written in YAML.
Here `fulfil_order` identifies the process and the optional `name` gives us wording for a map.
The next three fields are optional on any process.
The `unit_of_analysis` gives a local name to the item we follow through a visit.
For WNF-003, `customer_order` denotes that particular order throughout fulfilment.
We can name it before we know any of the inputs or outputs.

The fields `start` and `end` name the start and stop events of a visit.
Either field can introduce an event name directly.
There need be no step called `drop_off` and no record with that label.
If colleagues disagree about what counts as drop-off, we can add the following lines alongside `start` and `end`.

```yaml
events:
  - id: drop_off
    name: Customer joins the drop-off queue
  - id: message_sent
    name: Shop finishes sending the readiness message
```

The declarations give us wording for the map while the identifiers stay the same.
The [Friday records table](white_paper.md#friday-records) connects those events to the readings in each file.
The analyst supplies that correspondence separately, so a team with paper tickets can use the same process description as one with an electronic log.

Ask an attendant what happens in between and we might get a four-step account.
“We receive it, clean it, prepare it for collection and let the customer know.”
Here is the complete file we can take back to the attendant.

```yaml
process: fulfil_order
name: Fulfil an order
unit_of_analysis: customer_order
start: drop_off
end: message_sent
steps:
  - process: receive
  - process: clean
  - process: prepare
  - process: notify
```

The list under `steps` gives the parts in sequence.
There are four steps on the map.
The two boundary events still belong to fulfilment as a whole.
We have yet to say whether receipt includes the customer’s wait in the drop-off queue.

Suppose the attendant confirms that receipt begins when the customer joins the queue and notification ends with the last part of the message.
We can replace just the list of steps.

```yaml
steps:
  - process: receive
    start: drop_off
  - process: clean
  - process: prepare
  - process: notify
    end: message_sent
```

The two occurrences of `start: drop_off` identify one event shared by fulfilment and receipt.
An immediate step shares its enclosing process’s start event by using the same name in `start`.
The same rule applies to `end`.
Leaving the inner name out makes no claim of coincidence.
At each level we can carry the same boundary one step further into the work.
Names in unrelated processes are local, and another order has its own arrival even though we use the name `drop_off` again.

A shared boundary identifies one occurrence.
For example, when an order needs three inspections, each visit to the inspection step has its own start.
We put the start and stop events of the whole inspection procedure on the process enclosing the repeated work.
An event name inside a separate definition stays local to that definition.
Calling a procedure twice gives us two visits, each with its own events.

The word `process` does the same job at both levels.
We have supplied the steps of `fulfil_order` and left each of its parts a black box.
To open one, we give it steps of its own.

### Identifying the document

A team keeping several versions of a map can add a `document` header.
Here is how the file might begin.

```yaml
document:
  title: Wash n’ Fold order fulfilment
  author: Wash n’ Fold improvement team
  version: "1.0"
  date: "2026-12-28"
  status: current
  documentation:
    - title: Friday case instructions
      uri: ../washnfold_control.md
process: fulfil_order
name: Fulfil an order
unit_of_analysis: customer_order
start: drop_off
end: message_sent
```

If present, the header appears once, alongside `process` in the first YAML document in the file.
Every field in it is optional.
The `version` and `date` identify the document revision.
They tell us neither which compiler to use nor when a rule took effect.
Each entry in `documentation` gives readers a title and a link.
Following a link is up to the reader.
We use `ref` to include work defined elsewhere in the file.

The `status` records where the document stands.
Use `draft` while preparing a revision and `proposed` when putting it forward for consideration.
An `accepted` revision has been approved for adoption, a `current` one is in use and a `retired` one has been withdrawn.
Omitting `status` leaves that question open.
A current map can be inaccurate and an accepted change may still be months away.
The header leaves the meaning of the work and its requirements unchanged.

### Opening a process

“What do you do to prepare an order?”

“We fold and package the clothes, then we check the package.
If there’s something wrong we put it right.”

We can replace the single line for `prepare` with the following entry.
When replacing a list entry, align the first dash of the excerpt with the dash of the original entry.

```yaml
- process: prepare
  name: Prepare the order for collection
  steps:
    - process: fold_package
    - decision: check
      name: Check the package
      outcomes:
        acceptable: []
        defective:
          - process: correct
```

Indentation tells us which work belongs to which process.
The inspection belongs to preparation.
Here `decision: check` combines the inspection and the choice determined by its result.
Each visit gives us one check with one outcome.
We can count visits to the check in a described route without assigning it a duration.
Counting actual inspections on Friday would require evidence of those visits.
Correction belongs only to the defective outcome of the inspection.
The empty list `[]` represents $\mathsf{skip}$ here.
An acceptable package needs no further work on that path.
On the defective path we know there is work to do, even though we have yet to describe what `correct` involves.

Where does the order go after correction?
Read back up to the end of `prepare` and take the next step in the enclosing sequence.
That gives us `notify`.
An acceptable package reaches the same place by the shorter route.
Neither route needs to name its destination.

We can still refer to the whole of `prepare`.
Its `name` gives us wording for the map, which we can change without disturbing references to its identifier.
On a map of the whole order we can show preparation once.
On a more detailed map we can show how the two paths through it differ.
In either view we have the same work to account for.

### Definitions, uses and results

As the description grows, we may want to read the four steps of fulfilment together again.
We can replace the expanded entry with `- ref: prepare` and move the definition of `prepare` into a separate YAML document in the same file.
A line containing `---` separates the documents.
The first document describes the process under investigation.
The others supply definitions we can use by identifier.

Suppose the manager also wants to know how often an order required correction.
We can expose that distinction at the order level.
Here is the entire file with the two results named.

```yaml
process: fulfil_order
name: Fulfil an order
unit_of_analysis: customer_order
start: drop_off
end: message_sent
steps:
  - process: receive
    start: drop_off
  - process: clean
  - ref: prepare
    outcomes:
      acceptable: []
      corrected: []
  - process: notify
    end: message_sent
---
process: prepare
name: Prepare the order for collection
steps:
  - process: fold_package
  - decision: check
    name: Check the package
    outcomes:
      acceptable: {return: acceptable}
      defective:
        - process: correct
          next: {return: corrected}
```

The distinction between `defective` and `corrected` matters.
A package waiting for correction is already defective.
Only when `correct` finishes does `prepare` report `corrected`.

Read `return` as the result the enclosing process receives.
The `outcomes` at the use of `prepare` say what to do with each result.
Here both lists are empty because either result lets the order proceed to notification.
If the shop later requires a supervisor to review corrected orders, we know exactly where to put that additional step.
The preparation procedure itself can stay as it is.
Even where both results lead straight to notification, the distinction must survive a change of view.
A list of destinations alone would lose it.

Under [RESULT-01](#control-transfers-and-scope), replacing the call and its mapping with `- ref: prepare` still preserves both labels.
The shorter form also sends any future ordinary result to notification.
The explicit mapping instead requires review if the procedure gains a third result.
If the team knows that damaged packages enter a queue but has yet to establish how they leave, it can account for that result with an explicit unknown continuation under CONT-01.

A definition can have several uses.
Suppose we define a process called `inspect` and use it at receipt and again before release.
We can write `- {ref: inspect, id: incoming}` at receipt and `- {ref: inspect, id: outgoing}` before release.
An observed failure then belongs to a particular visit to one of those uses.
The two uses can call for different responses to the same finding.

### Returning to work

“After you correct the package, does anyone check it again?”

Suppose the attendant answers, “Yes, every time.
We only fold it once, though.”

Those two sentences tell us where to draw a process boundary.
In the order-level account above, replace the entire `ref: prepare` entry, including its outcomes, with `- ref: prepare`.
Here is the revised definition for the second document.

```yaml
process: prepare
name: Prepare the order for collection
steps:
  - process: fold_package
  - process: check_package
    steps:
      - decision: check
        name: Check the package
        outcomes:
          acceptable: []
          defective:
            - process: correct
              next:
                repeat: true
                rework: {}
```

Read `next` as “when this step finishes.”
Here `repeat: true` says to begin another pass through `check_package`.
To find what repeats, read back up the indentation to the nearest `process` whose `steps` contain this instruction.
The decision and its alternatives belong to that process.
The step `correct` has finished and `fold_package` lies outside the boundary.
A route can call for another pass or `return` a result to the caller, never both.

This is $\operatorname{loop}(P)$ from the process algebra.
The body $P$ consists of the check and the response to its finding.
An acceptable package reaches the end of `check_package` and preparation finishes.
A defective package goes through correction and back to inspection as many times as necessary.
The map can show an arrow from correction to inspection because the description tells us where the next pass begins.
FLO supplies no instruction to jump to an arbitrary step by name.

The two lines under `next` answer different questions.
`repeat` tells us what happens next.
`rework` marks the route as corrective.
Here a defect made another pass necessary.
A planned second rinse repeats work even when the first rinse went perfectly well.
Conversely, the shop in our earlier account corrected defective packages and sent them straight to the notification queue.
That shop did rework without repeating the inspection.

The revision changes the information available to the manager.
The earlier definition reported `corrected` as soon as correction finished.
Now the package still has to pass inspection, and the revised definition reports no distinction between first-time acceptance and eventual acceptance.
To count orders that needed correction we would need to retain that distinction or have adequate records of visits to `correct`.

### Does a corrected request go back in the queue?

A coordinator tells us, “If any details are missing, we fill them in and send the request back to intake.”

Where does the request go when it comes back?
Two examples in our corpus give different answers.
We have simplified the [first account](../examples/reference/sppm_feature_showcase.flo) and the [second](../examples/reference/sppm_long_label_stress.flo) to isolate the position of the intake queue.
We leave the details of correction, including any separate wait for someone to do it, inside `correct_details`.

In the first office a corrected request goes straight back to intake.

```yaml
process: handle_request
steps:
  - queue: intake_queue
  - process: complete_intake
    steps:
      - process: intake
      - decision: check_details
        outcomes:
          complete: []
          incomplete:
            - process: correct_details
              next: {repeat: true, rework: {}}
  - process: provide_service
```

In the second office a corrected request joins the intake queue again.

```yaml
process: handle_request
steps:
  - process: complete_intake
    steps:
      - queue: intake_queue
      - process: intake
      - decision: check_details
        outcomes:
          complete: []
          incomplete:
            - process: correct_details
              next: {repeat: true, rework: {}}
  - process: provide_service
```

Follow a request that needs two corrections before the details are complete.

| What we count | Directly to intake | Back through the queue |
|---|---:|---:|
| Requests | 1 | 1 |
| Entries to the intake queue | 1 | 3 |
| Visits to intake | 3 | 3 |
| Corrections | 2 | 2 |
| Visits to service | 1 | 1 |

Moving one line changes how many times the request joins the queue.
It also changes what we measure if we time `complete_intake`.
Suppose each office starts timing at the first step of `complete_intake`.
In the first office that means the start of intake, after the initial queue.
In the second it means the first entry to the queue.
Comparing the two averages without checking those boundaries could make one office look faster simply because it started the clock later.

We can now ask the coordinator where a corrected request waits and whether it keeps its place.
Even three entries to the queue tell us nothing about priority or how long the customer waited.
Going straight back to intake still leaves room for delay.

### When do we fold the clothes again?

Sometimes the finding itself calls for another pass.
Suppose a shop checks a package again if the inspection is inconclusive, but folds and packages the clothes again if it finds a defect.
Here is the whole account of preparation.

```yaml
process: prepare
steps:
  - process: fold_package
  - ref: inspect_package
    outcomes:
      acceptable: []
      defective: {repeat: true, rework: {}}
---
process: inspect_package
steps:
  - decision: check
    outcomes:
      inconclusive: {repeat: true}
      acceptable: {return: acceptable}
      defective: {return: defective}
```

A `decision` selects an outcome from the finding made there.
A `ref` selects one from the result returned by the procedure.
Read the response in the process where the `outcomes` appear.
An empty list lets us continue immediately.
A list of steps describes work to do first.
Use `return` to report a result to that process’s caller and `repeat` to start a fresh pass through that process.
A `rework` annotation identifies corrective work and adds no further transfer of control.
We can put `repeat: true` directly on an outcome when there is no intervening step to describe.

An inconclusive inspection begins another pass through `inspect_package`.
A finding of `defective` completes `inspect_package` and reports that result to `prepare`.
The response written at the `ref` belongs to `prepare`, so this time the next pass begins with `fold_package`.

Follow the findings *inconclusive*, *defective*, *acceptable* in that order.
The attendant folds and packages twice and inspects three times.
The inspection procedure can be used elsewhere by someone who responds to a defect differently.

### Working in parallel

For the two loads of WNF-003, arrangement $A$ gives each load its own sequence.

```yaml
- process: clean
  steps:
    - parallel: clean_loads
      branches:
        - steps:
            - process: wash_1
            - process: dry_1
        - steps:
            - process: wash_2
            - process: dry_2
      join: {id: loads_reunited}
```

Read down either branch to follow a load.
Writing the first branch above the second gives it no priority.
The `join` marks the point where both branches of this `parallel` have finished and the order can proceed to preparation once.
Its identifier, `loads_reunited`, gives us a name for that point on the map.
If an attendant has to wheel two carts to the folding bench, we still have to describe that work separately.
To repeat work on one branch, put the work that can repeat inside a `process` on that branch.
A `repeat` that would restart `clean` from inside an unfinished branch is invalid.
We have used `1` and `2` in the names to help the reader follow the loads.
Those names alone cannot establish which garments a machine handled.

### Naming inputs and outputs

Where did the two loads come from?
To answer that question, go back to the first line of our description and try a different way of developing it.

A team drawing a SIPOC identifies the suppliers, inputs, process, outputs and customers.
At Wash n’ Fold the customer supplies the garments and tells the attendant what service they want.
By the end of the work we are studying, the shop has a package for collection and has sent the customer a message.
We can write down the middle three parts of that SIPOC before we know a single step.

```yaml
process: fulfil_order
inputs: [garments, service_request]
outputs: [package, readiness_message]
```

We can ask the same questions about each part of fulfilment.
Here is the attendant’s account of the handoffs.

```yaml
process: fulfil_order
inputs: [garments, service_request]
outputs: [package, readiness_message]
steps:
  - process: receive
    inputs: [garments, service_request]
    outputs: [ticket, loads]
  - process: clean
    inputs: [loads]
    outputs: [loads]
  - process: prepare
    inputs: [loads, ticket]
    outputs: [package]
  - process: notify
    inputs: [package, ticket]
    outputs: [readiness_message]
```

Read down the occurrences of `ticket`.
Receipt supplies the ticket, preparation consults it and notification uses it again.
Now follow `loads`.
Cleaning takes in the loads that receipt supplied and passes those same loads on to preparation.
The sequence tells us that cleaning must wait for receipt to finish.
The shared name tells us which loads to clean.
Neither the ticket nor the loads need appear on the customer’s view of the whole process.

We can now replace the entry for `receive`.

```yaml
- process: receive
  inputs: [garments, service_request]
  outputs: [ticket, loads]
  steps:
    - process: issue_ticket
      inputs: [service_request]
      outputs: [ticket]
    - process: sort_and_tag
      inputs: [garments, ticket]
      outputs: [loads]
```

Sorting establishes which garments travel together as a load.
In the expanded account we can follow `loads` from `sort_and_tag` out through `receive`.
At the order level we can still read the handoff to `clean` exactly as before.
A map that shows both boundaries should still count the handoff from sorting to cleaning only once.

An author can introduce a name directly in `inputs` or `outputs`.
A name introduced by `unit_of_analysis` is available in the same process.
Listing that item as an input or output adds a fact about its role in the work.
For example, `inputs: [customer_order]` on `notify` lets us follow the order into notification.
Opening `notify` gives us that binding inside it.
To follow the same order into a separately defined procedure, expose it as an input there and bind it at the use.

Within a pass through a process, the same item name on its immediate steps refers to the same thing or collection.
Two steps can consult the same ticket without either supplying it to the other.
We follow a handoff when a step makes an item available and a subsequent step takes that item as an input.

When we open a step, its unit of analysis, inputs and outputs keep their meaning throughout the visit, including any repeated passes.
Names introduced inside the step stay local to the pass unless we expose them at its boundary.
For example, two processes can each have a private `slip` without making any claim about whether they use the same piece of paper.

These lists can be partial.
If we first learn that cleaning takes in loads, we can write `inputs: [loads]` and leave their source open.
Adding an output of the same name to receipt makes a claim we can check.
For a second order the name picks out that order’s loads afresh.

### Using the same procedure on different items

A manufacturer inspects a component on receipt and the finished assembly before shipment.
The procedure is the same.
How do we tell the inspector what to examine and the quality manager which report to consult?

```yaml
process: manufacture
inputs: [component]
outputs: [assembly, incoming_report, outgoing_report]
steps:
  - ref: inspect
    id: incoming
    bindings:
      item: component
      report: incoming_report
  - process: assemble
    inputs: [component]
    outputs: [assembly]
  - ref: inspect
    id: outgoing
    bindings:
      item: assembly
      report: outgoing_report
---
process: inspect
inputs: [item]
outputs: [report]
steps:
  - process: examine
    inputs: [item]
    outputs: [findings]
  - process: write_report
    inputs: [findings]
    outputs: [report]
```

Read `item: component` as “where the procedure says `item`, we mean the component.”
On the second use `item` denotes the assembly.
The `id` tells us which use of the procedure we are looking at.
The `bindings` tell us which things cross its boundary.
The findings of each examination stay inside that use of `inspect`.

The name on the left of each binding must be an input or output of the definition.
The name on the right belongs to the caller and can be introduced at this use.
For every public input or output we leave out of `bindings`, FLO uses the same name in the caller.
If we had left out both bindings for `report`, we would have referred to the same report twice and left the sources of `incoming_report` and `outgoing_report` unexplained.
Giving the two uses different `id` values would still distinguish the inspections.

Often the shared name is exactly what we want.
If we extract `clean` into a definition with `loads` as both input and output, `- ref: clean` still takes in and passes on `loads`.
One binding for `loads` would apply in both directions.

This gives us a useful distinction when checking a file.
An incoming component whose supplier we have yet to identify leaves us a question for the manufacturer.
A binding for `findings` at either use of `inspect` is an error.
The procedure exposes no such input or output.
To pass the findings to the next step, the author must first make them available at the boundary.

### Describing work for each member of a collection

Writing out the branches lets us follow the two loads of WNF-003.
An attendant describing the shop’s practice can say something simpler.
“We wash and dry each load.
When they’re all dry, the order goes to preparation.”

Suppose we have yet to ask whether drying one load must wait for the last wash.
Here is what we can write in place of `clean` in the account of the handoffs.

```yaml
- process: clean
  inputs: [loads]
  outputs: [loads]
  steps:
    - for_each: loads
      as: load
      steps:
        - process: wash
          inputs: [load]
          outputs: [load]
        - process: dry
          inputs: [load]
          outputs: [load]
```

Read `for_each: loads` as “for each of the loads we received for cleaning.”
This use establishes that `loads` is a collection.
The line `as: load` binds `load` to the current member for one visit to the body.
Both `wash` and `dry` use that binding.
The next visit has its own binding, even if the two visits overlap.
We can omit `as` when we have no need to refer to the member by name.
Omitting it introduces no name.
FLO never guesses one from the spelling of the collection.

For order $o$, `loads` here denotes $L(o)$ in the process algebra.
The name gives us a way to refer to the collection before we know how many loads a customer will bring.
To investigate a particular order we still have to establish its membership.
If the dryer log omits a load, the roster established at sorting still includes it.
When every load has finished, the order can proceed to `prepare` once.
The output `loads` of `clean` refers to the collection we already identified at sorting.
Any physical work of gathering the loads still has to be accounted for.

If a damp load needs another turn in the dryer, we can put drying and a check for dampness in a process inside `for_each`.
Repeating that process keeps the current `load` and leaves its wash and the other loads alone.
A `repeat` inside the iteration must have an enclosing process within the member’s steps.

We left out `mode` because we have yet to learn whether one load can enter a dryer while another is washing.
The default is `unknown`.
We can write `mode: unknown` explicitly to flag the question for the next workshop.
Neither spelling tells us that staff may choose the order or that the loads must take turns.
A view that turns this gap into a parallel split has supplied an answer the attendant never gave.

Suppose we learn that each load can proceed to drying as soon as its own wash finishes and a dryer is available.
We can express arrangement $A$ by adding `mode: parallel` alongside `as: load`.

For the two loads of WNF-003 this gives the same ordering of work and the same reunion as the two explicit branches.
The same entry also covers an order with one load or three.
The collection supplies the arms and the iteration supplies their reunion.
The shop could still have a rule about which load gets the next free dryer.

If the shop waits for the last wash before starting any drying, we need two iterations over the same loads.
Here is arrangement $B$ with the member named in each pass.

```yaml
- process: clean
  inputs: [loads]
  outputs: [loads]
  steps:
    - for_each: loads
      as: load
      mode: parallel
      steps:
        - process: wash
          inputs: [load]
          outputs: [load]
    - for_each: loads
      as: load
      mode: parallel
      steps:
        - process: dry
          inputs: [load]
          outputs: [load]
```

Both iterations use the same `loads` established at sorting.
Each `as: load` names the current member within its own pass.
Drying L2 concerns the same load as washing L2 even if the attendants wash it second and dry it first.
The last wash must finish before the first drying cycle begins.
On a map of this arrangement a reader should be able to see the reunion between washing and drying even when the number of loads varies from order to order.

### Saying more about the items

Suppose the manager wants a map showing where staff carry laundry.
A ticket and a load both pass between steps.
Only one of them belongs on this map.
We can add the following declarations alongside `steps` in `fulfil_order`.

```yaml
items:
  - {id: ticket, name: Order ticket, kind: information}
  - {id: loads, name: Sorted loads, collection_of: laundry_load}
  - {id: laundry_load, name: Laundry load, kind: material}
```

Here `laundry_load` describes a kind of thing, `loads` names a collection of those things for this order and `load` names one of them during an iteration.
The declaration tells us what the members are.
Sorting determines which ones they are.
Two collections of `laundry_load` need have no members in common.

We can declare just the items we need to describe in more detail.
Leaving `service_request` out of `items` leaves its handoff intact.
Where a declaration and a use both say something about an item, they must agree.
For example, if a procedure declares `item` to be material and its caller binds `item` to a ticket declared as information, the tool should show both declarations and the binding that brought them together.
Even without the declaration of `loads`, its use in `for_each` identifies it as a collection.

### Collecting the outputs of individual visits

An accounts clerk has a batch of shipments to invoice.
Here is a first account of the work.

```yaml
- for_each: shipments
  steps:
    - process: invoice_shipment
```

We already know that the clerk deals with each shipment.
Now a colleague asks which invoices to reconcile at the end of the batch.
To answer that question we name the shipment, the invoice covering it and the collection the colleague receives.

```yaml
process: invoice_batch
inputs: [shipments]
outputs: [invoices]
steps:
  - for_each: shipments
    as: shipment
    steps:
      - process: invoice_shipment
        inputs: [shipment]
        outputs: [invoice]
    collect:
      invoice: invoices
  - process: reconcile
    inputs: [invoices]
```

The line `as: shipment` identifies the input to `invoice_shipment` as the current member.
Without `as`, writing `inputs: [shipment]` would introduce an item name without establishing that connection.
Read `invoice: invoices` under `collect` as “include this invoice in the batch.”
The name on the left identifies an output visible in the body of `for_each`, using the caller’s name wherever a `ref` renames it.
The name on the right identifies a collection in the enclosing process.
Without that line, the two names alone would tell us nothing about which invoices belong to the batch.

For each shipment, `invoice_shipment` makes an invoice available.
The clerk can point to the same invoice for two shipments, as in the example of S1 and S2.
We keep both associations and include that invoice once in `invoices`.
Collected membership is by item identity.
Two different invoices for the same amount are two members.
If the records give us only the amounts, the number of distinct invoices may remain open.
If the office needs a separate invoice for every shipment, we would have to say so.

The position of `reconcile` tells us that reconciliation waits for the entire batch.
To check each invoice as part of handling its shipment, we could put a check inside the iteration after `invoice_shipment`.
That change would give us one check per shipment.
With a consolidated invoice we might check the same document twice.

### When only some visits produce an output

A maintenance supervisor wants an inspection report for every machine and a maintenance request for every machine that fails.
Suppose the supervisor adopts the following description as the standard for one round of inspections.

```yaml
process: inspect_equipment
inputs: [machines]
outputs: [reports, maintenance_requests]
steps:
  - for_each: machines
    as: machine
    steps:
      - ref: inspect
        bindings:
          item: machine
      - decision: assess
        inputs: [report]
        outcomes:
          acceptable: []
          defective:
            - process: issue_request
              inputs: [machine, report]
              outputs: [request]
    collect:
      report: reports
      request: maintenance_requests
---
process: inspect
inputs: [item]
outputs: [report]
```

We have left the inspection procedure a black box.
The binding identifies the machine to inspect.
The output `report` keeps its name at the `ref`.
Each member visit has its own binding for `report`, so the assessment concerns the report for that machine.

Follow a machine that passes.
Its report goes into `reports` and the empty alternative calls for nothing further.
A machine that fails contributes a report and a request.
The choice already tells us when to expect a request, so we write that rule only once.

The distinction matters when we review the records.
If all twelve machines pass, the completed round supplies an empty collection of maintenance requests.
If a machine failed and we cannot find its request, we need to establish whether anyone issued one.
A confirmed omission violates the standard.
A gap in the records leaves the question open.

Each entry under `collect` names an individual output that at least one route through the body makes available.
Writing `requests` on the left here would be an error.
The only output of `issue_request` is `request`.
If a process repeats internally, we collect the output it exposes on completion.
A private worksheet from an earlier pass stays inside that process.
Yellow Belt limits each entry to one item per contributing member visit.
Combining collections of collections and reconstructing outputs from the history of individual attempts lie outside that rule.

### Order and authority

A reviewer receives a batch of `documents` and finishes one document before picking up another.
We can record that much without knowing who sets the priority.

```yaml
- for_each: documents
  mode: sequential
  steps:
    - process: review
```

If the reviewer works in order of receipt, we can put `order: receipt` alongside `mode`.
The value `order: any` makes a stronger claim than leaving the field out.
It reports that the reviewer has discretion to choose any remaining document.
Seeing the reviewer take the newest document first would tell us which one they chose.
We would still need to ask whether they were entitled to do so.

Now suppose the office requires review in receipt order.
All we have established about actual practice is that the reviewer handles one document at a time.
Here is how we can record both facts.

```yaml
- for_each: documents
  mode: sequential
  requirements:
    - id: oldest_first
      selection_order: receipt
  steps:
    - process: review
```

Under `requirements`, `selection_order: receipt` gives us a rule against which to check the selection.
A reviewer who takes the newest of three waiting documents first can be working one at a time and still violate `oldest_first`.
The stage leaves actual priority open.
The test supplies a standard for reviewing observed selections.

We attach a requirement to the work it governs.
A requirement on a definition travels with every use of that definition.
One attached to a particular `ref` applies only there.
Where both apply, the work must meet both.
For example, a rule on `item` in `inspect` concerns the component at receipt and the assembly at shipment.
Adding a rule at shipment leaves the original rule in force.
If the rules conflict, the author needs to see which two requirements are at odds and where they came together.

### Adding detail where it matters

We can investigate the delay between preparation and sending a message without settling the shop’s washing arrangements.
An attendant tells us that completed packages wait for the next batch of messages.
Returning to the four-step account at the start of this section, we can open `notify` to show where that wait occurs.

```yaml
- process: notify
  start: notification_queue_entry
  end: message_sent
  steps:
    - queue: notification_queue
      name: Await the next notification batch
    - process: stage
      name: Stage the order for collection
    - process: send
      name: Send the readiness message
      start: sending_begins
      end: message_sent
```

Here the team defines the start of notification as entry to the batch queue.
It identifies `sending_begins` with the start of work on the message.
At the other end, `message_sent` is the stop event of `send`, `notify` and `fulfil_order`.

A `queue` identifies work awaiting release or service.
For a deliberate hold, such as leaving a garment to soak for ten minutes, we use `wait`.
Both contribute to lead time.
Sending messages more frequently might shorten the queue.
Shortening a soak would change the cleaning procedure.
A deliberate hold has a duration of its own.
We need to know what happens to the garment during that interval before classifying the time.

### Timing the work

On the first attempt to fold and package WNF-003, the order reached the queue at minute 109.1.
The attendant began setup at 129.1, began folding at 129.6 and finished packaging at 142.5.
The four readings identify three intervals for one pass through the activity.

| Measure | Boundaries in the activity log | Operating minutes |
|---|---|---:|
| Wait time (W/T) | `Queue Entry` to `Setup Start` | 20.0 |
| Setup time (S/T) | `Setup Start` to `Work Start` | 0.5 |
| Processing time (P/T) | `Work Start` to `Work End` | 12.9 |

When there is no setup, wait time ends at the start of work and S/T is zero.
A missing setup record alone leaves S/T unknown.
Processing time includes active machine work even when the attendant can leave the machine.
Here W/T, S/T and P/T account for all $142.5-109.1=33.4$ minutes of this visit.

Now look down the `Work End` column for *Fold and package*, in order of completion across the shop.
The preceding attempt, for WNF-001, finished at 131.4.
Only $142.5-131.4=11.1$ minutes separated the two completions.
That interval is an observation of *cycle time* (C/T) for first attempts at this activity.
How could the shop finish another package in 11.1 minutes when the work on it took 12.9?
Folding WNF-003 had already begun when the other package was finished.

Setup and *changeover* (C/O) also answer different questions.
To call the half minute of preparation a changeover we would need evidence of a switch between products, services, batch types or operating modes.
The record gives us the length of the setup and leaves the reason for it open.

The same wait can appear in a log and on a map.
For WNF-003 we find `notification_queue_entry` in `Queue Entry` on the *Stage for collection* row at 153.0.
In this log, `Setup Start` on the staging row records when staff take up the order.
For WNF-003 that reading is 173.7 operating minutes.
Setup took zero minutes, so `Work Start` is also 173.7.
This mapping is specific to the Friday log.
Other logs need their own event correspondence.
The 20.7 minutes of W/T on that row are the time in `notification_queue`.
Drawing the queue separately adds no minutes to the order.

Suppose the team wants to check a twenty-minute limit on that wait.
We can replace the queue entry in `notify` with the following.

```yaml
- queue: notification_queue
  name: Await the next notification batch
  requirements:
    - id: staging_wait_limit
      wait_time:
        clock: operating
        maximum: {value: 20, unit: min}
```

WNF-003 would miss that limit by 0.7 minutes.
The `wait_time` test uses the same W/T boundaries as the observation, from 153.0 to 173.7 on the operating clock.
The time they spend staging it belongs to the next step.

We can also add what we know about a step without opening it.
Here is the entry for `fold_package` with the attendant’s role and two measurements from the simulated Friday.

```yaml
- process: fold_package
  name: Fold and package the order
  performed_by: [attendant]
  processing_time:
    basis: simulated
    clock: operating
    observation_count: 39
    observation_unit: customer_order
    cohort: Friday 91
    results:
      mean: {value: 16.2, unit: min}
  setup_time:
    basis: simulated
    clock: operating
    observation_count: 39
    observation_unit: customer_order
    cohort: Friday 91
    results:
      mean: {value: 0.5, unit: min}
```

Read `processing_time` as P/T and `setup_time` as S/T.
The `clock` tells us which minutes count.
Here the `observation_unit` is one order and `unit: min` tells us how to read the result.
We could time washing per load without changing the unit of analysis for fulfilment.

For readers bringing forward [earlier FLO files](user_guide.md#book-aligned-contract), two names need particular care.
In the 0.5 language, `cycle_time` held P/T and `changeover_time` held S/T.
Migration carries those observations into `processing_time` and `setup_time` respectively.
Yellow Belt reserves the old names for their distinct meanings in the book.
It makes no inference about completion pace or a change of product from the old fields.

For Friday 91, take the processing time in `P/T (min)` from each *Fold and package* row.
The 39 first attempts total 630.8 minutes, giving a mean of 16.2 minutes rounded to one decimal place.
The setup intervals total 19.5 minutes, or 0.5 minutes per order.
The five orders that needed correction contribute their first attempts to that mean.
We count corrections separately using the five *Fold correction* rows.
The mean gives us no separate time for folding, no allowance for correction and no deadline an attendant must meet.

Suppose the team now wants to see folding and packaging separately.
We can add the following lines to the same entry, aligning `steps` with `processing_time`.

```yaml
  steps:
    - process: fold
    - process: package
```

The measurement stays on `fold_package`.
We can still recover the mean time for the whole attempt.
Both component times remain unknown.
If the team later times the parts, an analysis of the same work must avoid counting their durations again on top of the whole.
A renderer can display both means as soon as the team supplies them.
An analysis of order lead time still needs the order’s start and stop events or an account of the intervals between them.
The Friday summary uses a particular convention for overlapping loads.
When one washer is running and the attendant is setting up another, that convention allocates the overlap to setup until the last load starts.
An inquiry into machine use would retain each washer’s own working interval.

We can also name the people and equipment involved under `resources` and the places where work happens under `locations`.
On a step, `performed_by` identifies who does the work, `uses` identifies equipment and `location` places the work.
The [bakery example](white_paper.md#c5) shows how to add these facts to an account of a single batch.

### Describing a requirement

“Who checks the package?”

“Usually the attendant.
The supervisor is supposed to do it.”

Before we write down the attendant’s answer we need to know which orders they mean.
Suppose we have established that on the night shift the attendant does the check and the rule calls for a supervisor.
Here is the entry for that check in our account of the night shift.

```yaml
- decision: check
  performed_by: [attendant]
  requirements:
    - id: authorized_inspector
      performed_by: [supervisor]
  outcomes:
    acceptable: []
    defective:
      - process: correct
```

Both statements can be true.
To establish a violation on a particular order we would still have to check who did the inspection and whether that person was acting as a supervisor.
A tool that silently replaced the attendant with the supervisor would lose the very thing we wanted to investigate.

We can start with a black box for a requirement too.
Here is what we might first learn about turnaround.

```yaml
process: fulfil_order
requirements:
  - id: same_day_promise
    name: Same-day service
    description: Customers who come in by nine get a message by five.
```

The `id` lets us keep track of the same rule as we learn more.
We can add a `name` for the map and a `description` in the words of the people who know the work.
A reviewer can assess a rule written in prose.
An automated check that has no test for it should report *not evaluated*.

Does a customer who joins the queue at 8:58 and gets a ticket at 9:04 qualify?
Is it enough to start sending the message at 4:59?
The [Friday case instructions](../scripts/experiments/washnfold/washnfold_control.md) settle both questions.
Arrival counts and the message must be complete.
Here is the same rule with those answers in place, alongside an illustrative rule about readiness.

```yaml
process: fulfil_order
name: Fulfil an order
unit_of_analysis: customer_order
start: drop_off
end: message_sent
inputs: [garments, service_request]
outputs: [package, readiness_message]
items:
  - id: customer_order
    name: Customer order
    properties:
      service:
        domain: category
        values: [standard, express]
        description: Service purchased for this order at drop-off.
      ready:
        domain: boolean
        description: >
          All garments are accounted for, the package is
          acceptable and the customer can collect it.
requirements:
  - id: same_day_promise
    name: Same-day service
    description: Customers who come in by nine get a message by five.
    when:
      start:
        clock: local
        at_or_before: "09:00"
    deadline:
      clock: local
      day: same_day
      by: "17:00"
  - id: ready_at_notification
    at_end:
      customer_order.ready: true
```

We now know what evidence to seek for both rules without knowing a single step inside fulfilment.

### Which orders count?

Read `when` as the applicability question $A_D(r)$.
Here we compare the time of `drop_off` with nine in the morning.
A customer who joins the queue at exactly nine qualifies.
For a qualifying order the `deadline` gives us the second question $B_D(H(r))$.
Did `message_sent` occur by five that afternoon, including five exactly?
Both `local` readings use the shop’s time zone.
The day for `same_day` is the local date of the visit’s start.
The [Friday clock mapping](#7-requirements-and-observation) converts those two cutoffs to operating minutes 120 and 600.
A customer arriving at 9:01 still goes through fulfilment.
The finding for this promise is *not applicable*.
If we lack the arrival time and have no other evidence of eligibility, it is *unknown*.

Omit `when` and the rule applies to every visit in its scope.
That is what we did for `ready_at_notification`.
The difference between the two questions matters here.
Putting readiness under `when` would exclude the very orders we want to catch.
Under `at_end` a package known to be unready when the message finishes establishes a violation.
Neither finding changes which step comes next.

Compare the hypothetical offer of express service within four operating hours.
We can add this entry to the same `requirements` list.

```yaml
- id: express_promise
  when: {customer_order.service: express}
  lead_time:
    clock: operating
    maximum: {value: 240, unit: min}
```

Here `customer_order.service` means the service purchased for this order.
We can establish it from the ticket even if staff put the clothes in the wrong queue.
The clock still starts at drop-off, however long it takes to issue the ticket.
With `clock: operating` we count only the intervals in the operating schedule.
The analyst supplies the relevant calendar when working from ordinary timestamps.
With `clock: elapsed` we would count the whole interval, including any closure.
A rule with a local deadline still needs the date and local time or evidence locating the event relative to that cutoff.
The maximum applies to each eligible order.
An average below 240 minutes could conceal several late messages.

For WNF-003 we can now read off three findings from the same records.

| Rule | Finding | Why |
|---|---|---|
| `same_day_promise` | Satisfied | Arrival at minute 12.1 qualified the order and notification finished at 178.4, well before minute 600. |
| `ready_at_notification` | Unknown | The message record gives us a time to check. It leaves the condition of the package open. |
| `express_promise` | Unknown | The 166.3 operating minutes fall within the limit. Friday’s records tell us nothing about the purchase of express service. |

The two open questions lead us to different people.
We might ask the attendant who staged the package about readiness and the person who sold the service about the ticket.

### Where do we check?

Suppose the manager says the order must already be ready when the attendant begins sending the message.
We can open fulfilment by adding `steps` alongside `requirements` and put that additional test on `send`.

```yaml
steps:
  - process: receive
    start: drop_off
    inputs: [garments, service_request]
    outputs: [ticket, loads]
  - process: clean
    inputs: [loads]
    outputs: [loads]
  - process: prepare
    inputs: [loads, ticket]
    outputs: [package]
  - process: notify
    start: notification_queue_entry
    end: message_sent
    inputs: [customer_order, package, ticket]
    outputs: [readiness_message]
    steps:
      - queue: notification_queue
      - process: stage
      - process: send
        start: sending_begins
        end: message_sent
        inputs: [customer_order, ticket]
        outputs: [readiness_message]
        requirements:
          - id: ready_before_send
            at_start:
              customer_order.ready: true
```

Follow `customer_order` from `unit_of_analysis` through the inputs of `notify` and `send`.
Each test concerns the same customer order.
The point in time comes from the work carrying the rule.
For WNF-003, `at_start` on `send` asks about `sending_begins`, the `Work Start` reading of 177.2 on *Send readiness notification*.
Putting it on `notify` would ask about entry to the queue at 153.0, before staging.
The original `at_end` on fulfilment still asks about minute 178.4.
An order that became ready halfway through sending could pass the original test and fail the new one.
A rule about the instant a message leaves the shop would require us to identify that event within the interval.

The first component of `customer_order.ready` identifies the item and the second selects its Boolean property.
The [property rule](#item-declarations-and-property-paths) defines this two-part expression.
The entry under `properties` gives the team an operational definition.
A person can apply it, record a finding and identify the order, the event, the observer and the grounds for the finding.
Where the analyst can match that observation to the test, a checker can compare the recorded Boolean with `true`.
A reliable finding of `false` establishes a breach.
The words of the definition and the completion of `stage` alone supply no observation of readiness.

If the check awaits a person’s judgment, report *not evaluated*.
If that person reviews the evidence and cannot establish readiness at the specified instant, report *unknown*.
A tool can help by showing the reviewer the order, the two times and the records behind them.

### What Yellow Belt can check

The Yellow Belt design gives authors a small set of ways to refine a named requirement.
Each structured entry identifies one test so that we can report its result separately.
The reviewer checks that the structured test faithfully expresses the words of the rule.

| Form under `requirements` | Question for one applicable occasion |
|---|---|
| `performed_by`, `uses`, `location` | Did the work involve the specified people or roles, equipment or place? |
| `at_start`, `at_end` | Did the identified item have the stated property value at entry or completion? |
| `processing_time`, `lead_time`, `wait_time` | Was the processing time, lead time or wait time within the stated maximum on the specified clock? |
| `deadline` | Did the work finish by the specified local time on the day it began? |
| `selection_order: receipt` on `for_each` | Were members taken in receipt order? |

The two boundary tests use the entry and completion of the visit, named by `start` and `end` where supplied.
Repeating a pass inside that visit leaves the outer clock running.
A rule on a step visited again gets a fresh check on each visit.
For `wait_time`, apply the same queue-entry and setup-start boundaries as W/T under [WAIT-01](#8-measurement).
The three duration tests use a `clock` and an inclusive `maximum` expressed as a value and unit.
A measured `processing_time` on the step and a maximum under `requirements` can appear together.
A mean for the shift cannot establish compliance on every order.
We can record setup time even though the initial catalogue includes no separate test for a setup limit.

For Yellow Belt, `when` can select by a start cutoff or by an item property such as the service purchased.
Property tests compare a named property with a Boolean or a category.
If a property can change, the people defining it must say which observation counts.
The checker needs evidence for that observation before it can rely on the comparison.
A failed test records a departure and leaves the route unchanged.
We describe any subsequent work in the process expression.

Suppose the manager proposes sending messages individually.
The team can mark a new revision `proposed` in the document header and remove `notification_queue` from `notify`.
With the queue gone, we also remove `start: notification_queue_entry` and ask where notification now begins.
The customer’s promise still runs from `drop_off` to `message_sent`.
The readiness check still belongs at `sending_begins`.
Even adjacent steps allow a delay, so we still have to investigate how much waiting the change would save and whether staff could check readiness in time.

### What belongs to Yellow Belt?

An author can start with one process and add the following distinctions as the investigation calls for them.
The last column gives examples of questions the description alone leaves to the analyst.

| Part of the description | Yellow Belt vocabulary | What still needs evidence or judgment |
|---|---|---|
| Scope | Document header, unit of analysis, named start and stop events | Which standard applied, which records identify those events |
| Work | Processes, sequences, decisions, outcomes, parallel work, joins, queues, deliberate waits, repeat and rework | Which route a case took, where it waited and whether a correction succeeded |
| Reuse and identity | Same-file definitions and uses, results, bindings, inputs, outputs, items and properties | Which physical objects or records the names identify on a particular visit |
| Collections | `for_each`, `as`, mode, selection order and `collect` | Actual membership, correspondence and release practice |
| Conditions of work | People, equipment, locations, quantities and timing observations | Availability, actual movement, comparability and coverage of the interval |
| Rules | Named requirements, `when` and the tests above | Applicability, evidence quality and the reason for a departure |

The compiler can check names and structure.
A renderer can show the selected work and its measurements.
Analytical tools use a separate account of the observations, clocks and assumptions.
A team can do the same investigation by hand.
The calculations in the [worked cases](white_paper.md#worked-investigations) show what a reader should be able to reproduce.

Cross-file linking, general expressions over events, scheduling, statistical acceptance rules and automatic proofs of soundness lie outside this design.
A language for traits and transformations would have to say which properties a step changes and which persist across steps.
We leave that work to Green Belt or later.
Whether a change creates value for a customer remains a question for the people investigating the process.
