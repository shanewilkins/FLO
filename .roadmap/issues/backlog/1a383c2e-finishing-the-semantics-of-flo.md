---
id: 1a383c2e
title: Finishing the semantics of FLO
priority: medium
status: todo
archived: false
issue_type: task
milestone: null
labels:
- documentation-migration
remote_ids: {}
created: '2026-12-31T00:00:00+00:00'
updated: '2026-12-31T00:00:00+00:00'
depends_on: []
blocks: []
---

## Finishing the semantics of FLO

Review the remaining acceptance criteria against the current implementation.
The original planning context below records the baseline at migration.
Adopted language rules take precedence over trial proposals.


**Historical drafting plan.** The [design specification](../../../docs/language_specification.md) now holds the detailed argument. The white paper has a separate limit of fewer than 8,000 words.

The deliverable is a revised [semantics section](../../../docs/white_paper.md#the-semantics-of-flo) that lets a reader independently work out what a description asserts, whether a particular run conforms and what the evidence warrants. The paper can grow where the argument requires it. Keep essential reasoning in the paper even if we retain longer derivations in a companion note.

Start from the [findings of Studies I–IV](../../../docs/research/formal_semantics.md#flo-semantics--findings-from-studies-iiv) and the paper's desiderata. Preserve the compositional, model-theoretic approach unless a counterexample forces reconsideration. Defer literature comparisons and novelty claims to a separate decision after this work. Leave concrete syntax, compiler changes, practitioner training, enterprise rollout and empirical validation for other work.

## How we'll work

Use a working note to settle definitions before polishing prose. At each step record the decision, a case that distinguishes it from a plausible alternative, and any consequence for earlier decisions. Reuse the existing study cases. Distinguish simulated Friday records from invented counterexamples throughout. Discuss choices that change what an author commits to before carrying them into the next step.

### 1. Settle what an author asserts

- Test the working hypothesis that an expression characterizes a pattern of work and a scoped claim says how that pattern applies. Specify the reading of an unqualified expression in a current-state account.
- For P followed by Q, consider P alone in an ongoing run, P alone in a closed run, P then X then Q, and Q without P. Vary whether X is inside the declared boundary and whether the account claims exhaustive coverage. Separate unspecified interior work, known absence, missing observations and an unfinished description.
- Decide how purpose attaches to claims and how defaults work. Try describing a four-hour standard, observed delays and a proposed change together. Separate permission from ignorance of a rule. Identify what extra information a frequency claim needs.

**Finish with** a table of readings and counterexamples, including which questions remain open. Use it to constrain the mathematics.

### 2. Define a history and a model

- Specify the elements and relations needed for runs, occurrences, objects, participants, outcomes, ordering and time. Distinguish definition, use and visit. Say what identifies a run independently of success and how an occurrence can serve several runs.
- Give a small model of WNF-003. Bind each drying to its load and each load to its order. Generalize to membership determined at sorting. State when membership is fixed, what reunion requires and what happens if a load is missing. Test redistribution across dryers to expose any limit.
- Distinguish temporal order from required precedence. State how ties, overlap, open intervals and elapsed time work. Specify the role of resource facts and the limits on inferences about availability, capacity and scheduling.
- Identify what the model adds to histories to represent rules, possible continuations and observations. Require a concrete pair of models with identical Friday records and different washer permissions.

**Finish with** a compact vocabulary, typed relations and a worked model. Every component should answer a question from the paper.

### 3. Give compositional rules for realizing a pattern

- Define the relation between an expression and a realization. Give recursive clauses for atoms, empty work, sequence, labelled choice, parallel and repetition. Explain fixed repetition and resolve variable membership from step 2. Keep one empty realization distinct from impossibility.
- Specify entry, completion, exposed results and binding of outcomes to branches or loop exits. Test a failed check followed by acceptance without correction. Preserve different results that lead to the same queue.
- Account for ongoing, completed, abandoned and blocked work. Separate a prefix that fits so far from evidence that completion remains possible. Test indefinite retries, a hold nobody can release and a [return to review](../../../scripts/experiments/miniflo/riverside.mini). State what interruptions or jumps the fragment cannot express and how an unresolved continuation differs from a dead end.

**Finish with** rules a reader can apply to nested expressions and a derivation for the two washer arrangements. Revisit step 2 if distinguishing blocked work requires additional facts.

### 4. Derive satisfaction, conformance and evidential conclusions

- Give satisfaction clauses for each supported kind of claim and for their combination in a description. Make scope, quantification and the treatment of proposals explicit. Explain how conflicting assertions differ from a violated rule.
- Derive case requirements from the expression and applicable claims. Show a model satisfying an accurate account of an express standard and its violation. Determine eligibility independently of handling.
- Use the observation relation to construct compatible histories or models under explicit assumptions. Derive established, refuted, unresolved and inconsistent outcomes. Keep the claim under test out of the assumptions.
- Work through the Friday wash and dry times, a hypothetical early dry, and missing checks with and without guaranteed recording. Specify which timestamps and correlations justify each inference.

**Finish with** a continuous worked argument from expression through evidence to verdict. A reader should be able to change one fact and recompute the answer.

### 5. Establish what survives composition and refinement

- Define equivalence relative to what can be observed. Separate grouping runs into variants from substituting expressions. State the contexts in which sequence regrouping and empty-work identities hold, justify them and test named boundaries and outcomes.
- Define a valid projection from detailed to coarse histories and the direction of preservation. Distinguish revealing detail, strengthening knowledge, correcting a false account and changing practice.
- Derive turnaround preservation from preserved endpoints. Check simultaneous washes, combined folding and packaging measurements, and unknown versus zero duration. Show when summing measurements double counts work.
- Audit guarantees against the supported operators. Separate well-formedness, possible completion, proper completion, reachability of work and guaranteed termination. Narrow or withdraw any result whose assumptions fail.

**Finish with** short arguments for the laws the paper uses and counterexamples marking their limits.

### 6. Rewrite and review the section

Organize the exposition around the laundry inquiry. Introduce each mathematical construction when it resolves a concrete ambiguity. Retain plain-language operator readings and distinguish readers of the paper from users of FLO. Move extended proofs out only if the main argument remains independently checkable.

- [ ] Trace each of the seven semantic structures and each relevant desideratum to a definition, worked consequence or explicit limitation.
- [ ] Check that all symbols have domains, every operator has a rule and no definition depends circularly on its conclusion.
- [ ] Replay the cases from steps 1–5 against the revised text alone. Check Friday quantities against the [simulation control](../../../scripts/experiments/washnfold/washnfold_control.md).
- [ ] Check that the reader can answer “Can we notify this customer yet?” or identify exactly which facts or rules are missing.
- [ ] Remove unsupported claims of precision, implementation support or empirical validation. Update the design record with settled decisions and outstanding limitations.

Stop when the section passes these checks. Decide separately whether the paper needs a literature section.
