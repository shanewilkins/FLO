---
id: 2cc63581
title: Verify technical constraints for Yellow Belt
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

## Verify technical constraints for Yellow Belt

Check each criterion against existing implementation and release evidence before opening implementation work.
Record prior delivery separately from outstanding verification.
Proposals require a scope decision before implementation.

### TR-115 · Yellow Belt release gate

Committed · Must · 0.5

FLO 0.5 completes validated location and optional spatial-geometry interchange, maintained swimlane and spaghetti acceptance, and the single-page Riverside SPPM and JSON handoff.

- [ ] Yellow Belt fixtures exercise source, canonical IR, JSON, and public API location semantics, responsibility lanes, and material and people spaghetti routes with aggregate, worker, partial, and strict behavior. The Riverside acceptance run verifies a readable single-page SPPM SVG at the intended print size and a portable JSON handoff with stable step IDs.

The Yellow Belt 0.5 gate covers the standalone teaching artifacts. Multi-page Typst composition, cross-page references, and publication-series provenance are accepted in 0.6 under UR-064, TR-053, TR-054, and TR-083.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `docs/user_guide.md`, `docs/engineering/rendering.md`.

### TR-119 · Language decision milestone

Committed · Must · 0.5.3

Before releasing 0.5.3, select and document a bounded refinement design for the Yellow Belt analytical continuity requirement UR-087.

- [ ] Review reproducible competing Wash & Fold examples and a Riverside walkthrough. Record the ADR disposition, selected semantics, rejected alternatives, boundary and identity rules, timing and evidence coverage, compatibility impact, exchange responsibilities and implementation checks. Record renderer follow-up separately.

0.5.3 requires a decision and its evidence. Production implementation and joint installed-package acceptance follow in 0.5.x.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `.roadmap/issues/backlog/2652e34b-flo-0-5-3-language-decision-sprint.md`, `docs/research/formal_semantics.md`, `.roadmap/issues/backlog/523ce2aa-flo-language-gap-analysis.md`.

### TR-120 · Yellow Belt analytical continuity gate

Committed · Must · 0.5

Yellow Belt cannot close until FLO demonstrates UR-087 across a verified FLO and lss4py package pair.

- [ ] Retain executable evidence for YB-AC1 through YB-AC4. Verify producer and mapping compatibility with explicit rejection of stale or unsupported inputs. Round-trip grouped identity and crossing edges. Compare all 39 keyed Wash & Fold orders under fixed records, boundary, units, clock, cohort and policy. Match eligibility, exclusions, missingness, corrections, contributions, deadlines, lead time and PCE with declared numeric tolerances. Verify label, unavailable-detail and changed-class controls. Rerun Riverside Box 3 from installed wheels with source IDs, unresolved cases, the two-day check and A3 link. Record versions, revisions, commands, mappings, policy and result differences.

The release gate applies at 0.5 series completion. A diagram-only demonstration, unsupported grouping or matching totals alone cannot pass. No particular renderer or exchange representation is mandated.

See `.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md`, `.roadmap/issues/backlog/2652e34b-flo-0-5-3-language-decision-sprint.md`, `docs/research/formal_semantics.md`, `.roadmap/issues/backlog/523ce2aa-flo-language-gap-analysis.md`.

## Related work to check

- [Independent node and edge step numbering in SPPM renderer (0.6)](../render-intent-schema-and-multi-view-support/7b2d9e04-independent-node-and-edge-step-numbering-in-sppm.md)
