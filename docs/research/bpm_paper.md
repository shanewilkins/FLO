# Following an order across levels of process detail

BPM conference paper outline · Research proposal

**Question.** Can a process description preserve the identity of a customer obligation and the evidence for judging it when a single activity expands into a variable number of visits?

## 1. Problem and candidate contribution

Open with [the order and its loads](../white_paper.md#wash-n-fold). Counting dryer rows yields the wrong denominator for customer promises. Investigate whether explicit object correspondence, process boundaries and observation assumptions together let readers detect that mistake. Establish novelty through comparison before asserting it.

## 2. Related work

Organize the review around control-flow patterns, hierarchical process refinement, object-centric process analysis and incomplete event data. For each comparison identify the closest existing mechanism and the extra assumptions it requires. Use the [pattern appendix](workflow_patterns.md) for control flow. Separate limitations of a notation from limitations of an individual tool.

## 3. Language fragment

Present one diagram with a coarse order, its two-load expansion and the correspondence between the views. Give the two synchronization expressions and a history distinguishing them. Trace a missing receipt from the evidence to the unresolved claim. Pin a [spec revision](../language_specification.md) and state which readings rely on proposed features.

## 4. Method

Predefine the units to count, boundary events, admissible histories and verdicts. Ask independent modelers to encode identical tasks in FLO and comparison formalisms. Permit documented extensions and report their cost. Include a non-laundry holdout, such as review of a variable set of application documents. Freeze expected answers before examining encodings.

## 5. Results to collect

Report by case whether an encoding preserves the order count, differentiates the two synchronization policies, and leaves a missing receipt unresolved. Publish disagreements, unsupported cases and counterexamples. Keep [controlled study findings](formal_semantics.md#flo-semantics--findings-from-studies-iiv) separate from any future reader experiment.

## 6. Limits and replication

Release the input tasks, encodings, scoring decisions, versions and calculation scripts with the submission where licensing permits. Discuss selection effects, simulated records and comparison expertise. Check the chosen track’s submission rules before formatting. No comparative results or practitioner claims have been established by this outline.
