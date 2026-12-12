"""Verify the local QuickJS-NG runtime through the CLI."""

import json
import shutil
from pathlib import Path
from typing import Any

from flo.app.cli import main
from flo.render.layout_core import elk_runtime

REFERENCE = Path(__file__).resolve().parents[2] / "examples" / "reference"


def test_quickjs_cli_timeout_leaves_no_svg_and_can_render_again(
    tmp_path, monkeypatch, capsys
):
    worker = elk_runtime._QUICKJS_SCRIPT
    shutil.copyfile(worker, tmp_path / worker.name)
    vendor = tmp_path / "vendor"
    vendor.mkdir()
    (vendor / "elk.bundled.js").write_text("for (;;) {}", encoding="utf-8")
    original_run = elk_runtime.subprocess.run

    def run_with_short_timeout(*args: Any, **kwargs: Any):
        kwargs["timeout"] = 0.5
        return original_run(*args, **kwargs)

    path = tmp_path / "render.svg"
    args = [
        "render",
        str(REFERENCE / "linear.flo"),
        "--diagnostics-format",
        "json",
        "--render-to",
        str(path),
    ]
    monkeypatch.setenv("PATH", str(tmp_path))
    with monkeypatch.context() as patch:
        patch.setattr(elk_runtime, "_QUICKJS_SCRIPT", tmp_path / worker.name)
        patch.setattr(elk_runtime.subprocess, "run", run_with_short_timeout)
        assert main(args) != 0
    diagnostics = json.loads(capsys.readouterr().err)
    assert diagnostics["error_count"] == 1
    assert "timed out" in diagnostics["diagnostics"][0]["message"]
    assert not path.exists()

    assert main(args) == 0
    assert path.read_text(encoding="utf-8").startswith("<svg")
