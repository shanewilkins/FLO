"""Assemble a deterministic archive of standalone FLO review artifacts."""

from __future__ import annotations

import json
from collections.abc import Callable, Sequence
from hashlib import sha256
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile, ZipInfo

from flo.app.diagnostics import CommandResult
from flo.diagnostics import DiagnosticReport, diagnostic_report
from flo.errors import EXIT_SUCCESS, EXIT_USAGE, CLIError, RenderError
from flo.process.export import export_ir
from flo.process.ir import IR
from flo.source import SourceComposition


def write_review_bundle(
    ir: IR,
    *,
    destination: Path,
    views: Sequence[str],
    source: str,
    composition: SourceComposition,
    report: DiagnosticReport,
    render_view: Callable[[str], CommandResult],
) -> CommandResult:
    """Render a validated model once per selected view and save its review ZIP."""
    if destination.suffix.lower() != ".zip":
        raise CLIError("Review bundle output requires a .zip path.", code=EXIT_USAGE)
    if destination.exists() or destination.is_symlink():
        raise CLIError(
            f"Bundle destination already exists: {destination}", code=EXIT_USAGE
        )

    model = export_ir(ir)
    files = {
        "model.json": model.encode(),
        "measurements.html": export_ir(ir, {"export": "measurements"}).encode(),
    }
    view_entries = []
    findings = list(report.diagnostics)
    for index, name in enumerate(_selected_views(ir, views), start=1):
        rendered = render_view(name)
        if rendered.exit_code or rendered.report.error_count:
            raise RenderError(f"Bundle view {name!r} failed: {rendered.report.text()}")
        path = f"views/view-{index:02}.svg"
        files[path] = rendered.output.encode()
        view_entries.append(
            {"name": name, "path": path, "diagnostics": rendered.report.as_dict()}
        )
        findings.extend(rendered.report.diagnostics)

    process = json.loads(model)["process"]
    combined = diagnostic_report(findings)
    manifest = {
        "manifest_version": "1.0",
        "flo_version": _flo_version(),
        "model": {key: process.get(key) for key in ("id", "name", "version")},
        "source": {
            "entry": composition.entry_source,
            "includes": composition.included_sources,
            "sha256": sha256(source.encode()).hexdigest(),
        },
        "views": view_entries,
        "artifact_sha256": {
            name: sha256(data).hexdigest() for name, data in files.items()
        },
        "diagnostics": combined.with_source(composition.entry_source).as_dict(),
    }
    files["manifest.json"] = (
        json.dumps(manifest, indent=2, sort_keys=True, allow_nan=False) + "\n"
    ).encode()
    _write_zip(destination, files)
    return CommandResult(EXIT_SUCCESS, "", combined)


def _selected_views(ir: IR, requested: Sequence[str]) -> tuple[str, ...]:
    named = (ir.render_intent or {}).get("views") or {}
    available = tuple(dict.fromkeys(("default", *named)))
    selected = tuple(dict.fromkeys(requested or named or ("default",)))
    for name in selected:
        if name not in available:
            raise CLIError(
                f"Unknown bundle view {name!r}. Available views: {', '.join(available)}.",
                code=EXIT_USAGE,
            )
    return selected


def _write_zip(destination: Path, files: dict[str, bytes]) -> None:
    try:
        with TemporaryDirectory(
            prefix=".flo-bundle-", dir=destination.parent
        ) as staging:
            prepared = Path(staging) / "bundle.zip"
            with ZipFile(prepared, "w") as archive:
                for name, data in sorted(files.items()):
                    entry = ZipInfo(name)
                    entry.create_system = 3
                    entry.external_attr = 0o100644 << 16
                    archive.writestr(entry, data)
            # Publish atomically without replacing a bundle another run just wrote.
            destination.hardlink_to(prepared)
    except OSError as exc:
        raise RenderError(
            f"Could not write review bundle {destination}: {exc}"
        ) from exc


def _flo_version() -> str:
    try:
        return version("flo-lang")
    except PackageNotFoundError:
        return "unknown"
