# When the measurement method changes

**Proposed YB boundary.** Preserve a supported result when only the
description changes. When a measurement method changes, keep the old
baseline reproducible and identify a new measurement period. Compare
across periods only for measures with justified comparability. A new timer
for folding need not interrupt a separately measured arrival-to-notification
series if its endpoints, clock, population and policy remain unchanged.

## Controlled trial

The [runner](../../studies/mixed_evidence.py) holds the refined model
fixed and checks the [Friday 91 control](../washnfold/washnfold_control.md). The
quantity is active processing on the initial fold-and-package attempt,
including failed attempts. Correction work is separate. The original
simulated log contains 39 whole durations totaling 630.8 minutes.

For this experiment only, assign a change at order 16 by ID. This is an
invented sequence, with no claim about a historical rollout. Generate
artificial component readings at 60% and 40% of the whole. Withhold the
originals from selection except where explicitly available. Use them
afterward to score each policy on the exact same cases.

| IDs | Available to the analyst |
|---|---|
| 001–015 | Original whole only |
| 016–025 | Components only |
| 026–035 | Whole and both components |
| 036–039 | Folding only, packaging missing |

The old baseline uses the first 15 orders. The new baseline uses complete
component pairs after the change, 20 of 24 orders. The pooled policy prefers
the whole and accepts components alone if all ten paired readings agree
exactly. A fourth policy skips that check. Exact agreement is a deliberate
stress test, not a proposed calibration standard.

## Results

Mean minutes per included attempt. Parentheses give the denominator.

| Component timer | Old baseline | New baseline | Pool if pairs agree | Prefer whole without checking |
|---|---:|---:|---:|---:|
| Same total by construction | 16.1133 (15) | 16.5550 (20) | 16.3657 (35) | 16.3657 (35) |
| Misses one minute on every attempt | 16.1133 (15) | 15.5550 (20) | 16.2920 (25) | 16.0800 (35) |
| Misses one minute only on attempts needing correction | 16.1133 (15) | 16.4050 (20) | 16.2800 (35) | 16.2800 (35) |

- With equivalent timing, the 35 complete observations agree individually.
  Their mean differs from 16.1744 across all 39. Four missing values change
  the sample even with a perfect instrument.
- With a uniform one-minute loss, the paired check detects disagreement.
  Only the 25 whole readings remain usable on the old method. The new period
  looks faster than the old one even though the control for those same 20
  cases is 16.5550. Resetting the baseline cannot validate a timer.
- With loss only on failed attempts, all ten pairs agree. None needed
  correction. WNF-023, WNF-024 and WNF-025 each lose one minute silently.
  Reporting 16.2800 instead of 16.3657 hides those errors.

**Language consequence.** Require a traceable measurement definition and
sample context. Keep the mapping from a process occurrence to evidence
reviewable across revisions. Leave decisions about calibration, period
selection, missing data and pooling with the analyst. This trial used
existing evidence plus an external method-change record. It offers no
reason to add a general coverage field or require automatic bridging at YB.

## Reproduce

[Saved results](mixed_evidence.json) include the control mean for each
policy's cases and the individual errors. Use the pinned sibling checkout
from the [measurement scope trial](measurement_scope.md).

```sh
.venv/bin/python -m scripts.studies.mixed_evidence ../lss4py | cmp - scripts/experiments/miniflo/mixed_evidence.json
.venv/bin/python -m scripts.studies.mixed_evidence ../lss4py --cases
.venv/bin/python -m pytest -n 0 -q tests/unit/test_mixed_evidence.py
```
