from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any, cast

import pytest

from flo.app import _resolve_render_options_for_output
from flo.errors import EXIT_USAGE, CLIError
from flo.process.ir.models import IR, Edge, Node
from flo.render._svg_theme import apply_svg_typography, svg_theme_metadata
from flo.render.layout_core.models import LayoutBounds, LayoutLaneFrame, LayoutResult
from flo.render.options import RenderOptions
from flo.render.spaghetti import render_spaghetti_svg_artifact
from flo.render.sppm.nodes import _node_svg
from flo.render.sppm.themes import SPPM_THEMES
from flo.render.swimlane import render_swimlane_svg_artifact
from flo.render.themes import (
    BUILTIN_THEMES,
    ThemeValidationError,
    resolve_render_theme,
    theme_contrast_risks,
)
from flo.render.value_stream import render_value_stream_svg_artifact

_GOLDEN = Path("tests/golden/themes/configured_theme_signatures.json")


def _theme_definitions() -> dict:
    return {
        "book_house": {
            "extends": "default",
            "canvas": {"background": "#F4F0FF"},
            "typography": {
                "font_family": ["Avenir Next", "Arial", "sans-serif"],
                "scale": 1.1,
            },
            "roles": {
                "va": {"fill": "#B8E6C1", "border": "#216E39"},
                "lane": {
                    "fill": "#EEE9FF",
                    "border": "#6D5BD0",
                    "title_text": "#241A5A",
                },
                "material_route": {"border": "#A33A20"},
                "information_route": {"border": "#235789"},
                "location_storage": {"fill": "#FFF0C2", "border": "#9A6700"},
            },
        }
    }


def _options(diagram: str) -> RenderOptions:
    return RenderOptions.from_mapping(
        {"diagram": diagram, "theme": "book_house", "themes": _theme_definitions()}
    )


def test_theme_inheritance_is_partial_and_immutable() -> None:
    theme = resolve_render_theme(
        selected_name="book_house", definitions=_theme_definitions()
    )

    assert theme.canvas_background == "#F4F0FF"
    assert theme.font_family == ("Avenir Next", "Arial", "sans-serif")
    assert theme.role("va").fill == "#B8E6C1"
    assert theme.role("rnva").fill == "#FFF176"
    roles = cast(Any, theme.roles)
    with pytest.raises(TypeError):
        roles["va"] = theme.role("rnva")


@pytest.mark.parametrize(
    ("definitions", "message"),
    [
        (
            {"a": {"extends": "b"}, "b": {"extends": "a"}},
            "Theme inheritance cycle",
        ),
        ({"a": {"extends": "missing"}}, "unknown theme 'missing'"),
        (
            {"a": {"roles": {"invented": {"fill": "#FFFFFF"}}}},
            "not a registered role",
        ),
        (
            {"a": {"typography": {"scale": 2.0}}},
            "must be from 0.75 through 1.5",
        ),
        (
            {"a": {"canvas": {"background": "definitely-not-a-color"}}},
            "must use #RGB",
        ),
    ],
)
def test_theme_validation_reports_actionable_paths(
    definitions: dict, message: str
) -> None:
    with pytest.raises(ThemeValidationError, match=message):
        resolve_render_theme(selected_name="a", definitions=definitions)


def test_legacy_sppm_theme_is_adapted_into_shared_contract() -> None:
    theme = resolve_render_theme(
        selected_name="house",
        legacy_sppm_themes={"house": SPPM_THEMES["flatly"]},
    )

    assert theme.role("va").fill == "#D1F2EB"
    assert theme.canvas_background == "#fffdf8"


def test_direct_overrides_follow_inheritance_without_mutating_the_registry() -> None:
    definitions = _theme_definitions()
    inherited = resolve_render_theme(
        selected_name="book_house", definitions=definitions
    )
    overridden = resolve_render_theme(
        selected_name="book_house",
        definitions=definitions,
        background_color="#123456",
        font_family=["serif"],
        typography_scale=1.25,
    )
    assert overridden.name == inherited.name
    assert overridden.canvas_background == "#123456"
    assert overridden.font_family == ("serif",)
    assert overridden.typography_scale == 1.25
    assert overridden.roles == inherited.roles
    assert (
        resolve_render_theme(selected_name="book_house", definitions=definitions)
        == inherited
    )


def test_direct_overrides_follow_a_non_strict_unknown_name_fallback() -> None:
    overridden = resolve_render_theme(
        selected_name="missing",
        strict_name=False,
        background_color="#123456",
        font_family=["serif"],
        typography_scale=1.25,
    )
    assert overridden.name == "default"
    assert overridden.canvas_background == "#123456"
    assert overridden.font_family == ("serif",)
    assert overridden.typography_scale == 1.25
    assert overridden.roles == BUILTIN_THEMES["default"].roles
    assert resolve_render_theme(selected_name="default") == BUILTIN_THEMES["default"]


@pytest.mark.parametrize(
    "overrides,field",
    [
        ({"background_color": "not-a-color"}, "background_color"),
        ({"font_family": 42}, "font_family"),
        ({"typography_scale": 2}, "typography_scale"),
    ],
)
def test_invalid_direct_overrides_are_not_hidden_by_non_strict_fallback(
    overrides, field
) -> None:
    with pytest.raises(ThemeValidationError, match=field):
        resolve_render_theme(selected_name="missing", strict_name=False, **overrides)


def test_non_strict_selection_still_validates_unselected_definitions() -> None:
    with pytest.raises(ThemeValidationError, match="unknown theme"):
        resolve_render_theme(
            selected_name="default",
            strict_name=False,
            definitions={"unused": {"extends": "missing"}},
        )


def test_builtin_semantic_roles_meet_normal_text_contrast_floor() -> None:
    assert {
        name: theme_contrast_risks(theme) for name, theme in BUILTIN_THEMES.items()
    } == {
        "default": (),
        "mpi-lms": (),
        "flatly": (),
        "print": (),
        "monochrome": (),
    }


def test_mpi_lms_theme_uses_approved_publication_tokens() -> None:
    theme = BUILTIN_THEMES["mpi-lms"]

    assert theme.canvas_background == "#F6F7F5"
    assert theme.font_family == (
        "Linux Libertine",
        "Linux Libertine O",
        "Georgia",
        "serif",
    )
    assert theme.role("surface").fill == "#FFFFFF"
    assert theme.role("surface").title_text == "#1F2933"
    assert theme.role("connector").border == "#5B6870"
    assert theme.role("rework").border == "#A43232"
    assert theme.role("va").fill == "#0B5D5A"
    assert theme.role("rnva").fill == "#8A5A00"
    assert theme.role("nva").fill == "#A43232"
    assert theme.role("decision").fill == "#1D5D88"
    assert theme.role("queue").fill == "#F1F4F3"
    assert theme.role("unknown").border == "#CDD5D5"
    assert theme.role("va").border == "#CDD5D5"
    assert theme.role("rnva").border == "#CDD5D5"
    assert theme.role("nva").border == "#CDD5D5"


def test_mpi_lms_resolved_tokens_are_published_as_svg_metadata() -> None:
    metadata = svg_theme_metadata(RenderOptions(theme="mpi-lms"))

    assert 'id="flo-theme-tokens" data-flo-theme="mpi-lms"' in metadata
    assert '"background":"#F6F7F5"' in metadata
    assert (
        '"font_family":["Linux Libertine","Linux Libertine O","Georgia","serif"]'
        in metadata
    )
    assert '"fill":"#0B5D5A"' in metadata


def test_invalid_shared_theme_is_a_usage_stage_cli_error() -> None:
    with pytest.raises(CLIError) as caught:
        _resolve_render_options_for_output(
            resolved_options={"theme": "missing"}, output_format="svg"
        )

    assert caught.value.code == EXIT_USAGE
    assert caught.value.error_stage == "option_validation"
    assert "Unknown render theme 'missing'" in str(caught.value)


def test_print_output_profile_selects_theme_below_explicit_selection() -> None:
    profiled = RenderOptions.from_mapping(
        {"diagram": "sppm", "sppm_output_profile": "print"}
    )
    explicit = RenderOptions.from_mapping(
        {
            "diagram": "sppm",
            "sppm_output_profile": "print",
            "theme": "flatly",
        }
    )

    assert profiled.resolved_theme.name == "print"
    assert explicit.resolved_theme.name == "flatly"


def test_configured_theme_cross_renderer_golden(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    def fake_layout(_request, *, engine):
        return LayoutResult(
            orientation="lr",
            canvas_bounds=LayoutBounds(0, 0, 220, 100),
            lanes=(
                LayoutLaneFrame(
                    id="ops",
                    label="Operations",
                    bounds=LayoutBounds(0, 0, 220, 100),
                    node_ids=("work",),
                ),
            ),
            node_bounds={"work": LayoutBounds(50, 25, 120, 52)},
            edge_paths={},
            diagnostics=(),
        )

    monkeypatch.setattr("flo.render.swimlane.renderer.execute_elk_layout", fake_layout)
    swimlane_process = {
        "lanes": [{"id": "ops", "name": "Operations"}],
        "nodes": [
            {
                "id": "work",
                "kind": "task",
                "name": "Do work",
                "lane": "ops",
                "value_class": "VA",
            }
        ],
        "edges": [],
    }
    swimlane, _ = render_swimlane_svg_artifact(swimlane_process, _options("swimlane"))
    swimlane_rerun, _ = render_swimlane_svg_artifact(
        swimlane_process, _options("swimlane")
    )

    spaghetti_process = {
        "nodes": [
            {
                "id": "pick",
                "kind": "task",
                "name": "Pick",
                "location": "store",
                "produces": ["part"],
            },
            {
                "id": "use",
                "kind": "task",
                "name": "Use",
                "location": "bench",
                "consumes": ["part"],
            },
        ],
        "edges": [{"source": "pick", "target": "use"}],
        "process": {
            "items": [{"id": "part", "name": "Part", "kind": "material"}],
            "locations": [
                {
                    "id": "store",
                    "name": "Store",
                    "kind": "storage",
                    "spatial": {"x": 0, "y": 0},
                },
                {
                    "id": "bench",
                    "name": "Bench",
                    "kind": "processing",
                    "spatial": {"x": 2, "y": 0},
                },
            ],
        },
    }
    spaghetti, _ = render_spaghetti_svg_artifact(
        spaghetti_process, _options("spaghetti")
    )
    spaghetti_rerun, _ = render_spaghetti_svg_artifact(
        spaghetti_process, _options("spaghetti")
    )

    sppm_options = _options("sppm")
    sppm = apply_svg_typography(
        "\n".join(
            _node_svg(
                node=SimpleNamespace(id="work", kind="task", label="Do work"),
                raw_node={"value_class": "VA"},
                options=sppm_options,
                x=0,
                y=0,
                width=180,
                height=92,
            )
        ),
        sppm_options,
    )
    sppm_rerun = apply_svg_typography(
        "\n".join(
            _node_svg(
                node=SimpleNamespace(id="work", kind="task", label="Do work"),
                raw_node={"value_class": "VA"},
                options=_options("sppm"),
                x=0,
                y=0,
                width=180,
                height=92,
            )
        ),
        _options("sppm"),
    )

    assert swimlane.content == swimlane_rerun.content
    assert spaghetti.content == spaghetti_rerun.content
    assert sppm == sppm_rerun

    value_stream_process = IR(
        name="Themed value stream",
        items=[
            {"id": "order", "name": "Order", "kind": "information"},
            {"id": "part", "name": "Part", "kind": "material"},
        ],
        nodes=[
            Node("start", "start"),
            Node(
                "work",
                "task",
                name="Do work",
                consumes=["order", "part"],
            ),
            Node("end", "end"),
        ],
        edges=[Edge("start", "work"), Edge("work", "end")],
    )
    value_stream, _ = render_value_stream_svg_artifact(
        value_stream_process, _options("value_stream")
    )
    value_stream_rerun, _ = render_value_stream_svg_artifact(
        value_stream_process, _options("value_stream")
    )

    assert value_stream.content == value_stream_rerun.content

    signature = {
        "spaghetti": {
            "background": 'width="100%" height="100%" fill="#F4F0FF"'
            in spaghetti.content,
            "font": 'font-family="Avenir Next, Arial, sans-serif"' in spaghetti.content,
            "font_size": 'font-size="15.4"' in spaghetti.content,
            "material_route": 'stroke="#A33A20"' in spaghetti.content,
            "storage": 'fill="#FFF0C2" stroke="#9A6700"' in spaghetti.content,
        },
        "sppm": {
            "font": 'font-family="Avenir Next, Arial, sans-serif"' in sppm,
            "font_size": 'font-size="15.4"' in sppm,
            "va": 'fill="#B8E6C1"' in sppm and 'stroke="#216E39"' in sppm,
        },
        "swimlane": {
            "background": 'width="100%" height="100%" fill="#F4F0FF"'
            in swimlane.content,
            "font": 'font-family="Avenir Next, Arial, sans-serif"' in swimlane.content,
            "font_size": 'font-size="13.2"' in swimlane.content,
            "lane": 'fill="#EEE9FF" stroke="#6D5BD0"' in swimlane.content,
            "va": 'fill="#B8E6C1"' in swimlane.content,
        },
        "value_stream": {
            "background": 'width="100%" height="100%" fill="#F4F0FF"'
            in value_stream.content,
            "font": 'font-family="Avenir Next, Arial, sans-serif"'
            in value_stream.content,
            "information_route": 'stroke="#235789"' in value_stream.content,
            "material_route": 'stroke="#A33A20"' in value_stream.content,
        },
    }
    expected = json.loads(_GOLDEN.read_text(encoding="utf-8"))
    assert signature == expected
