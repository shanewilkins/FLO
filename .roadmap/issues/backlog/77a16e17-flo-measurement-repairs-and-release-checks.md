---
id: 77a16e17
title: FLO measurement repairs and release checks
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

## FLO measurement repairs and release checks

Review the remaining acceptance criteria against the current implementation.
The original planning context below records the baseline at migration.
Adopted language rules take precedence over trial proposals.


**Open work from the cross-repository audit.** This register covers the measurement findings in FLO 0.5.2 (`5eb1e9a`), including issues outside the [Yellow Belt white paper](../../../docs/white_paper.md). It records proposed work. The [current contract](../../../docs/user_guide.md#book-aligned-contract) still governs shipped files. The analytical library findings are in `notes/lss4py_measurement_handoff.md` in the LSS4PY repository.

We used *Modern Process Improvement* (`90d4acc`) as the authority, especially *Building the Map* and *Measuring the Process*. The book uses `book/diagrams/washnfold.flo`. FLO maintains a different [reference example](../../../examples/reference/book_washnfold.flo). Distinguish both from the [estimated laundry example](../../../examples/reference/washnfold.flo). The evidence below comes from checkout tests. All items remain open until implementation and regression evidence are recorded.

## First priority · Stop misleading results in the current release line

### F1. Remove the double count in the reference example

**Reproduction.** Run the following from the FLO checkout. It also works with the book model as the argument to `Path` if that checkout is available.

```python
from pathlib import Path
import flo
from flo.process.analysis import analyze_process_timing
from flo.app.inspect import format_timing_analysis

source = Path("examples/reference/book_washnfold.flo").read_text()
compiled = flo.compile(source)
assert compiled.ok, compiled.diagnostics
print(format_timing_analysis(analyze_process_timing(compiled.value)))
```

The audited output marks timing complete and reports 69,654–70,398 seconds (1,160.9–1,173.3 minutes). Each path adds the 501.7-minute release wait per order to the 500.9-minute Wash wait per load. Both describe time before washing. Removing the load wait in memory reduces each path by exactly 500.9 minutes. The remaining 660-minute ordinary path still mixes populations. The 662.6-minute observed order mean comes from the order records.

**Repair.** Keep all source evidence and its population. Use the order projection for the map. Remove unsupported `analysis_input` selections and explain why the modeled total is unavailable. A reference to the same evidence can prevent an exact duplicate. It cannot turn a per-load observation into a per-order observation. Review the correction profiles too. Five correction occurrences are the observation basis even though those five orders each happened to have one correction.

**Close when** the two source waits remain independently inspectable, neither path adds them, the map gives the basis of the displayed wait, and ordinary and corrected paths preserve their distinct routes. Preserve the 37.9-minute notification wait and the 5.6-minute correction wait exactly once on applicable paths. Keep the 120 checked activity statistics and their evidence traceable. Test the CLI, JSON, SPPM and value-stream outputs. The book’s own map already leaves analysis selectors out.

### F2. Separate the measurements we have from the interval we can explain

[Static timing](../../../src/flo/process/analysis/timing.py) expects processing time on work nodes and wait time on queue/hold nodes. The [current rules](../../../docs/engineering/compiler.md#static-analysis) allow complete coverage when optional components are absent. A serial pair with 30 and 10 minutes of processing, both selected, returned 40 minutes of modeled lead time even with waiting and setup unavailable.

**Repair.** Distinguish available measurements, coverage of the elapsed interval and eligibility for a requested calculation. Preserve a known processing subtotal when coverage is partial. A measured zero, an inapplicable component and an unobserved component need distinguishable explanations. Label any explicit planning assumptions. Keep supplied lead time, modeled lead time and the inventory of durations distinct.

**Close when** missing setup or an uncovered gap cannot silently disappear into a complete elapsed result. A fully accounted serial example with measured zero setup still works. An unselected display profile is identified as such. Check [inspection text](../../../src/flo/app/inspect.py), machine results and every renderer footer against the same decision.

### F3. Prevent invalid path arithmetic

The following probes use a start, two serial tasks and a stop. Each task selects its displayed statistic as `analysis_input`. The present analyzer accepts every row without a comparability warning.

| Inputs | Current modeled minutes | Required distinction |
|---|---:|---|
| Wash 30 per load (65 loads), fold 10 per order (39 orders) | 40 | Need a mapping from loads to orders and an overlap convention |
| Activity medians of 10 and 11 | 21 | The order median needs the distribution of complete intervals |
| Activity P90s of 10 and 11 | 21 | Adding marginal quantiles does not recover the quantile of a sum |

**Repair.** Check the unit followed, observation population, coverage, clock, statistic and overlapping evidence before aggregation. Include parent/child duplication, parallel branches, conditional corrections and repeated visits. A selected value authorizes its use as an input. The requested result still needs justification. Keep explicitly assumed scenario calculations identifiable as such.

**Close when** the probes retain their local values and identify the missing grounds for an order result. A positive control with aligned observations that partition the same interval must reconcile. Keep the existing protections for direct wait references, cycles and unsupported parallel paths. Apply the same rules to [value streams](../../../src/flo/process/analysis/value_stream.py) and the public inspection API.

### F4. Verify the current producer and consumer together

LSS4PY 0.2.4 accepts the book’s pinned FLO 0.5.1. It rejects producer 0.5.2 even though the book export matched the frozen export as parsed JSON. This is a version gate. The order calculations passed on the supported pair.

**Repair and acceptance.** Run the [flat control](../../../scripts/experiments/washnfold/washnfold_control.md) with `--require-compatible` against the actual candidate pair. Coordinate the consumer allowlist with LSS4PY. Test clean installed packages, projection restoration, stale ID rejection and every keyed order before changing course pins. Preserve the frozen 0.5.1 evidence and report the real producer. Keep the mapping between book IDs `stage` and `notify` and FLO example IDs `stage_collection` and `send_notification` explicit.

## Yellow Belt · Correct the language and its interfaces

### F5. Migrate names without reinterpreting observations

| Current field | Meaning to preserve | Yellow Belt destination |
|---|---|---|
| `cycle_time` | Active processing on a unit, P/T | `processing_time` |
| `changeover_time` | Preparation before processing, S/T | `setup_time` |
| `wait_time` | W/T for the identified interval | `wait_time` |
| `lead_time` | L/T over the declared boundary | `lead_time` with clock and scope |

Reserve `cycle_time` for successive completions (C/T) and `changeover_time` for a documented switch (C/O). Neither can be recovered by relabeling P/T or S/T. Update source types, field applicability, IR, validators, generated schemas, selectors, exported profiles, normalized seconds fields, diagnostics, inspection, renderers, CLI, API examples and consumer adapters. Search fixtures, templates and book materials as well as production code.

**Close when** an explicit source and exchange version distinguishes old meanings. A migration preserves values, units, selectors, population, provenance, references and zeroes. Ambiguous versions and conflicting destinations produce actionable diagnostics. Reimporting migrated data preserves its meaning. Document the transition from the [0.5 contract](../../../docs/user_guide.md#book-aligned-contract) and update the book’s Yellow Belt compatibility explanation with the release.

### F6. Preserve boundary and clock information through analysis

The current [profile](../../../src/flo/process/contracts.py) records observation units and evidence but lacks a first-class clock. The published flat model and the new nested language also need a reliable link between a measured visit and its recorded events.

**Repair.** Carry the unit of analysis, local start and stop event identities, definition/use/visit context and clock. Keep the observation mapping and operating calendar with the analysis. Preserve cohort, basis, units, estimator and evidence through expansion, export and restoration. Distinguish elapsed time, cumulative operating readings and local deadlines. A display label alone cannot identify a source event.

**Close when** expanding fulfilment preserves WNF-003’s 12.1 and 178.4 endpoints and 166.3 operating minutes. A six-minute gap before the first visible task stays in the parent interval. A repeated child gets a fresh visit. WNF-016 misses 17:00 despite taking 598.3 operating minutes. WNF-019 takes 682 operating minutes across closing. If a reading could represent either side of a calendar deadline, report uncertainty. Test inclusive cutoffs, a missing observation and an event that has yet to occur separately.

### F7. Preserve statistical meaning and responsibility for analysis

The current percentile result requires a level. Its estimator can be lost. The eligible 21 orders conceal this problem because two methods agree. Across all 39 orders nearest-rank P90 is 1,057.8 and linear P90 is 1,056.44 minutes.

**Repair and acceptance.** Carry the percentile method explicitly and preserve the distinction between a displayed statistic and an analysis input. Keep cohort, denominator and the rule for overlapping work with derived results. Preserve baseline VA, RNVA, NVA, explicit unknown and omitted classification. Retain rework evidence so an analyst can exclude failed attempts as well as corrections under Friday’s convention. Use the [order checks](../../../scripts/experiments/washnfold/washnfold_control.md) to verify five corrections, ten flagged activities, 3,535.3 VA minutes and 25,840.5 operating lead minutes. The cohort PCE is 13.68%. Averaging individual percentages gives 18.96%.

Throughput, time-weighted WIP, completion cadence, population yield and calendar conversion remain analytical capabilities to coordinate with LSS4PY. FLO needs to preserve their inputs and meanings. No new general statistics engine is proposed.

### F8. Reconcile presentation, teaching and documentation

- Review the [manual](../../../docs/user_guide.md#flo-reference-guide), [static analysis terminology](../../../docs/engineering/compiler.md#static-analysis), [SPPM specification](../../../docs/engineering/rendering.md#standard-process-procedure-map-sppm), templates and course commands. Label active processing P/T and setup S/T. Show the clock, population and status of a total wherever readers use it.
- The book’s legend describes RNVA as grey, the default FLO theme uses yellow and the book SVG uses ochre. Keep class labels explicit and coordinate legends with the selected [theme](../../../src/flo/render/themes.py). Check legibility without color.
- In the book SVG some work cards show `?` even when a wait is displayed at its own queue or a measured zero exists in the source CSV. Trace omission, projection and measured zero separately. Verify what the source supplied before changing the renderer.
- Preserve the distinction between the staged package and the readiness message. Carry separate IDs for analytical mappings. Verify both published and migrated book examples by compiling, exporting and rendering them.

## Release sequence

1. Capture the failing examples in tests, correct the reference example and diagnostics, and verify the current package pair. Keep those fixes independent of the breaking parser work.
2. Record the Yellow Belt contract in the language specification and schema. Implement version-aware migration, interval checks and provenance with the consumer adapter.
3. Rerun the current and migrated book workflows against identical evidence. Compare the 39 case identities and fields, the 15 met, six missed and 18 ineligible promises, and all eight activity classifications. Include negative controls for incompatible observations and stale mappings.
4. Attach the tested versions, commands, result comparisons and diagram review to the release record. Update course pins and teaching examples only for a verified pair. Close each item above with its test and implementation references.
