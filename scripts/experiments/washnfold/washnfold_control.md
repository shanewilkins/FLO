# Wash & Fold flat analytical control

The [0.5.3 sprint](../../../.roadmap/issues/backlog/2652e34b-flo-0-5-3-language-decision-sprint.md) has a reproducible flat control.
The [machine report](washnfold_control.json) records the mapping, revision,
projection digest and results. **Producer compatibility remains open.**
The local FLO 0.5.2 public export matched the frozen 0.5.1 export as parsed
JSON. LSS4PY 0.2.4 rejected the 0.5.2 producer version. No package was
relabelled. These are checkout tests, not installed-wheel acceptance.

## Inputs and policy

- FLO source at `aed96cace20e100e6e1441049c8bd2816539e416` and
  [LSS4PY fixture 2.1.0](https://github.com/shanewilkins/lss4py/tree/4cc592c6c80b2d15ca7de45627494385e5b3239c/tests/fixtures/ecosystem/book-model).
  The [script](../washnfold_control.py) pins the manifest,
  ingestion profile and example workflow hashes. The manifest identifies the
  book source, activity mapping, export, simulated event log and independent
  prepared order summary. Keep the original projection immutable.
- Use Friday 91 v1.0.0, all 330 activity records. Count operating minutes from
  07:00, from drop-off queue entry to the end of readiness notification.
  Use the example's parallel load envelopes and FLO value classes. Failed
  attempts are NVA. Exclude setup and waiting from VA. Compute cohort PCE as
  total VA divided by total lead time. Eligibility requires arrival by minute
  120. Eligible orders ready after minute 600 miss the promise.
- Keep book IDs `stage` and `notify`. Their counterparts in the FLO
  teaching example are `stage_collection` and `send_notification`.
  Check all eight measured activity classifications using explicit IDs.
  Never reuse a mapping across revisions based on labels.

## Reproduce

Use trusted FLO and LSS4PY checkouts with their own synced environments.
The second command executes the pinned partner example's calculation helper.
Run from FLO with bash or zsh.

```sh
set -o pipefail
partner=$(cd ../lss4py && pwd)
.venv/bin/python scripts/experiments/washnfold_control.py "$partner" --export |
  "$partner/.venv/bin/python" scripts/experiments/washnfold_control.py "$partner" --verify
```

The default verifies the frozen baseline and reports candidate support.
Append `--require-compatible` to the second command for a blocking check.
The observed pair exited 1 in that mode and emitted the same report.
A future supported producer must also reproduce the order comparisons.

## Results and handoff

All 39 keyed orders matched on arrival, readiness, lead, processing,
waiting, setup and VA minutes (absolute tolerance 1e-8), plus exact activity
and correction counts. All deadline memberships matched, including 21
eligible, six missed and 18 ineligible. There were five corrections.
Total VA was 3,535.3 of 25,840.5 operating minutes (13.68123682% PCE).
Projection restoration preserved the digest. A negative control mapping
Wash to a nonexistent step failed validation.

For YB-AC2 retain the same order summary, mappings and policies. Compare
the grouped revision independently. Ask the analytics owner to confirm the
tested producer pair and how grouped identities will survive restoration
before changing course pins. The 0.5.1 snapshot alone cannot certify a new
adapter or the grouped model.
