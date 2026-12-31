# Contributing to FLO

Thanks for your interest in contributing.
This document provides the minimum workflow to contribute safely and consistently.

## Ground Rules

- Be respectful and constructive in issues and pull requests.
- Keep changes scoped to one concern whenever possible.
- Include or update tests for behavior changes.
- Keep docs aligned with user-visible changes.

## Local Setup

From the repository root:

```bash
uv sync --dev --locked
```

Python 3.14 or newer is required.
CI's Python and pinned uv setup is centralized in
[the toolchain action](.github/actions/setup/action.yml). CI enforces `UV_LOCKED`;
use `uv add`, `uv remove`, or an intentional lock update when changing dependencies.

## Standard Validation

Run the same gates expected in CI:

```bash
uv run --locked pre-commit run --all-files
```

Pre-commit runs the full test suite without coverage instrumentation. CI and
publication skip only the plain pytest hook and run the same suite once with
coverage, retaining the 90% threshold. Other quality gates are shared unchanged.
Every local Python hook uses `uv run --locked`, so checks cannot silently rewrite
the lockfile. Ruff formatting and linting cover `src`, `tests`, and `scripts`.
Configuration and lockfile changes trigger the relevant local gates even when
no Python file changes. The same hooks also check YAML, merge-conflict markers,
trailing whitespace, and GitHub Actions workflows with actionlint. Pre-commit
manages the pinned hook environments, including Go for actionlint if needed.
Markdown hard line breaks and generated golden/render artifacts are preserved.
Refresh hook revisions intentionally with `uv run --locked pre-commit autoupdate`, then
review the changes and rerun the gates. Review the pinned uv version in the
toolchain action when updating CI tooling.

Useful focused checks:

```bash
uv run --locked pytest -q
uv run --locked pytest --cov=src/flo --cov-report=term-missing --cov-fail-under=90
uv run --locked ruff check src tests scripts --select ANN401 --exit-zero
```

`ANN401` reports explicit `Any` annotations in function signatures. It is an
optional review command, not a commit gate. Vulture and its whitelist are no
longer maintained. Ruff detects unused imports and local variables, but does not
replace Vulture's cross-function detection of unused functions or attributes.

Ruff's correctness checks include `PLE`, timezone-aware datetime usage (`DTZ`),
logging checks (`LOG`, `G`), specific suppression codes (`PGH`), and implicit
string concatenation (`ISC`). Intentional concatenation in collections must be
parenthesized. Subprocess calls must explicitly choose `check=True` or
`check=False` (`PLW1510`); use the latter when the caller handles return codes.
Exception tests use `PT011`, `PT012`, and `PT017` to keep expectations specific
and exception-catching blocks focused.

Docstrings are checked by Ruff's `D` rules with the `pep257` convention, replacing
the separate pydocstyle hook. Files named `test_*.py` remain exempt from docstring
rules, matching the previous checker's default scope; other rules still apply.
Support modules such as `conftest.py` remain subject to docstring checks.

Ruff's Bandit-derived `S` rules apply to `src`, `tests`, and `scripts`. Only `S101`
(assertions) is exempt throughout tests. Other intentional uses require narrow,
explained exceptions: trusted renderer-generated SVG parsing, non-credential SVG
labels, and fixed subprocess invocations without a shell. Non-security hashes
must declare `usedforsecurity=False`; stable palette choices must not change.
Optional telemetry remains best-effort, with failures recorded at debug level.
The trace-enrichment logging processor cannot log its own failures recursively
and retains a narrowly scoped exception. These lint checks do not replace a
security review or dependency vulnerability alerts.

Ruff also enforces function complexity through `C901`, with a maximum McCabe
complexity of 15 across `src`, `tests`, and `scripts`. It runs in the existing Ruff hook;
there is no separate complexity checker or complexity-specific file exclusion.
Refactor functions that exceed the limit rather than raising the threshold.

This replaces the former Radon function/class gate, not its numeric metric.
Ruff does not provide Radon's class scores or Xenon's aggregate thresholds.
The structural SPPM refactor report retains size, boundary, and clone findings
but explicitly retires its historical Radon scores; do not compare those scores
directly with Ruff's.

## Coding and Documentation Expectations

- Follow existing code style and naming conventions.
- Keep module boundaries intact (import-linter contracts are enforced).
- Update specs/docs when behavior changes.
- Prefer behavioral tests over coverage-only tests.

Record language decisions and rationale in the specification, public behavior in the user guide and implementation boundaries in engineering.
Use [engineering ADRs](docs/engineering/adr/) for consequential implementation choices and their tradeoffs.
Use [design notes](docs/engineering/design/) to explore implementation alternatives.
Keep open work and acceptance criteria in tracked roadmap issues.
Update affected examples, tests and schemas together.
Run `uv run --locked python scripts/checks/check_links.py` and `uv run --locked python scripts/checks/check_docs_governance.py --strict` before review.

## Dependency Updates

[Dependabot](.github/dependabot.yml) checks uv-managed Python dependencies and
GitHub Actions weekly, with at most five open version-update PRs per ecosystem. Python updates maintain `pyproject.toml` and `uv.lock`.
Routine Python patch/minor updates are grouped; Pint and the Pydantic family
remain individually reviewable. Major-version updates stay outside the group.
ELK updates are manual; see the vendored runtime README.

Dependabot alerts and security-update PRs are enabled in repository settings.
Security updates are not included in the routine version-update group.
Automerge is disabled; dependency PRs require green CI and human review,
especially when units, validation, or diagram geometry may change.

For ELK updates, change `ELKJS_VERSION`, `ELKJS_INTEGRITY`, and `ELKJS_SHA256` in
`scripts/release/vendor_elkjs.py`, then run `uv run python scripts/release/vendor_elkjs.py --fetch`
and commit the regenerated files before validation.
Review golden-artifact differences rather than automatically accepting new
baselines. Use the standard validation gates above for dependency changes.

## Distribution and Release Acceptance

Linux CI validates both the direct wheel and a wheel rebuilt from the sdist.
Each archive must match the declared package identity and contain a nonempty
vendored ELK bundle and license. Both wheel paths are installed in fresh
environments and exercised through the installed CLI journey.

To check archives locally:

```bash
uv run python scripts/release/vendor_elkjs.py
```
uv build --out-dir dist --sdist
uv build --out-dir dist --wheel
uv run twine check --strict dist/*
uv run python scripts/release/check_release_artifacts.py dist/*.whl dist/*.tar.gz
uv build dist/*.tar.gz --wheel --out-dir .tmp/sdist-wheel
uv run python scripts/release/check_release_artifacts.py .tmp/sdist-wheel/*.whl
```

Use a clean output directory when testing a new candidate; archive globs must not
include stale releases. Publication additionally requires the release tag to
equal `project.version`, optionally prefixed with lowercase `v`. A mismatch
blocks the build before dependency installation. Publication is serialized and
never cancels an active run; ordinary CI cancels superseded runs.

To publish, push the matching version tag and publish its GitHub release.
The [publication workflow](.github/workflows/publish.yml) runs the gates, builds
and tests the distributions, then uses trusted publishing for PyPI.

## Pull Request Guidance

Please include:

- Problem statement and scope.
- Why the chosen approach is correct.
- Tests added or updated.
- Documentation updates, if applicable.
- Any compatibility or migration notes.

Keep PRs reviewable.
Large refactors should be split into logical slices.

## Commit Messages

Use clear, scoped commit messages.
Conventional-style prefixes are recommended, for example:

- `feat(...)`
- `fix(...)`
- `refactor(...)`
- `docs(...)`
- `test(...)`

## Security

Do not disclose vulnerabilities in public issues.
See `SECURITY.md` for reporting instructions.


## Trace a decision across teams

Save this released-language example as `onboarding.flo`. Sales collects the documents and Operations verifies them. Follow the negative outcome back to collection and the positive outcome to completion.

```yaml
spec_version: "0.1"

process:
  id: onboarding_v1
  name: Client Onboarding
  version: 1
  owner:
    id: ops_mgr
    name: Ops Manager
  business_units:
    - id: sales
      name: Sales
    - id: ops
      name: Operations

steps:
  - id: start
    kind: start
    name: Start

  - id: collect_docs
    kind: task
    name: Collect Documents
    lane: sales

  - id: verify
    kind: task
    name: Verify Documents
    lane: ops

  - id: approved
    kind: decision
    name: Approved?
    outcomes:
      yes: finish
      no: collect_docs

  - id: finish
    kind: end
    name: Complete
```

Run `flo validate onboarding.flo`. The description gives no timing data or bound on repeated requests. Timing warnings explain why this route alone cannot establish the total time to approval.

## Release architecture integrity

Status: current

### Purpose and scope

Every FLO release, including patch releases, must establish a known-good baseline
whose implementation and effective documented architecture agree. This gate
applies before the next release is cut and to every release thereafter. The
cross-cutting commitment is TR-118 in the
[release issues](.roadmap/issues).

### Architecture acceptance gate

A release candidate must satisfy all of the following:

1. Identify the accepted architecture decisions and boundaries effective for the
   shipped scope. Distinguish current obligations from explicitly future target
   designs, proposed structures, and deferred product capabilities.
2. Verify the implementation against those obligations: dependency direction,
   responsibility and policy ownership, stage contracts, data flow, public and
   internal entrypoints, and diagnostic delivery boundaries. Import checks alone
   are insufficient when responsibility can drift without changing imports.
3. Resolve every identified violation of an effective boundary before release.
   Refactor to restore the boundary, or explicitly review and accept a justified
   architecture change and update the affected decisions, contracts, and checks.
   Updating prose merely to conceal implementation drift is not acceptance.
4. Keep current architecture documentation accurate. Clearly label future targets
   and incomplete migrations; do not describe intended behavior as implemented.
5. Protect important boundaries with executable checks where feasible, and record
   review evidence for obligations not amenable to automation. Passing functional
   tests, coverage thresholds, or golden comparisons does not alone establish
   architecture integrity. Existing lint exclusions are not architecture waivers.
6. Verify the final candidate and installed distribution from a clean checkout on
   the declared platform matrix. Evidence must correspond to the reviewed source
   revision and packaged artifacts, rather than to an earlier passing tree.

An open architecture violation blocks release. A plan to repair it later does not
satisfy this gate. Any exception requires an explicit user-approved policy change;
contributors must not infer an exception from scheduling pressure or a green test
suite.

### Known-good baseline record

The release acceptance record must identify:

- the immutable source revision and release tag;
- the effective architecture decisions and boundaries reviewed, including accepted
  changes since the previous baseline;
- the architecture findings and their dispositions, with no unresolved violations;
- executable boundary and functional checks, platform/installed-consumer results,
  and remaining limitations that do not violate the accepted architecture;
- distribution and representative artifact identities or hashes.

The accepted release becomes the recorded starting baseline for the next release
cycle. Work may intentionally change architecture during a cycle, but the next
candidate must reconcile implementation, accepted decisions, documentation, and
verification before it can replace that baseline. The first baseline established
under this policy requires a repository-wide boundary review; later cycles also
verify that unaffected baseline boundaries remain intact.
