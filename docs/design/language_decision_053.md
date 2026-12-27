# FLO 0.5.3 language decision sprint

The decision due in 0.5.3 is how FLO will represent the same work at two
resolutions. The implementation must demonstrate analytical continuity before
Yellow Belt closes. The [registers](../requirements/README.md) govern both
milestones (TR-119, UR-087 and TR-120). Use the [desiderata](language_desiderata.md)
to evaluate alternatives and the [gap analysis](language_gap_analysis.md) for
the baseline. This is a plan. Unchecked work is outstanding.

## Sprint budget and order

Allow 4–6 FLO engineering days for the decision, excluding partner effort,
release verification and production implementation. Start the language work
now. Keep the [Riverside book work](../ROADMAP.md#riverside-and-publication-work-across-05x)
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

## Working checklist

- [ ] **Freeze the control (YB-AC1).** Start from the governed lss4py
  Wash & Fold fixture and its explicit mapping. Keep the 0.5.1 snapshot
  immutable. Export the same source with 0.5.2 and report actual support
  separately. The FLO teaching example has different staging and notification
  IDs. Record the correspondence explicitly. Avoid matching labels.
- [ ] **Compare the semantics (YB-AC2).** Draw up a named region over the
  existing steps and a named process referenced at the same position. Use
  the existing work-bearing subprocess as the control. Trace both packaging
  outcomes through the notification queue. Show which IDs, crossing edges,
  outcomes, handoffs and correction evidence survive nesting, a label edit
  and expansion. Try an external jump into correction and a nested choice.
  Specify what should be rejected and where the author sees the error.
- [ ] **Test the meaning of evidence (YB-AC3).** Run the 10 versus 4+6
  timing example, then a 12-minute whole, genuine additional setup, measured
  zero, missing detail and an empty alternative. Compare whole-only,
  parts-only and overlapping evidence. Identify scope and coverage for each
  measure. Trace WNF-003 across two loads. State what establishes reunion.
  Preserve the changed-class control and the expected unchanged lead time.
- [ ] **Test the teaching path (YB-AC4 preparation).** Ask a reader to trace
  the correction, locate the dominant wait, explain what is unknown and
  change the route. Repeat on the Riverside referral example. Check whether
  the administrative completion mapping survives. Record feedback separately
  from maintainer walkthroughs. The installed course rerun is due at YB close.
- [ ] **Compare options.** For each option record pass, fail or unknown,
  with a fixture or observation, for boundary preservation, nested use,
  reader comprehension, local edits, analytical coverage, exchange fidelity
  and migration cost. Eliminate silent data loss or invented work before
  comparing convenience. Identify the minimum supported form even if richer
  syntax or reuse must wait.

## Exit review

Retain a versioned decision record and link the probes and results from the
[refinement ADR](adr/process_refinement.md). Record the following explicitly.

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
