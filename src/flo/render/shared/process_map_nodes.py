"""Measured process-map nodes consumed by layout and SVG emission."""

from __future__ import annotations

from dataclasses import dataclass
from html import escape
from typing import Any

from ..layout_core.elk_contracts import ElkLayoutNode
from ..layout_core.elk_support import (
    extract_nodes_and_edges,
    project_parent_only_subprocess_view,
)
from ..options import RenderOptions
from .entities import project_entity_names
from .node_content import build_sppm_node_content, measure_node_content
from .node_waiting import project_waiting_evidence
from .process_nodes import (
    ProcessNodeAppearance,
    append_process_node_shape,
    process_node_appearance,
)
from .task_card import build_sppm_task_card_layout


@dataclass(frozen=True)
class NodeText:
    """One text block with a baseline relative to its node's top-left corner."""

    lines: tuple[str, ...]
    x: float
    y: float
    gap: float
    size: int
    weight: str
    anchor: str
    fill: str


@dataclass(frozen=True)
class ProcessNodeFace:
    """Measured shape and positioned text for one process-map node."""

    kind: str
    appearance: ProcessNodeAppearance
    surface_fill: str
    header_height: float | None
    title: NodeText
    detail: NodeText | None


@dataclass(frozen=True, kw_only=True)
class ProcessMapNode(ElkLayoutNode):
    """A sized ELK node that retains its final presentation for the renderer."""

    face: ProcessNodeFace


def project_process_map_graph(
    process: Any, options: RenderOptions
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """Resolve presentation labels and waiting evidence before measuring nodes."""
    nodes, edges = extract_nodes_and_edges(process)
    nodes = project_entity_names(project_waiting_evidence(nodes), process)
    if options.subprocess_view == "parent_only":
        return project_parent_only_subprocess_view(nodes, edges)
    return nodes, edges


def measure_process_map_nodes(
    nodes: list[dict[str, Any]], options: RenderOptions
) -> tuple[ProcessMapNode, ...]:
    """Prepare every visible process-map node in source order."""
    measured = []
    for index, raw in enumerate(nodes):
        node_id = str(raw.get("id") or "")
        if not node_id:
            continue
        kind = str(raw.get("kind") or "")
        label = str(raw.get("name") or node_id)
        width, height, face = measure_process_map_node(
            node_id=node_id,
            kind=kind,
            label=label,
            raw=raw,
            options=options,
        )
        measured.append(
            ProcessMapNode(
                id=node_id,
                label=label,
                kind=kind,
                width_px=width,
                height_px=height,
                lane_id=str(raw.get("lane") or "").strip() or None,
                partition_index=index,
                face=face,
            )
        )
    return tuple(measured)


def measure_process_map_node(
    *,
    node_id: str,
    kind: str,
    label: str,
    raw: dict[str, Any],
    options: RenderOptions,
    drawing_size: tuple[float, float] | None = None,
) -> tuple[int, int, ProcessNodeFace]:
    """Resolve node content, dimensions and label positions in a single pass."""
    kind = str(kind or "task").lower()
    if kind == "wait":
        kind = "queue"
    content = build_sppm_node_content(
        node_id=node_id,
        kind=kind,
        name=label,
        metadata=raw,
        workers=raw.get("performed_by") or [],
        note="",
        options=options,
    )
    size = measure_node_content(kind=kind, content=content, options=options)
    width, height = drawing_size or (size.width_px, size.height_px)
    theme = options.resolved_theme
    scale = theme.typography_scale
    appearance = process_node_appearance(
        kind=kind,
        value_class=raw.get("value_class"),
        theme=theme,
    )
    title_lines = _split_lines((content.title,))
    info_lines = _split_lines(content.info_lines)
    title_count = max(1, len(title_lines))
    center = width / 2
    header_height = None
    detail = None
    if kind in {"decision", "start", "end"}:
        title_y = height / 2 - (title_count - 1) * 8 * scale + 5 * scale
    elif kind == "queue":
        title_y = height * 0.22 + 5 * scale - (title_count - 1) * 8 * scale
        info_y = max(height * 0.58, height * 0.62 - (len(info_lines) - 1) * 6.5 * scale)
        if info_lines:
            detail = NodeText(
                info_lines,
                center,
                info_y,
                13 * scale,
                11,
                "400",
                "middle",
                appearance.info_fill,
            )
    elif kind == "subprocess":
        title_y = 24 * scale
        if info_lines:
            info_y = title_y + title_count * 15 * scale + 6 * scale
            detail = NodeText(
                info_lines,
                center,
                info_y,
                13 * scale,
                11,
                "400",
                "middle",
                appearance.info_fill,
            )
    else:
        title_y = 18 * scale
        header_height = max(28.0, 18.0 + title_count * 16.0) * scale
        if info_lines:
            card = build_sppm_task_card_layout(content)
            info_x = (
                card.gutter_width_px + card.body_padding_px + card.body_text_offset_px
            )
            detail = NodeText(
                info_lines,
                info_x,
                header_height + 18 * scale,
                14 * scale,
                12,
                "400",
                "start",
                appearance.info_fill,
            )
    face = ProcessNodeFace(
        kind,
        appearance,
        theme.role("surface").fill,
        header_height,
        NodeText(
            title_lines,
            center,
            title_y,
            16 * scale,
            14,
            "600",
            "middle",
            appearance.title_fill,
        ),
        detail,
    )
    return size.width_px, size.height_px, face


def _split_lines(lines: tuple[str, ...]) -> tuple[str, ...]:
    return tuple(segment for line in lines for segment in line.split("\n") if segment)


def emit_process_node(
    *,
    node_id: str,
    kind: str,
    face: ProcessNodeFace,
    x: float,
    y: float,
    width: float,
    height: float,
    accessible_label: str | None = None,
) -> list[str]:
    """Draw the supplied shape and text at the assigned node position."""
    label_attr = (
        f' aria-label="{escape(accessible_label, quote=True)}"'
        if accessible_label is not None
        else ""
    )
    parts = [
        f'<g data-node-id="{escape(node_id)}" data-node-kind="{escape(kind)}"{label_attr}>'
    ]
    append_process_node_shape(
        parts=parts,
        kind=face.kind,
        header_height=face.header_height,
        has_detail=face.detail is not None,
        appearance=face.appearance,
        surface_fill=face.surface_fill,
        x=x,
        y=y,
        width=width,
        height=height,
    )
    parts.extend(_emit_text(face.title, x=x, y=y))
    if face.detail is not None:
        parts.extend(_emit_text(face.detail, x=x, y=y))
    parts.append("</g>")
    return parts


def _emit_text(text: NodeText, *, x: float, y: float) -> list[str]:
    baseline = y + text.y
    result = []
    for line in text.lines:
        result.append(
            f'<text x="{x + text.x:.1f}" y="{baseline:.1f}" text-anchor="{text.anchor}" '
            f'font-family="Helvetica" font-size="{text.size}" font-weight="{text.weight}" '
            f'fill="{text.fill}">{escape(line)}</text>'
        )
        baseline += text.gap
    return result
