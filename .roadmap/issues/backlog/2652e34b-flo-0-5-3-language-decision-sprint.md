---
id: 2652e34b
title: FLO 0.5.3 language decision sprint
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

## FLO 0.5.3 language decision sprint

Review the remaining acceptance criteria against the current implementation.
The original planning context below records the baseline at migration.
Adopted language rules take precedence over trial proposals.


The decision due in 0.5.3 is how FLO will represent the same work at two
resolutions. The implementation must demonstrate analytical continuity before
Yellow Belt closes. The [delivery issues](..) track both
milestones (TR-119, UR-087 and TR-120). Use the [desiderata](../../../docs/white_paper.md)
to evaluate alternatives and the [gap analysis](523ce2aa-flo-language-gap-analysis.md) for
the baseline. This is a plan. Unchecked work is outstanding.

## Restart here

The corpus trial is complete. The [ADR](../../../docs/research/formal_semantics.md#process-refinement-and-composition) remains
proposed. Carry these judgments into the next trial.

- **Give each fact one authority.** Apply [one description, many views](../../../docs/white_paper.md#one-description-many-views).
  Compare what a reader predicts with what the compiler resolves. Write
  down which facts each view must preserve before assessing its layout.
- **Build a process out of processes.** Prefer inline detail and a named
  `process` used through `ref`. Grouping adds no work. Preserve independently
  performed work. Leave the two legacy cookie parents unresolved until their
  meaning is established. Defer parameters and user-defined fields to Green
  Belt review.
- **Require constructive closure.** Try replacing one compatible activity
  with a compound process, then use the result inside another process.
  Arbitrary decomposition is out of scope. Keep Riverside's return into the
  middle of a proposed group as a useful rejection.
- **Assess [three kinds of economy](../../../docs/white_paper.md#three-kinds-of-economy)
  separately.** Record what authors can stop learning and what they can stop
  writing, and what rules the interpreter needs. Preserve useful variety
  within a category, including `queue` and
  `wait`. No particular field is targeted for removal.

To resume, [rerun MiniFLO](../../../scripts/experiments/miniflo/README.md#run-it) and compare with
[the saved results](../../../scripts/experiments/miniflo/results.json). Expect 12 exact exports and six
with edge order differences. Of 117 adjacent pairs, 70 had one external
destination, 25 had several and 22 would hide an entrance. Those counts
describe extraction opportunities. They cannot establish closure or reuse.

**Public outcomes trial complete.** [Results and counterexamples](../../../scripts/experiments/miniflo/boundaries.md)
show 61 ordinary continuations, eight redirects using `next`, one early exit
and 25 pairs with several destinations. The remaining 22 are negative
controls. Swapping the two public results of Prepare order leaves the
operational export identical. Check the process interface as well.

**Measurement scope trial complete locally.** [Wash & Fold evidence](../../../scripts/experiments/miniflo/measurement_scope.md)
survives refinement at the original resolution. Preserve a measured whole
and disclose unavailable parts. The two washer profiles overlap. A wait
reference can point at the wrong occurrence without changing the total.
Joint adapter acceptance remains open.

**Coverage trial complete locally.** [Existing machinery and limits](../../../scripts/experiments/miniflo/coverage.md)
support deferring a general coverage field. Test exact references and
whole-or-parts selection separately from interval and population accounting.
The overall mean matched even when both subgroup estimates were wrong.

**Measurement experiments complete locally.** The [mixed evidence trial](../../../scripts/experiments/miniflo/mixed_evidence.md)
shows that even perfect agreement on paired readings can miss a change
affecting an unrepresented path. Preserve continuity across descriptions
with unchanged evidence. Treat a changed measurement method as a separate
comparability decision. Resume with semantic review before locking syntax.

## Sprint budget and order

Allow 4–6 FLO engineering days for the decision, excluding partner effort,
release verification and production implementation. Start the language work
now. Keep the [Riverside book work](9455cc66-verify-delivery-milestones-through-flo-1-0.md#riverside-and-publication-work-across-05x)
moving on current syntax. Have the book owner review the Chapter 24 example
before committing new teaching syntax. The analytics team can review the
exchange examples without waiting for renderer changes.

| Order | FLO effort | Work and accountable reviewer | Evidence to retain |
|---|---|---|---|
| 1 | 0.5 day | Integration maintainer freezes the control and sends the mapping questions to the analytics owner for review. | Exact input revisions, IDs, mappings, producer versions and baseline commands |
| 2 | 1–1.5 days | Language maintainer writes two comparable authoring examples and traces their boundaries. | Flat, grouped and refined forms with expected flow and a failing case |
| 3 | 1–1.5 days | Compiler and analysis maintainers run timing, identity and evidence probes. | Reproducible inputs, expected and actual results, diagnostics and exchange samples |
| 4 | 1–1.5 days | Language and book reviewers walk both examples, check Riverside transfer and compare alternatives. | Reader errors, changes needed in Chapter 24, open adapter issues and scored trade-offs |
| 5 | 0.5–1 day | FLO maintainer records the decision and assigns implementation and verification work. | ADR disposition, compatibility plan, named follow-ups and visual review inputs |

## Semantic decision studies

The desk studies conclude with Study IV. The [synthesis](../../../docs/research/formal_semantics.md#flo-semantics--findings-from-studies-iiv)
collects findings, limits and the questions for the white paper. The tree of process
expressions and [seven semantic structures](../../../docs/research/formal_semantics.md#seven-semantic-structures)
are settled for the white paper. The operator rules and normal TR-119
review remain open. No further study is scheduled. Defer implementation
architecture.

| Study | Budgeted hours | Question and stopping point |
|---|---:|---|
| I. [Identity and variation](../../../docs/research/formal_semantics.md#study-i--when-is-it-a-process-variant) (desk study complete) | 2 | Use A–E to classify site differences, exceptions versus deviations, pilot versus adoption, discovered routes and outsourcing. Compare with the [variant proposal](../../../docs/research/formal_semantics.md#first-class-process-families-and-variants). Identify which relationships need an explicit declaration. |
| II. [Knowledge and omission](../../../docs/research/formal_semantics.md#study-ii--what-does-silence-mean) (desk study complete) | 2 | G. Hold the laundry operation fixed. Reveal washing, drying, order, batching, load membership, reunion, inspection, failure, omission and authorization progressively. At each stage ask what follows, what is contradicted and what remains unknown. |
| III. [Equivalence](../../../docs/research/formal_semantics.md#study-iii--when-do-two-descriptions-mean-the-same-thing) (desk study complete) | 2 | H. Compare concurrency with either serial order, one inspection with two, shared with divided responsibility, known freedom with unknown order, guaranteed with merely possible completion, and identical practice under different standards. Name the observation or question that distinguishes each pair. |
| IV. [Composition and preservation](../../../docs/research/formal_semantics.md#study-iv--what-survives-composition) (desk study complete) | 3 | For the proposed core, write one interpretation rule per operator. Check sequence associativity, empty work, branch order and compatible substitution on small nested examples. Retain named boundaries and test the swapped results and escaped branch. Record proof obligations and limits. A surviving counterexample matters more than the number of successful examples. |

## Working checklist

- [x] **Freeze the control (YB-AC1).** [Local evidence and rerun](../../../scripts/experiments/washnfold/washnfold_control.md)
  establish the baseline. The 0.5.2 adapter check remains open for release. Start from the governed lss4py
  Wash & Fold fixture and its explicit mapping. Keep the 0.5.1 snapshot
  immutable. Export the same source with 0.5.2 and report actual support
  separately. The FLO teaching example has different staging and notification
  IDs. Record the correspondence explicitly. Avoid matching labels.
- [x] **Compare the semantics (YB-AC2).** The [three-way probe](../../../scripts/experiments/prepare_order_experiment.md)
  covers the language trial. Joint adapter verification remains open. Draw up a named region over the
  existing steps and a named process referenced at the same position. Use
  the existing work-bearing subprocess as the control. Trace both packaging
  outcomes through the notification queue. Show which IDs, crossing edges,
  outcomes, handoffs and correction evidence survive nesting, a label edit
  and expansion. Try an external jump into correction and a nested choice.
  Specify what should be rejected and where the author sees the error.
- [x] **Test inline and referenced descriptions.** [Nine cases](../../../scripts/experiments/ref_experiment/README.md)
  cover extraction, repeated inspection, outcomes and the Riverside return.
  Reader trials and evidence selection remain open.
- [x] **Audit conceptual economy.** [Existing fields and candidate reductions](../../../scripts/experiments/language_economy.md)
  include conflicting route declarations, defaults and the process-only
  declaration trial. Neither syntax changes nor removals are approved.
- [x] **Build and challenge the minimal language.** [Corpus experiment](../../../scripts/experiments/miniflo/README.md)
  covers 18 entries, weakened alternatives and 117 candidate extractions.
  Export order and legacy parents remain open.
- [x] **Test constructive closure and public outcomes.** [Boundary trial](../../../scripts/experiments/miniflo/boundaries.md)
  covers nested inspection, public results, private jumps and parallel reunion.
  Syntax and the exchange contract remain provisional.
- [x] **Test the meaning of evidence (YB-AC3 design trial).** [Case traces and controls](../../../scripts/experiments/miniflo/measurement_scope.md)
  cover whole and component selection, additional setup, zero, empty and
  unknown work, changed class, repeated uses and load reunion. The local
  comparison does not close joint YB acceptance.
- [x] **Challenge coverage before adding syntax.** [Selector, alias and cohort trials](../../../scripts/experiments/miniflo/coverage.md)
  isolate the need for new composition semantics from record-level policy.
- [x] **Challenge mixed evidence.** [Baseline comparison](../../../scripts/experiments/miniflo/mixed_evidence.md)
  tests a measurement change, incomplete pairs and an undetected bias.
- [x] **Complete the [semantic decision studies](#semantic-decision-studies).**
  [Studies I–IV](../../../docs/research/formal_semantics.md#flo-semantics--findings-from-studies-iiv) are collected for the white paper discussion.
- [ ] **Record the semantic decision.** Carry the selected interpretation and
  unresolved obligations into the ADR after review.
- [ ] **Test the teaching path (YB-AC4 preparation).** Ask a reader to trace
  the correction, locate the dominant wait, explain what is unknown and
  change the route. Repeat on the Riverside referral example. Check whether
  the administrative completion mapping survives. Record feedback separately
  from maintainer walkthroughs. The installed course rerun is due at YB close.
- [ ] **Check ambiguity and equivalence.** The [route audit](../../../scripts/experiments/miniflo/boundaries.md#one-authority-per-route)
  and swapped returns supply counterexamples. Complete the remaining
  [paired examples](../../../docs/white_paper.md#how-to-test-equivalence).
  Record which ordering differences are meaningful. Hand expected facts to
  the renderer review. Record untested [authoring trials](../../../docs/white_paper.md#how-to-test-the-authoring-experience)
  as open, including tool support.
- [ ] **Compare options.** Start with the [provisional comparison](../../../scripts/experiments/prepare_order_experiment.md#comparison-against-the-desiderata). For each option record pass, fail or unknown,
  with a fixture or observation, for boundary preservation, nested use,
  reader comprehension, local edits, analytical coverage, exchange fidelity
  and migration cost. Score all three kinds of economy separately. Eliminate silent data loss or invented work before
  comparing convenience. Identify the minimum supported form even if richer
  syntax or reuse must wait.

## Exit review

Retain a versioned decision record and link the probes and results from the
[refinement proposal](../../../docs/research/formal_semantics.md#process-refinement-and-composition). Record the following explicitly.

1. Select the representation for the bounded YB case. Explain the rejected
   options, including whether grouping and independent parent work can coexist.
   Specify identity, scope, entry and exit rules, and missing-detail behavior.
2. Identify affected specifications, schemas, diagnostics, compiler,
   inspection, authoring examples and adapter changes. State how old files
   and pinned evidence remain interpretable. Assign acceptance work for each
   open check. An unresolved core choice blocks the decision milestone.
3. Record the review outcome for the ADR and any superseded decisions.
   Distinguish a chosen direction from shipped syntax. Partner feedback and
   untested integrations must be identified honestly. A successful model
   sketch cannot certify the joint release gate.
4. Hand off semantic expectations for the visual review below. Run the
   normal release architecture gate (TR-118) separately.

## Renderer review after the language decision

Reserve a follow-up review before freezing the Chapter 32 figures. Budget
one FLO day for the assessment, with book review time additional. The
renderer owner should compare the following at actual book size in monochrome.

| Fixture | Review question |
|---|---|
| Wash & Fold overview, expanded detail and standalone child view | Can readers find hidden work, follow both returns and distinguish aggregate timing from component evidence? |
| Riverside Chapter 23 swimlane and Chapter 24 single-page SPPM | Can readers trace roles and clarification at the required print size? Keep the single-page exercise intact. |
| Long linear model and a branching rework model | Does reflow, a readable child view or an explicit overflow diagnostic suffice? Where would a page break lose a return path or stable reference? |

Record dimensions, samples, reader failures and the smallest fix for each.
Verify named pages, orientation and margins under TR-095. Preserve the
legibility floor and strict failure behavior. Never hide work through clipping.

If a required exercise fails, first try a scoped view or overflow fix.
Identify the specific blocked exercise, cost and acceptance fixture before
promoting new refinement visuals or pagination into YB scope. Otherwise keep
UR-034 at Should and full multi-page acceptance in 0.6. Document the decision
in the roadmap and update affected register rows if scope changes.
