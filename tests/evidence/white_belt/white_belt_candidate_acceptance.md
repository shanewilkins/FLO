# White Belt candidate acceptance

Status: candidate accepted; tagging and publication pending.
Review date: 2026-10-24. Requirements: TR-114 and TR-118.

## Candidate identity and evidence

The [machine record](white_belt_candidate_acceptance.json) identifies the immutable
source revision, GitHub's tested synthetic merge revision, configuration and
architecture-document fingerprints, wheel hashes, and complete glyph measurements.
The [architecture trace](architecture_validation_evidence.json) retains actual
stage observations and public/CLI/golden/installed-path parity. These records
identify the tested candidate rather than assuming that any later HEAD was tested.

[Clean CI run 40102340173](https://github.com/shanewilkins/FLO/actions/runs/40102340173)
passed all four jobs. Source revision:
`e82859da49aff86068992ec7bcbc7bbb2a4e9565`; tested merge revision:
`91b6855f6dc91d457c57b9ad2cfec3ac4b75486f`.

Both platform builds produced the same `flo_lang-0.4.2-py3-none-any.whl`:
SHA-256 `04321a78079ede3020030f9c8bfa62420836bd3fbbc0b655c9ebc5c1e873627b`.
The package version identifies a rehearsal build, not a newly published release.
The eventual release must record its version/tag and verify the resulting candidate
under the same policy before publication.

## Architecture review and dispositions

The repository-wide [validation report](../../../docs/engineering/architecture.md#architecture-validation-white-belt-candidate) reviews process,
source, rendering, application/API, optional integrations, diagnostics, and publication.
Effective decisions are the four-package architecture, render-stack ADR, renderer
boundaries, SPPM design, and accepted layout-finalization clarification linked there.
Proposed target structures remain future work.

| Finding | Final disposition | Evidence |
| --- | --- | --- |
| AF-001 | Closed by R3a/R3b | Typed routed geometry and complete final scene; supplied-scene consumption with policy disabled; zero observed placement calls during emission; transitive pure-emitter import contract |
| AF-002 | Closed by R2 | Diagram-owned policy; explicit neutral settings/transforms; independent-diagram and environment-invariance tests; all neutral modules checked |
| AF-003 | Closed by R1 | One production execution; golden call-through/import tests; detached optional stage observation |

No identified architecture violation remains open. Eleven import contracts,
responsibility probes, behavioral stage tests, and publication/CI policy checks
protect the reviewed boundaries. The trace's acceptance field deliberately
requires this recorded review; a passing automated probe alone cannot accept a release.

## Acceptance results

- Full clean Linux suite: **1,234 passed, 93.72% coverage**, seven existing Click
  test-helper deprecations. Full pre-commit quality gates pass.
- Determinism: all **13 cases / 26 golden files** match. Final-SVG geometry has
  zero violations; accessible names/descriptions pass for all 13 artifacts.
- Linux and macOS: isolated installed-wheel imports, CLI/API author/validate/
  inspect/render/size/export journeys, runtime identity, representative path parity,
  IR preservation, repeatability, and architecture checks pass.
- Chrome 156: **643 text elements across 13 SVGs on each platform**, with zero
  invalid bounds, node/annotation clipping, canvas overflow, or unsafe-fit findings.
  Minimum effective corpus text sizes range from 9 to about 13 CSS pixels; the
  explicit 0.75 fit floor remains enforced. Theme contrast/non-color tests are
  separate from glyph measurements. Linux also retains the rendered screenshot.
- macOS consumer startup was reproduced failing when the setup action flattened
  Chrome's bundle. Restoring its `.app` structure fixes the child-process service
  lookup without disabling the macOS browser sandbox or changing acceptance limits.

## Accepted scope and release boundary

The single-page White Belt SPPM surface is promoted to stable under the
[capability contract](../../../docs/user_guide.md#flo-render-capabilities). Multi-page publication,
child maps, dedicated generic-branch geometry, and later-belt renderer acceptance
remain outside this promotion. Practitioner/specialist sessions remain the agreed
1.0 follow-up. Consistent diagnostic delivery is separately queued under TR-117;
unknown optional timing is visible and nonfatal.

R4 and candidate review are complete. No release tag, version bump, merge, or
package publication is recorded by this acceptance. A release-cut record must add
the eventual immutable tag and distribution identities; this candidate record
must not be presented as an already published release baseline.


## White Belt semantic pipeline audit

> Historical record, superseded where it describes retired syntax by
> [the book-aligned contract](../../../docs/user_guide.md#book-aligned-contract). Historical examples are not accepted source.

Status: completed semantic audit; remaining release acceptance is tracked in
[the roadmap](../../../.roadmap/issues/backlog/9455cc66-verify-delivery-milestones-through-flo-1-0.md). This is explanatory evidence for the semantic
portion of TR-114, not a declaration that the complete release gate has passed.
The authoritative language contract remains [core language](../../../docs/user_guide.md#flo-core-language).

### Pipeline and boundaries

Validated CLI consumers compile source, validate graph and relation semantics,
and check the schema projection and render intent before producing output.
Public Python `validate`, `inspect`, and `export` now run those same checks.
The Python `compile` operation intentionally remains a compilation stage without
semantic validation; callers seeking accepted process models must use `validate`.

Compilation errors retain the CLI compile exit status (3); semantic and schema
validation failures retain validation status (4). These failures return typed
source diagnostics through the API. Warning aggregation and severity-aware
success remain queued under [next-sprint diagnostic delivery](../../../docs/engineering/compiler.md#consistent-diagnostic-delivery).

### Findings resolved

| Area | Resolution and evidence |
| --- | --- |
| API versus CLI acceptance | API validation and inspection now check the canonical schema and render intent. Schema-invalid names and invalid render intent fail every validated consumer. |
| Silent source data loss | Reject malformed process/step metadata and legacy attrs, invalid parent values, null child lists, and competing child lists before normalization. |
| Implicit control flow | Null transitions fail; only an absent transitions field requests synthesis. Existing explicit lists remain authoritative. |
| Legacy attrs | Apply the same outcome, route, branch configuration, and timing alias rules to the effective attributes used by compilation. |
| Declared entity references | Empty item/resource collections permit no references. Location and listed lane references resolve against their declarations. Grouped locations work without requiring an item/resource kind. |
| Queue and timing ownership | Queue capacity rejects booleans and null. Legacy `wait` nodes retain their existing `wait_time` support. Processing/setup and work-wait fields cannot live on control boundaries or branch/parallel nodes. |
| Typed numeric evidence | Spatial coordinates, measured and canonical quantities, and numeric rework rates/counts reject NaN, infinities, and overflowing integers with domain errors. |
| Stale positive fixture | Human review lanes now use documented `type: role`, replacing schema-invalid `kind: default`. |

`tests/integration/test_semantic_contract.py` exercises rejection before API and
CLI validation, inspection, export, and rendering; it also verifies deterministic
export of grouped context and measured zero through legacy attrs. Dedicated
cases cover timing ownership and typed numeric evidence.

`tests/unit/test_conformance_examples.py` now checks every positive conformance
fixture against the schema and through API validation, inspection, and repeated
canonical export. Every negative fixture fails both low-level validation and
all validated API operations. Existing narrow fixtures exercise identities,
decision outcomes, generic dispatch branches, parallel split/join structure,
items/resources and their kinds, handoffs, rework, queues, and unresolved edges.
Existing hierarchy and graph unit suites retain subprocess, reachability,
boundary, and cyclic-process coverage. Scalar timing state evidence remains in
`tests/integration/test_timing_correctness.py`.

### Remaining acceptance

This audit does not promote SPPM to stable or replace the renderer geometry,
visual-invariant, accessibility, installed-package, or external-consumer release
gates. Those remain tracked separately under TR-114 and the roadmap. Dedicated
generic-branch rendering remains deferred under the existing language boundary.
