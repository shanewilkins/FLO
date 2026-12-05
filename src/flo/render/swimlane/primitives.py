"""Swimlane-owned SVG presentation primitives."""

from __future__ import annotations

from html import escape
from typing import Any

from .._diagnostics import RenderDiagnostic
from ..layout_core.models import LayoutBounds
from ..options import RenderOptions


def svg_defs(options: RenderOptions) -> list[str]:
    """Return swimlane-specific marker definitions."""
    connector_color = options.resolved_theme.role("connector").border
    rework_color = options.resolved_theme.role("rework").border
    return [
        "<defs>",
        '<marker id="flo-swimlane-arrow" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto" markerUnits="strokeWidth">',
        f'<path d="M0,0 L8,3 L0,6 z" fill="{connector_color}" />',
        "</marker>",
        '<marker id="flo-swimlane-rework-arrow" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto" markerUnits="strokeWidth">',
        f'<path d="M0,0 L8,3 L0,6 z" fill="{rework_color}" />',
        "</marker>",
        "</defs>",
    ]


def lane_svg(lane: Any, options: RenderOptions) -> list[str]:
    """Render one responsibility lane frame."""
    role = options.resolved_theme.role("lane")
    return [
        (
            f'<g data-lane-id="{escape(str(lane.id), quote=True)}" '
            f'aria-label="{escape(str(lane.label), quote=True)}">'
        ),
        f'<rect x="{lane.bounds.x_px:.1f}" y="{lane.bounds.y_px:.1f}" width="{lane.bounds.width_px:.1f}" height="{lane.bounds.height_px:.1f}" fill="{role.fill}" stroke="{role.border}" stroke-width="1" />',
        "</g>",
    ]


def lane_label_svg(lane: Any, options: RenderOptions) -> str:
    """Label each band at the start of the reading axis."""
    theme = options.resolved_theme
    role = theme.role("lane")
    return (
        f'<text x="{lane.bounds.x_px + 8.0:.1f}" y="{lane.bounds.y_px + 16.0:.1f}" '
        f'font-family="Helvetica" font-size="12" font-weight="700" '
        f'fill="{role.title_text}" stroke="{theme.canvas_background}" stroke-width="3" '
        f'paint-order="stroke">{escape(str(lane.label))}</text>'
    )


def edge_svg(
    *,
    edge_path: Any,
    options: RenderOptions,
    canvas_bounds: LayoutBounds | None = None,
    diagnostics: list[RenderDiagnostic] | None = None,
    **_unused: Any,
) -> tuple[list[str], tuple[LayoutBounds, ...]]:
    """Render one routed swimlane transition from normalized layout geometry."""
    del diagnostics
    points = tuple(edge_path.points)
    if len(points) < 2:
        return [], ()
    rework = bool(edge_path.is_rework)
    role = options.resolved_theme.role("rework" if rework else "connector")
    marker_id = "flo-swimlane-rework-arrow" if rework else "flo-swimlane-arrow"
    polyline = " ".join(f"{point.x_px:.1f},{point.y_px:.1f}" for point in points)
    dash = ' stroke-dasharray="7 5"' if rework else ""
    parts = [
        f'<g data-edge-source="{escape(str(edge_path.edge[0]), quote=True)}" data-edge-target="{escape(str(edge_path.edge[1]), quote=True)}" data-edge-kind="{"rework" if rework else "direct"}">',
        f'<polyline points="{polyline}" fill="none" stroke="{role.border}" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" marker-end="url(#{marker_id})"{dash} />',
    ]
    if edge_path.label:
        label_x, label_y = _edge_label_point(edge_path, points=points)
        label = str(edge_path.label)
        half_width = len(label) * 11 * options.resolved_theme.typography_scale / 2.0
        if canvas_bounds is not None:
            half_width = min(half_width, canvas_bounds.width_px / 2.0)
            left = canvas_bounds.x_px + half_width
            right = canvas_bounds.x_px + canvas_bounds.width_px - half_width
            label_x = max(left, min(label_x, right))
        parts.append(
            f'<text x="{label_x:.1f}" y="{label_y - 5.0:.1f}" text-anchor="middle" '
            f'font-family="Helvetica" font-size="11" fill="{role.detail_text}" '
            f'stroke="{options.resolved_theme.canvas_background}" stroke-width="3" '
            f'paint-order="stroke">{escape(label)}</text>'
        )
    parts.append("</g>")
    return parts, ()


def _edge_label_point(
    edge_path: Any, *, points: tuple[Any, ...]
) -> tuple[float, float]:
    label_point = getattr(edge_path, "label_point", None)
    if label_point is not None:
        return float(label_point.x_px), float(label_point.y_px)
    middle = points[len(points) // 2]
    return float(middle.x_px), float(middle.y_px)
