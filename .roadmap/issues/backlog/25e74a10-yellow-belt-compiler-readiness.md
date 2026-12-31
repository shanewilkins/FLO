---
id: 25e74a10
title: Yellow Belt compiler readiness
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

## Yellow Belt compiler readiness

Review the remaining acceptance criteria against the current implementation.
The original planning context below records the baseline at migration.
Adopted language rules take precedence over trial proposals.


**Recommendation: begin the S1 prototype.** The [source transition](../../../docs/language_specification.md)
and [six subsequent decisions](../../../docs/language_specification.md) settle the design questions
identified in the audit. The [white paper](../../../docs/white_paper.md) explains the
language. The [design specification](../../../docs/language_specification.md) defines a closed first
subset in §§1–3 and 9. It does not yet specify every Yellow Belt construct
to that depth. The released [core](../../../docs/user_guide.md#flo-core-language) still governs
the public CLI and exchange schema.

## Before the first implementation change

1. **Separate the baselines.** Keep the documentation and fixture changes in
   a reviewable checkpoint before replacing production behavior. The historical
   compiler has a tag, `v0.5.2` (7c66548). The design checkout at 5eb1e9a also
   includes later dependency and experiment changes. Record the revision and
   lockfile used for each comparison. Keep the pinned Friday control distinct.
2. **Review the test oracle.** Have an independent reader derive the expected
   results of the [14 cases](../../../tests/fixtures/compiler/s1/README.md) before comparing them with
   [expected.json](../../../tests/fixtures/compiler/s1/expected.json). Check the four accepted streams,
   ten rejections, phase precedence and positions on multi-document inputs.
   The [document tests](../../../tests/policy/test_yellow_belt_documents.py)
   check fixture integrity. They do not run a Yellow Belt compiler.
3. **Agree on the narrow boundary.** Recommended first entry point: a private
   operation taking UTF-8 source and a source identifier, yielding either a
   resolved description or a diagnostic with primary and related spans.
   Follow the [package architecture](../../../docs/engineering/architecture.md#simplified-package-architecture-and-pm4py-boundary).
   Keep reading, shape checking and binding in `flo.source`, semantic values
   in `flo.process`, and filesystem and CLI selection in `flo.app`. No
   automatic fallback, public dialect switch, renderer or export change.

## First implementation and exit test

Start with failing tests against the private operation. Run read, shape,
index, bind and cycle checks in specification order. Preserve body sharing
and distinct use paths. Derive the small test projection on demand. The
production representation need not enumerate every path through reused bodies.

The [released adapter](../../../src/flo/source/__init__.py) uses a single
mapping loader. Local probes with PyYAML 6.0.5 expose three differences.

| Probe | Existing loader | S1 expectation |
|---|---|---|
| [D](../../../tests/fixtures/compiler/s1/d.flo) | Rejects the second YAML document | Resolve both uses against the later definition |
| [Duplicate key](../../../tests/fixtures/compiler/s1/duplicate-key.flo) | Keeps the last process value | Reject at the second key and cite the first |
| `process: on` | Resolves the value as Boolean true | Keep the YAML 1.2 string identifier `on` |

Check tokens or nodes before constructing dictionaries. Retain the input
size safeguard. Exercise the accepted scalar rules with quoted and plain
values, prohibited YAML features and line endings. Pin deterministic
locations on ambiguous inputs before relying on them in editor integrations.

**S1 exit.** Compare all 14 cases against actual compiler results. Verify the
extra lexical probes and shared-body behavior. Run existing released CLI and
contract checks unchanged. Keep the result internal until later projections
can represent the required distinctions. A successful S1 run by itself
does not establish analytical continuity.

## Before freezing the wider representation

| Next capability | Specification work and discriminating test |
|---|---|
| Boundaries, identity and items | Specify how the snapshot and correspondence are encoded. Regroup Prepare order, preserve distinct references and reject an implicit output collision. |
| Control flow | Close the grammar for decisions, results, repetition and explicit unknown and blocked routes. Compare swapped public returns, an unhandled result, a retry escaping its branch and the Riverside return into a group. |
| Collections | Implement [Option D](../../../docs/language_specification.md). Check generated stage addresses under PATH-01 and invalid field combinations under SELECT-01. Check unknown versus discretionary priority, empty versus unavailable rosters and the one-pass versus two-pass laundry barrier. |
| Requirements and measurement | Resolve subjects, clocks, provenance and applicable references. Preserve a measured whole without inventing parts. Test the [measurement register](77a16e17-flo-measurement-repairs-and-release-checks.md) against overlap and missing evidence. |
| Exchange, views and migration | Compare the observations required of each projection. Specify loss diagnostics, artifact versions and one-way mappings before changing the public schemas. Flag ambiguous legacy routes for review. |

## Release work on a separate schedule

- **0.5.3 decision milestone (TR-119).** Complete the [exit review](2652e34b-flo-0-5-3-language-decision-sprint.md#exit-review).
  The [refinement proposal](../../../docs/research/formal_semantics.md#process-refinement-and-composition) remains proposed.
  Record its disposition, the bounded representation, alternatives, remaining
  reader and Riverside evidence, affected consumers and renderer follow-up.
  The individual decisions do not close that milestone automatically.
- **Yellow Belt acceptance (TR-120, UR-087).** Verify supported package
  versions and mappings, grouped identities, all 39 keyed Friday orders
  and the installed Riverside walkthrough. The [flat control](../../../scripts/experiments/washnfold/washnfold_control.md)
  documents a past producer compatibility failure. Recheck against the
  intended pair before claiming compatibility. Run the normal architecture
  and release checks separately.
- **Deferred.** Distinctness assertions, a native governance language,
  richer selection policies, dynamic membership, cancellation and partial
  completion thresholds are outside the initial implementation. Neither
  research paper is a prerequisite for S1.
