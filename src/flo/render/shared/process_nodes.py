"""Shared node appearance and SVG shapes for process-map projections."""

from __future__ import annotations

from dataclasses import dataclass

from flo.process.ir.enums import ProcessValueClass

from ..themes import RenderTheme


@dataclass(frozen=True)
class ProcessNodeAppearance:
    """Theme colors and border treatment for a process-map node."""

    fill: str
    border: str
    title_fill: str
    info_fill: str
    stroke_dasharray: str | None = None


def process_node_appearance(
    *, kind: str, value_class: object, theme: RenderTheme
) -> ProcessNodeAppearance:
    """Resolve a process-map node's semantic theme role."""
    if kind in {"start", "end"}:
        role_name = "start_end"
    elif kind in {"queue", "wait"}:
        role_name = "queue"
    elif kind in {"decision", "subprocess"}:
        role_name = kind
    else:
        try:
            role_name = ProcessValueClass(value_class).value.lower()
        except ValueError:
            role_name = "unknown"
    role = theme.role(role_name)
    dash = "4 4" if kind == "subprocess" else None
    return ProcessNodeAppearance(
        role.fill, role.border, role.title_text, role.detail_text, dash
    )


def append_process_node_shape(
    *,
    parts: list[str],
    kind: str,
    header_height: float | None,
    has_detail: bool,
    appearance: ProcessNodeAppearance,
    surface_fill: str,
    x: float,
    y: float,
    width: float,
    height: float,
) -> None:
    """Draw a process-map node with its measured header region."""
    if kind == "decision":
        cx = x + (width / 2.0)
        cy = y + (height / 2.0)
        parts.append(
            f'<polygon points="{cx:.1f},{y:.1f} {x + width:.1f},{cy:.1f} {cx:.1f},{y + height:.1f} {x:.1f},{cy:.1f}" fill="{appearance.fill}" stroke="{appearance.border}" stroke-width="2" />'
        )
        return
    if kind == "queue":
        cx = x + (width / 2.0)
        split_y = y + (height * 0.35)
        split_inset = width * 0.175
        parts.append(
            f'<polygon data-node-queue-body="true" points="{x:.1f},{y:.1f} {x + width:.1f},{y:.1f} {cx:.1f},{y + height:.1f}" fill="{surface_fill}" stroke="none" />'
        )
        parts.append(
            f'<polygon data-node-queue-color-band="true" points="{x:.1f},{y:.1f} {x + width:.1f},{y:.1f} {x + width - split_inset:.1f},{split_y:.1f} {x + split_inset:.1f},{split_y:.1f}" fill="{appearance.fill}" stroke="none" />'
        )
        parts.append(
            f'<line data-node-queue-divider="true" x1="{x + split_inset:.1f}" y1="{split_y:.1f}" x2="{x + width - split_inset:.1f}" y2="{split_y:.1f}" stroke="{appearance.border}" stroke-width="1" opacity="0.55" />'
        )
        parts.append(
            f'<polygon data-node-queue-outline="true" points="{x:.1f},{y:.1f} {x + width:.1f},{y:.1f} {cx:.1f},{y + height:.1f}" fill="none" stroke="{appearance.border}" stroke-width="2" />'
        )
        return
    if kind == "subprocess":
        cx = x + (width / 2.0)
        cy = y + (height / 2.0)
        rx = width / 2.0
        ry = height / 2.0
        dash_attr = (
            f' stroke-dasharray="{appearance.stroke_dasharray}"'
            if appearance.stroke_dasharray
            else ""
        )
        parts.append(
            f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" fill="{appearance.fill}" stroke="{appearance.border}" stroke-width="2"{dash_attr} />'
        )
        return
    if kind in {"start", "end"}:
        parts.append(
            f'<rect x="{x:.1f}" y="{y:.1f}" width="{width:.1f}" height="{height:.1f}" rx="18" fill="{appearance.fill}" stroke="{appearance.border}" stroke-width="2" />'
        )
        return

    task_surface_fill = "white" if surface_fill == "#FFFFFF" else surface_fill
    parts.append(
        f'<rect x="{x:.1f}" y="{y:.1f}" width="{width:.1f}" height="{height:.1f}" rx="12" fill="{task_surface_fill}" stroke="{appearance.border}" stroke-width="2" />'
    )
    if header_height is None:
        return
    header_radius = min(12.0, width / 2.0, header_height)
    parts.append(
        f'<path data-node-header="top-rounded" d="{_top_rounded_header_path(x=x, y=y, width=width, height=header_height, radius=header_radius)}" fill="{appearance.fill}" stroke="none" />'
    )
    if has_detail:
        parts.append(
            f'<line x1="{x:.1f}" y1="{y + header_height:.1f}" x2="{x + width:.1f}" y2="{y + header_height:.1f}" stroke="{appearance.border}" stroke-width="1" opacity="0.35" />'
        )


def _top_rounded_header_path(
    *, x: float, y: float, width: float, height: float, radius: float
) -> str:
    r = max(0.0, min(radius, width / 2.0, height))
    right = x + width
    bottom = y + height
    return (
        f"M {x + r:.1f} {y:.1f} "
        f"L {right - r:.1f} {y:.1f} "
        f"Q {right:.1f} {y:.1f} {right:.1f} {y + r:.1f} "
        f"L {right:.1f} {bottom:.1f} "
        f"L {x:.1f} {bottom:.1f} "
        f"L {x:.1f} {y + r:.1f} "
        f"Q {x:.1f} {y:.1f} {x + r:.1f} {y:.1f} Z"
    )
