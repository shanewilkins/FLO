"""Verify released guidance, schema parity and acceptance evidence."""

import argparse
import re
from collections.abc import Iterator
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


def evidence_errors(root: Path) -> Iterator[str]:
    """Resolve issue evidence against the tests it cites."""
    for issue in (root / ".roadmap/issues").rglob("*.md"):
        for number, line in enumerate(issue.read_text().splitlines(), 1):
            if not line.startswith("- Evidence `"):
                continue
            match = re.fullmatch(r"- Evidence `(tests/[\w/]+\.py)::(test_\w+)`", line)
            if match:
                path, symbol = match.groups()
                test = root / path
                if test.is_file() and re.search(
                    rf"^def {symbol}\(", test.read_text(), re.MULTILINE
                ):
                    continue
            yield f"{issue}:{number}: invalid test evidence {line}"


def check(root: Path) -> Iterator[str]:
    """Check invariants shared by documentation and distribution."""
    for path in [root / "README.md", root / "docs/user_guide.md"]:
        if re.search(r"uv run flo render[^\n]*--diagram flowchart", path.read_text()):
            yield f"{path}: active workflow invokes removed flowchart"
    schema = root / "schema/flo_trace.json"
    packaged = root / "src/flo/process/schema/flo_trace.json"
    if schema.read_bytes() != packaged.read_bytes():
        yield "flo_trace.json: root and packaged schema copies differ"
    yield from evidence_errors(root)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--strict", action="store_true", help="fail on warnings")
    args = parser.parse_args()
    warnings = list(check(ROOT))
    for warning in warnings:
        print(warning)
    raise SystemExit(int(args.strict and bool(warnings)))
