# Riverside teaching journey

## Yellow Belt referral intake

### Chapter 23 · Read the responsibility map

Render the [AP17 intake model](ap17-intake.flo) as a swimlane using the
commands below. Follow the referral from AP17 to Central intake. On the
incomplete-packet branch, follow the request back to AP17 and the return to
Central intake review. The model marks the AP17 response as expected. The
practice worklist would establish who accepted the request.

Print the maps at 100% on US Letter with half-inch margins. The 7.5 × 10 inch
canvas is shared by both views. Run these commands from the repository root
with the FLO checkout environment active.

```sh
model=examples/reference/riverside/ap17-intake.flo
flo render "$model" --diagram swimlane --theme print --orientation tb \
  --layout-width 7.5in --layout-height 10in --layout-fit fit-strict \
  --typography-scale 0.75 --render-to riverside-intake-swimlane.svg
flo render "$model" --diagram sppm --theme print --orientation tb \
  --no-header --no-footer --layout-width 7.5in --layout-height 10in \
  --layout-fit fit-strict --layout-spacing compact --sppm-label-density compact \
  --render-to riverside-intake.svg
flo export "$model" -o riverside-intake.json
```

### Chapter 24 · Validate and repair a model

1. Copy the [first-trace starter](riverside-first-trace.flo) into your
   workspace. Run `flo validate riverside-first-trace.flo`, then render it
   with `flo render riverside-first-trace.flo --render-to riverside-first-trace.svg`.
2. In your copy, change the packet check ID from `packet_check` to
   `referral_order`. Run validation with `--diagnostics-format json` and
   use the reported source location to find the duplicate. Give the packet
   check a distinct ID and validate again.
3. Use the AP17 history for `RV2-0085607` to add a decision, a document
   request, and a return to the packet check. Mark the return transition
   with `rework: {}`. Render and export your repaired model. Compare both
   routes with the worked AP17 model.
4. Find `administrative_completion` in the exported JSON. Match it to
   `admin_complete` event `EV00563340` for `RV2-0085607`, which occurred
   November 11, 2025. Retain both IDs in your Box 3 evidence note.

For the timing exercise, observation `TM-01` for packet `OBS-01` records a
six-minute packet check. Use the observed basis, minutes, and the source
observation ID. Waiting before that check remains unknown. The elapsed time
for an entire referral and the observed duration of one check have different
start and end points.

### Chapter 26 · Carry the evidence into A3 Box 3

Use `notebooks/riverside/box3_summaries_and_displays.py` in the
[Yellow Belt course repository](https://github.com/shanewilkins/mpi-yellow-belt-data)
with the prepared Riverside 2.0.0 initial workspace. Its observation table
keeps one row per eligible referral and retains the earliest completion's
event ID, occurrence date, and recorded date. The cohort includes new
referrals across all specialties ordered January through November 2025 and
visible at the December 31 cutoff. Unresolved referrals stay in the
denominator with a blank elapsed interval. The AP17 model supplies the
illustrated endpoint `administrative_completion` for `admin_complete`.

Check that `RV2-0002006` has an interval of two calendar days. Keep the
observation table and specialty summary with the input manifest, FLO source,
JSON and maps so a teammate can trace the Box 3 result back to its records.

See the [course evidence](https://github.com/shanewilkins/mpi-yellow-belt-data/tree/master/docs/riverside/intake_packet)
for the procedure, event excerpts and timed task observations.

## Synthetic current/proposed comparison

Riverside is a fictional request-review service. A coordinator checks incoming
requests, asks the requester to clarify incomplete requests, and repeats review.
Complete requests need both technical and finance checks in parallel before the
coordinator issues a response. The proposed state uses a shared intake checklist
and review alerts to reduce known waiting; this is a hypothesis to test.

From the repository root, after the development setup in the main README:

```sh
uv run --locked flo validate examples/reference/riverside/current.flo
uv run --locked flo validate examples/reference/riverside/proposed.flo
uv run --locked python examples/reference/riverside/run.py
```

Open `renders/riverside/comparison.html` in a browser. It contains both states,
compact maps, full timing tables and analysis findings. Print to paper or PDF
using A3 portrait at 100% scale, with browser headers/footers disabled. Each map
and evidence table starts a new page. The HTML embeds its SVGs and works offline.
The script also writes individual SVGs, canonical JSON, inspection JSON and
structured diagnostics. To choose a destination, pass `--output PATH`.

Open [riverside.ipynb](riverside.ipynb) for the describe → validate → render →
revise lesson and an intentional selector error with its repair. Use the same
Python environment as FLO; Jupyter/IPython are optional notebook tooling and are
not FLO runtime dependencies. The script requires no notebook packages.

## Evidence conventions

- `current.flo`: invented activity summaries, labeled `basis: simulated` and
  `extensions.riverside.origin: synthetic teaching summary`. Counts of 12
  mainline and 3 clarification activity executions are synthetic, not observed
  Riverside data or unique-request counts. Repeated visits may be included.
- `proposed.flo`: workshop assumptions, labeled `basis: estimated`, with no
  observation count. Known waits are halved; processing and topology stay fixed.
- `evidence.json`: local source summaries keyed by state, step and field. Each
  profile's `evidence_ref` identifies its JSON Pointer. This fixture contains
  supplied summaries, not raw event observations or computed statistics.
- All displayed statistics are means in minutes. `primary` chooses display;
  `analysis_input` independently chooses analysis. Full JSON preserves profiles.
- Missing clarification waiting and setup are unknown and remain omitted.
  The explicitly supplied issue wait of `0 min` remains visible. Never fill an
  unknown with zero. Estimated sample counts are unknown, not zero.
- For actual observations, use `basis: observed`, real counts and units, a
  compatible cohort/window and an identifiable source. FLO validates evidence
  structure, not whether a source is true, available or statistically sound.

## Validation and comparison exercises

1. Read the process description, then locate its roles, handoffs, completeness
   decision, clarification return, parallel split and matching join in the source.
2. Validate. Missing timing is a warning; inspect `missing_fields` in diagnostic
   JSON and collect those measurements or retain the uncertainty. Parallel flow
   is valid but path lead time is unsupported. Neither warning is fixed by zero.
3. Render and compare the same step IDs, statistic and units in both states.
4. Change a selector to `missing`: validation identifies the profile and says
   `primary must reference a named result`. Repair it to `mean`. A missing unit
   must be supplied as `unit: min`; a misspelled edge target must name a declared
   step. The notebook demonstrates the error/repair loop without editing files.
5. Revise proposed assumptions, keep their basis and source honest, then rerun.

End-to-end time remains unavailable. Both checks execute; they are not alternative
routes to add together. Clarification can repeat work. Branch frequencies, repeat
counts and request-level elapsed observations are absent. Declared graph totals
in inspection JSON are inventories, not process elapsed time. No mean, percentile
or savings percentage is inferred by adding step summaries. Measure comparable
request-level start/end observations before claiming an overall improvement.
