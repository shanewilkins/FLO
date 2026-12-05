"""Compare maintained Yellow Belt renderers against reviewed SVG artifacts."""

from pathlib import Path

import pytest
from click.testing import CliRunner
from mpi_theme.fonts import get_fonts
from mpi_theme.presentation import tokens

from flo.app.cli import cli

ROOT = Path(__file__).resolve().parents[2]
REFERENCES = ROOT / "examples" / "reference"
GOLDENS = ROOT / "tests" / "golden"


@pytest.mark.parametrize(
    ("source", "golden", "options"),
    [
        (
            "riverside/ap17-intake.flo",
            "swimlane/riverside-ap17-lr.svg",
            ("--diagram", "swimlane", "--theme", "print", "--orientation", "lr"),
        ),
        (
            "riverside/ap17-intake.flo",
            "swimlane/riverside-ap17-print.svg",
            (
                "--diagram",
                "swimlane",
                "--theme",
                "print",
                "--orientation",
                "tb",
                "--layout-width",
                "7.5in",
                "--layout-height",
                "10in",
                "--layout-fit",
                "fit-strict",
                "--typography-scale",
                "0.75",
            ),
        ),
        (
            "chocolate_chip_cookies_spaghetti.flo",
            "spaghetti/cookies-material.svg",
            (
                "--diagram",
                "spaghetti",
                "--theme",
                "print",
                "--spaghetti-channel",
                "material",
                "--spaghetti-strict-spatial",
            ),
        ),
        (
            "chocolate_chip_cookies_spaghetti.flo",
            "spaghetti/cookies-people-worker.svg",
            (
                "--diagram",
                "spaghetti",
                "--theme",
                "print",
                "--spaghetti-channel",
                "people",
                "--spaghetti-people-mode",
                "worker",
                "--spaghetti-strict-spatial",
            ),
        ),
        (
            "chocolate_chip_cookies_spaghetti.flo",
            "spaghetti/cookies-combined.svg",
            (
                "--diagram",
                "spaghetti",
                "--theme",
                "print",
                "--spaghetti-channel",
                "both",
                "--spaghetti-people-mode",
                "worker",
                "--spaghetti-strict-spatial",
            ),
        ),
    ],
)
def test_render_matches_reviewed_svg(source, golden, options, tmp_path):
    output = tmp_path / "render.svg"
    result = CliRunner().invoke(
        cli, ["render", str(REFERENCES / source), *options, "--render-to", str(output)]
    )

    assert result.exit_code == 0, result.output
    assert output.read_bytes() == (GOLDENS / golden).read_bytes()


@pytest.mark.parametrize(
    ("diagram", "source", "color_tokens"),
    [
        ("swimlane", "riverside/ap17-intake.flo", ("canvas", "info", "danger")),
        (
            "spaghetti",
            "chocolate_chip_cookies_spaghetti.flo",
            ("canvas", "primary", "warning"),
        ),
    ],
)
def test_mpi_theme_values_reach_the_rendered_svg(
    diagram, source, color_tokens, tmp_path
):
    output = tmp_path / "mpi.svg"
    result = CliRunner().invoke(
        cli,
        [
            "render",
            str(REFERENCES / source),
            "--diagram",
            diagram,
            "--theme",
            "mpi-lms",
            "--render-to",
            str(output),
        ],
    )

    assert result.exit_code == 0, result.output
    svg = output.read_text()
    assert f'font-family="{get_fonts().serif},' in svg
    for name in color_tokens:
        assert tokens()[f"--mpi-{name}"].upper() in svg
