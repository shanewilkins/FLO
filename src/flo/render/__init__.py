"""Renderers package: emit presentation artifacts from canonical IR."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from dataclasses import replace
from typing import Any

from ._artifact import RenderArtifact
from ._execution import FinalScene, RenderExecution, RoutedGeometry
from ._geometry import resolve_svg_geometry
from ._publication import resolve_publication_page_format
from .browser import BrowserElkLayout
from .diagnostics import attach_operation_diagnostics
from .layout_core.elk import finish_elk_layout
from .layout_core.serialization import serialize_elk_layout_request
from .layout_core.trace import ElkLayoutTrace
from .options import RenderOptions
from .registry import prepare_render_options, render_registered
from .sppm.layout import build_sppm_elk_layout_request
from .sppm.publication_artifact import render_sppm_typst_publication_artifact
from .sppm.renderer import render_sppm_svg_artifact_from_layout
from .swimlane.layout import build_swimlane_elk_layout_request
from .swimlane.renderer import render_swimlane_svg_artifact_from_layout
from .themes import BUILTIN_THEMES, RenderTheme, ThemeRole


def render_artifact(
    ir: Any, options: RenderOptions | dict | None = None
) -> RenderArtifact:
    """Render a backend-neutral artifact from canonical IR.

    Callers should depend on this artifact contract rather than any historical
    backend-specific projection. Diagram renderers now emit direct SVG artifacts.
    """
    artifact, _contract = render_artifact_and_contract(ir, options=options)
    return artifact


def render_artifact_and_contract(
    ir: Any, options: RenderOptions | dict | None = None
) -> tuple[RenderArtifact, None]:
    """Render an artifact and return no backend postprocess contract."""
    return render_execution(ir, options).artifact, None


async def render_artifact_async(
    ir: Any,
    options: RenderOptions | dict | None = None,
    *,
    layout_engine: Callable[[dict[str, Any]], Awaitable[dict[str, Any]]],
) -> RenderArtifact:
    """Render SPPM or swimlane SVG with an awaitable ELK JSON transport."""
    render_options = prepare_render_options(_coerce_render_options(options))
    match (render_options.diagram, render_options.backend):
        case ("sppm", "svg"):
            request = build_sppm_elk_layout_request(ir, options=render_options)
            emit = render_sppm_svg_artifact_from_layout
        case ("swimlane", "svg"):
            request = build_swimlane_elk_layout_request(ir, options=render_options)
            emit = render_swimlane_svg_artifact_from_layout
        case _:
            raise ValueError("Async rendering supports SPPM and swimlane SVG.")
    response = await layout_engine(serialize_elk_layout_request(request))
    result = finish_elk_layout(request, response)
    artifact, _ = emit(
        process=ir, options=render_options, request=request, result=result
    )
    return _finish_artifact(artifact, ir, render_options)


def render_execution(
    ir: Any,
    options: RenderOptions | dict | None = None,
    *,
    capture_layout: bool = False,
) -> RenderExecution:
    """Run the production sequence, optionally retaining detached engine stages.

    Stage capture observes the same execution used by ordinary artifact rendering.
    Engine results are intermediate geometry, not the finalized scene contract.
    """
    render_options = prepare_render_options(_coerce_render_options(options))
    stages: list[ElkLayoutTrace] = []
    geometry: list[RoutedGeometry] = []
    scenes: list[FinalScene] = []
    if capture_layout:
        artifact, _ = render_registered(
            ir,
            render_options,
            layout_observer=stages.append,
            geometry_observer=geometry.append,
            scene_observer=scenes.append,
        )
    else:
        artifact, _ = render_registered(ir, render_options)
    return RenderExecution(
        artifact=_finish_artifact(artifact, ir, render_options),
        options=render_options,
        layout_stages=tuple(stages),
        geometry_stages=tuple(geometry),
        scene_stages=tuple(scenes),
    )


def _finish_artifact(
    artifact: RenderArtifact, ir: Any, options: RenderOptions
) -> RenderArtifact:
    return attach_operation_diagnostics(
        resolve_svg_geometry(artifact, options),
        ir,
        diagram=options.diagram,
        strict=options.layout_fit == "fit-strict",
    )


def _coerce_render_options(
    options: RenderOptions | dict | None, force_backend: str | None = None
) -> RenderOptions:
    render_options = (
        options
        if isinstance(options, RenderOptions)
        else RenderOptions.from_mapping(options)
    )
    if force_backend is None or render_options.backend == force_backend:
        return render_options
    return replace(render_options, backend=force_backend)


__all__ = [
    "BUILTIN_THEMES",
    "BrowserElkLayout",
    "RenderArtifact",
    "RenderExecution",
    "RenderOptions",
    "RenderTheme",
    "ThemeRole",
    "render_artifact",
    "render_artifact_and_contract",
    "render_artifact_async",
    "render_execution",
    "render_sppm_typst_publication_artifact",
    "resolve_publication_page_format",
]
