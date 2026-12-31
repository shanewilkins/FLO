# Renderer goldens

The [SPPM corpus](../../docs/engineering/rendering.md#standard-process-procedure-map-sppm) has its own regeneration workflow.
The commands below regenerate the Yellow Belt swimlane and spaghetti SVGs from
the root of this repository. Review the rendered SVGs and their diffs before
updating the checked-in files.

The swimlane uses a snapshot of the course's Riverside AP17 intake model at
revision 1.1. It covers declared lane names, the document-request handoff,
a completeness decision, and the dashed return to review in both orientations.
The cookie process uses one floor boundary for its spaghetti views. The
combined view exercises material and worker routes sharing a leg.

```sh
uv run --locked flo render examples/reference/riverside/ap17-intake.flo \
  --diagram swimlane --theme print --orientation lr \
  --render-to tests/golden/swimlane/riverside-ap17-lr.svg

uv run --locked flo render examples/reference/riverside/ap17-intake.flo \
  --diagram swimlane --theme print --orientation tb \
  --layout-width 7.5in --layout-height 10in --layout-fit fit-strict \
  --typography-scale 0.75 --render-to tests/golden/swimlane/riverside-ap17-print.svg

uv run --locked flo render examples/reference/chocolate_chip_cookies_spaghetti.flo \
  --diagram spaghetti --theme print --spaghetti-channel material \
  --spaghetti-strict-spatial --render-to tests/golden/spaghetti/cookies-material.svg

uv run --locked flo render examples/reference/chocolate_chip_cookies_spaghetti.flo \
  --diagram spaghetti --theme print --spaghetti-channel people \
  --spaghetti-people-mode worker --spaghetti-strict-spatial \
  --render-to tests/golden/spaghetti/cookies-people-worker.svg

uv run --locked flo render examples/reference/chocolate_chip_cookies_spaghetti.flo \
  --diagram spaghetti --theme print --spaghetti-channel both \
  --spaghetti-people-mode worker --spaghetti-strict-spatial \
  --render-to tests/golden/spaghetti/cookies-combined.svg

uv run --locked pytest tests/integration/test_renderer_goldens.py
```
