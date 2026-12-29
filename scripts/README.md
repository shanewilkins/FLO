# Repository tools

Run commands from the repository root using the locked environment.

| Directory | Purpose | Example |
| --- | --- | --- |
| [architecture](architecture/) | Check dependency boundaries and reproduce traces | `uv run --locked python scripts/architecture/architecture_boundaries.py` |
| [checks](checks/) | Validate documentation, schemas, and SVG output | `uv run --locked python scripts/checks/check_links.py` |
| [experiments](experiments/) | Explore language and authoring alternatives | `uv run --locked python scripts/experiments/language_economy.py` |
| [release](release/) | Prepare assets and verify distributions | `uv run --locked python scripts/release/check_release_artifacts.py dist/*.whl dist/*.tar.gz` |
| [rendering](rendering/) | Build reference renders and check layout drift | `uv run --locked python scripts/rendering/check_sppm_baseline_drift.py` |
| [studies](studies/) | Reproduce semantic studies | `uv run --locked python -m scripts.studies.composition_study` |

## Housekeeping

Preview cache and coverage cleanup with `uv run --locked python scripts/clean.py`.
Append `--apply` to remove the listed outputs. Run this between test runs.
Review release environments and evidence under `.tmp/` separately. Cleanup
leaves those files, distributions, local notes, and Roadmap data in place.
