"""Preview or remove disposable FLO caches and coverage reports."""

import argparse
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def outputs(root: Path):
    """Restrict cleanup to known outputs without traversing private workspaces."""
    for name in (
        ".pytest_cache",
        ".ruff_cache",
        ".import_linter_cache",
        ".coverage",
        "coverage.json",
        "coverage.xml",
    ):
        yield root / name
    for folder in ("src", "scripts", "tests"):
        yield from (root / folder).rglob("__pycache__")


def main():
    """Require an explicit flag before removing anything."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--apply", action="store_true", help="remove the listed outputs"
    )
    args = parser.parse_args()
    for path in outputs(ROOT):
        if path.is_symlink() or not path.exists():
            continue
        print(path.relative_to(ROOT))
        if args.apply:
            if path.is_dir():
                shutil.rmtree(path)
            else:
                path.unlink()


if __name__ == "__main__":
    main()
