#!/usr/bin/env python3
"""Verify, or refresh with ``--fetch``, the vendored elkjs runtime.

The bundle, browser worker, and license are committed so builds need no network
access and no Node.js or npm. The default run checks those files against the
sha256 digests recorded below. ``--fetch`` downloads the pinned npm tarball,
checks its published sha512 integrity value, and rewrites the files; record the
digests it prints before committing an ELK upgrade.
"""

from __future__ import annotations

import argparse
import base64
import hashlib
import io
import json
import tarfile
import tomllib
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
VENDOR_ROOT = REPO_ROOT / "src" / "flo" / "render" / "layout_core" / "vendor"

ELKJS_VERSION = "0.12.1"
ELKJS_INTEGRITY = "sha512-IhMYKHE4S2vtx0QrhBP3lYOIKDeIiJXBrdq9MGYkuB8ZHqhrBnHNfSUndjXFewrX1CPK8chwq+2NA0K0hliYuw=="
ELKJS_TARBALL_URL = f"https://registry.npmjs.org/elkjs/-/elkjs-{ELKJS_VERSION}.tgz"
ELKJS_SHA256 = {
    "elk.bundled.js": "b1032b7cfd2a57c54c6f0e8369d7665e19a579954f7cd20a6dae28f1912ea0d7",
    "elk-worker.min.js": "dca3a19d9ec37f5634bf5876b4ebd2455c3f43f0d32570136c13c13edaba9bfb",
    "ELKJS_LICENSE.md": "637e81f4a1b6b4079535c499fca05e238cf7605c1ff5b76d60d7da7ce96700c9",
}
_PACKAGE_MEMBERS = {
    "elk.bundled.js": "package/lib/elk.bundled.js",
    "elk-worker.min.js": "package/lib/elk-worker.min.js",
    "ELKJS_LICENSE.md": "package/LICENSE.md",
}


def _download_package() -> dict[str, bytes]:
    """Return the required vendored files from the verified elkjs tarball."""
    with urllib.request.urlopen(ELKJS_TARBALL_URL, timeout=60) as response:
        tarball = response.read()
    algorithm, _, expected = ELKJS_INTEGRITY.partition("-")
    actual = base64.b64encode(hashlib.new(algorithm, tarball).digest()).decode("ascii")
    if actual != expected:
        raise RuntimeError(
            f"elkjs {ELKJS_VERSION} tarball failed integrity verification."
        )
    members: dict[str, bytes] = {}
    with tarfile.open(fileobj=io.BytesIO(tarball), mode="r:gz") as archive:
        for vendored, name in _PACKAGE_MEMBERS.items():
            extracted = archive.extractfile(name)
            if extracted is None:
                raise RuntimeError(f"elkjs {ELKJS_VERSION} tarball lacks {name}.")
            members[vendored] = extracted.read()
    return members


def _check_vendored() -> list[str]:
    """Return problems with the committed vendored files, if any."""
    problems = []
    for name, expected in ELKJS_SHA256.items():
        path = VENDOR_ROOT / name
        if not path.is_file():
            problems.append(f"missing {path.relative_to(REPO_ROOT)}")
        elif hashlib.sha256(path.read_bytes()).hexdigest() != expected:
            problems.append(f"sha256 mismatch for {path.relative_to(REPO_ROOT)}")
    return problems


def main() -> int:
    """Check, or with --fetch refresh, the vendored elkjs runtime."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--fetch",
        action="store_true",
        help="Download the pinned elkjs tarball and rewrite the vendored files.",
    )
    parser.add_argument(
        "--browser-output", type=Path, help="Directory for versioned browser assets."
    )
    args = parser.parse_args()

    if args.fetch:
        VENDOR_ROOT.mkdir(parents=True, exist_ok=True)
        for name, content in _download_package().items():
            (VENDOR_ROOT / name).write_bytes(content)
            print(f"{name} sha256 {hashlib.sha256(content).hexdigest()}")
        print("Record these digests in ELKJS_SHA256 before committing.")
        return 0

    problems = _check_vendored()
    if problems:
        for problem in problems:
            print(f"error: {problem}")
        print("Run with --fetch only for a deliberate elkjs upgrade.")
        return 1
    print(
        f"Verified elkjs {ELKJS_VERSION} runtime in {VENDOR_ROOT.relative_to(REPO_ROOT)}"
    )
    if args.browser_output is not None:
        export_browser_assets(args.browser_output)
    return 0


def export_browser_assets(output: Path) -> None:
    """Export a versioned, self-hostable worker from the committed elkjs files."""
    project = tomllib.loads((REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    flo_version = project["project"]["version"]
    destination = output / f"flo-{flo_version}-elk-{ELKJS_VERSION}"
    assets = {
        name: (VENDOR_ROOT / name).read_bytes()
        for name in ("elk-worker.min.js", "ELKJS_LICENSE.md")
    }
    destination.mkdir(parents=True, exist_ok=True)
    for name, content in assets.items():
        (destination / name).write_bytes(content)
    manifest = {
        "flo_version": flo_version,
        "elk_version": ELKJS_VERSION,
        "worker": "elk-worker.min.js",
        "sha256": {
            name: hashlib.sha256(content).hexdigest()
            for name, content in assets.items()
        },
    }
    (destination / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    print(f"Exported browser assets to {destination}")


if __name__ == "__main__":
    raise SystemExit(main())
