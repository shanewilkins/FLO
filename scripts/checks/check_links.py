"""Check local Markdown links and design artifact paths in the Git checkout."""

import os
import re
import shutil
import subprocess
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[2]
LINK = re.compile(r"\]\(\s*(?:<([^>]+)>|([^\s)]+))")
ARTIFACT = re.compile(r"`([\w./-]+\.(?:json|md))`")


def missing_links(source: Path, content: str, tracked: set[Path]):
    """Resolve inline links relative to their document and artifact paths from root."""
    for number, line in enumerate(content.splitlines(), 1):
        for match in LINK.finditer(line):
            raw = match[1] or match[2]
            if "{{" in raw:
                continue
            url = urlsplit(raw)
            if url.scheme or url.netloc or not url.path:
                continue
            path = unquote(url.path)
            target = Path(os.path.normpath(source.parent / path))
            if target not in tracked:
                yield f"{source}:{number}: missing local target {path}"
        if source.is_relative_to("docs/design") and not source.is_relative_to(
            "docs/design/history"
        ):
            for artifact in ARTIFACT.findall(line):
                if artifact.startswith("docs/design/"):
                    target = Path(artifact)
                elif source == Path(
                    "docs/design/README.md"
                ) and not artifact.startswith("docs/"):
                    target = source.parent / artifact
                else:
                    continue
                if target not in tracked:
                    yield f"{source}:{number}: missing design artifact {artifact}"


def main() -> int:
    """Fail on missing files, including broken references in new documents."""
    git = shutil.which("git")
    if not git:
        raise SystemExit("Git is required for link validation")
    raw = subprocess.check_output(  # noqa: S603 - fixed Git arguments
        [git, "ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=ROOT
    )
    files = {
        Path(os.fsdecode(p))
        for p in raw.split(b"\0")
        if p and (ROOT / os.fsdecode(p)).is_file()
    }
    targets = files | {parent for path in files for parent in path.parents}
    errors = [
        error
        for path in sorted(files)
        if path.suffix.lower() == ".md"
        for error in missing_links(
            path, (ROOT / path).read_text(encoding="utf-8"), targets
        )
    ]
    for error in errors:
        print(error)
    return int(bool(errors))


if __name__ == "__main__":
    raise SystemExit(main())
