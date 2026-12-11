"""Minimal direct-SVG swimlane renderer backed by ELK layout."""

from __future__ import annotations

from typing import Any

from .._artifact import RenderArtifact
from .._diagnostics import (
    serialize_render_diagnostics,
    serialize_render_diagnostics_report,
)
from .._execution import GeometryObserver, SceneObserver
from .._svg_theme import apply_svg_typography
from ..layout_core.elk import execute_elk_layout
from ..layout_core.elk_contracts import ElkLayoutRequest
from ..layout_core.elk_runtime import run_elkjs_layout
from ..layout_core.models import LayoutResult
from ..layout_core.trace import LayoutObserver
from ..options import RenderOptions
from ..shared.evidence import evidence_lines, evidence_svg
from ..shared.process_map_nodes import ProcessMapNode, emit_process_node
from ..shared.svg import SVG_ACCESSIBILITY_ATTRIBUTES, svg_accessibility_elements
from .layout import build_swimlane_elk_layout_request
from .primitives import (
    edge_svg,
    lane_label_svg,
    lane_svg,
    svg_defs,
)

_PADDING = 24.0


def render_swimlane_svg_artifact(
    process: dict[str, Any] | Any,
    options: RenderOptions,
    *,
    layout_observer: LayoutObserver | None = None,
    geometry_observer: GeometryObserver | None = None,
    scene_observer: SceneObserver | None = None,
) -> tuple[RenderArtifact, None]:
    """Render a standalone SVG swimlane diagram using ELK layout."""
    request = build_swimlane_elk_layout_request(process, options=options)
    if layout_observer is None:
        result = execute_elk_layout(request, engine=run_elkjs_layout)
    else:
        result = execute_elk_layout(
            request, engine=run_elkjs_layout, observer=layout_observer
        )
    return render_swimlane_svg_artifact_from_layout(
        process=process, options=options, request=request, result=result
    )


def render_swimlane_svg_artifact_from_layout(
    *,
    process: Any,
    options: RenderOptions,
    request: ElkLayoutRequest,
    result: LayoutResult,
) -> tuple[RenderArtifact, None]:
    """Emit swimlane SVG from normalized layout geometry."""
    diagnostics_report = result.diagnostics_report(
        diagram="swimlane",
        backend="svg",
        artifact_kind="svg",
        strict=options.layout_fit == "fit-strict",
    )
    width = max(1.0, result.canvas_bounds.width_px + (_PADDING * 2.0))
    height = max(1.0, result.canvas_bounds.height_px + (_PADDING * 2.0))

    evidence = evidence_lines(process, width, options)
    diagram_height = height
    if evidence:
        height += 24 + 16 * len(evidence)

    parts = [
        (
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:.0f}" '
            f'height="{height:.0f}" viewBox="0 0 {width:.0f} {height:.0f}" '
            'data-flo-artifact-kind="svg" data-flo-backend="svg" '
            'data-flo-diagram="swimlane" data-flo-layout-engine="elk" '
            f"{SVG_ACCESSIBILITY_ATTRIBUTES}>"
        ),
        *svg_accessibility_elements(process, diagram_name="swimlane"),
        f'<rect width="100%" height="100%" fill="{options.resolved_theme.canvas_background}" />',
        f'<g transform="translate({_PADDING:.1f},{_PADDING:.1f})">',
    ]
    parts[1:1] = svg_defs(options)

    for lane in result.lanes:
        parts.extend(lane_svg(lane, options))

    for edge_key in sorted(result.edge_paths.keys()):
        edge_parts, _annotation_bounds = edge_svg(
            edge_path=result.edge_paths[edge_key],
            canvas_bounds=result.canvas_bounds,
            options=options,
        )
        parts.extend(edge_parts)

    parts.extend(lane_label_svg(lane, options) for lane in result.lanes)

    for node in request.nodes:
        bounds = result.bounds_for(node.id)
        if bounds is None:
            continue
        if not isinstance(node, ProcessMapNode):
            raise TypeError(
                f"Swimlane node {node.id!r} requires a measured presentation."
            )
        parts.extend(
            emit_process_node(
                node_id=node.id,
                kind=str(node.kind or "task").lower(),
                face=node.face,
                accessible_label=node.label,
                x=bounds.x_px,
                y=bounds.y_px,
                width=bounds.width_px,
                height=bounds.height_px,
            )
        )

    parts.append("</g>")
    parts.extend(evidence_svg(evidence, diagram_height, options))
    parts.append("</svg>")
    return (
        RenderArtifact(
            kind="svg",
            content=apply_svg_typography("\n".join(parts), options),
            backend="svg",
            metadata={
                "render_diagnostics": serialize_render_diagnostics(result.diagnostics),
                "render_diagnostics_report": serialize_render_diagnostics_report(
                    diagnostics_report
                ),
            },
        ),
        None,
    )
