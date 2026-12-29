"""Keep the smallest declared platform and SVG-consumer matrix in CI."""

import tomllib
from pathlib import Path

from packaging.requirements import Requirement


def _job_section(workflow: str, job: str, next_job: str) -> str:
    return workflow.split(f"  {job}:", 1)[1].split(f"  {next_job}:", 1)[0]


def test_native_render_runtime_is_installed_by_default_and_excluded_from_pyodide():
    project = tomllib.loads(Path("pyproject.toml").read_text(encoding="utf-8"))
    requirements = map(Requirement, project["project"]["dependencies"])
    (runtime,) = [item for item in requirements if item.name == "quickjs-ng"]
    assert runtime.marker is not None
    for platform in ("darwin", "linux"):
        assert runtime.marker.evaluate({"sys_platform": platform, "extra": ""})
    assert not runtime.marker.evaluate({"sys_platform": "emscripten", "extra": ""})


def test_ci_has_macos_wheel_smoke_and_headless_chrome_svg_consumer() -> None:
    workflow = Path(".github/workflows/ci.yml").read_text(encoding="utf-8")

    assert "macos-package-smoke:" in workflow
    assert "runs-on: macos-latest" in workflow
    assert "browser-actions/setup-chrome@" in workflow
    hooks = Path(".pre-commit-config.yaml").read_text(encoding="utf-8")
    assert "scripts/checks/check_svg_accessibility.py" in hooks
    assert "scripts/rendering/check_sppm_geometry.py" in hooks
    assert "pre-commit run --all-files" in workflow
    assert "--headless" in workflow


def test_wheel_smoke_jobs_vendor_elk_before_building() -> None:
    workflow = Path(".github/workflows/ci.yml").read_text(encoding="utf-8")
    sections = (
        _job_section(workflow, "package-smoke", "macos-package-smoke"),
        _job_section(workflow, "macos-package-smoke", "test"),
    )

    for section in sections:
        vendor_index = section.index("python scripts/release/vendor_elkjs.py")
        build_index = section.index("uv build")
        assert vendor_index < build_index
        assert "scripts/release/check_wb_journey.py --flo" in section
        assert (
            "scripts/architecture/architecture_trace.py --installed-python" in section
        )
        assert "--check" in section
