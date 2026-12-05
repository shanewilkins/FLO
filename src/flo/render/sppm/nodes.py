"""Standalone SPPM node SVG helper."""

from __future__ import annotations

from typing import Any

from ..options import RenderOptions
from ..shared.process_map_nodes import emit_process_node, measure_process_map_node


def _node_svg(
    *,
    node: Any,
    raw_node: dict[str, Any],
    options: RenderOptions,
    x: float,
    y: float,
    width: float,
    height: float,
) -> list[str]:
    kind = str(node.kind or "task").lower()
    _, _, face = measure_process_map_node(
        node_id=str(node.id),
        kind=kind,
        label=str(node.label or node.id),
        raw=raw_node,
        options=options,
        drawing_size=(width, height),
    )
    return emit_process_node(
        node_id=str(node.id),
        kind=kind,
        face=face,
        x=x,
        y=y,
        width=width,
        height=height,
    )
