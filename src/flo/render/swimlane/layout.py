"""Swimlane-owned ELK request construction and layout adapter."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from flo.process.ir.models import IR
from flo.process.ir.schema_projection import ir_to_schema_dict

from ..layout_core.elk import execute_elk_layout
from ..layout_core.elk_contracts import ElkDirection, ElkLayoutRequest, ElkSerialization
from ..layout_core.elk_runtime import run_elkjs_layout
from ..layout_core.elk_support import (
    extract_nodes_and_edges,
    ordered_edges,
    ordered_nodes,
    project_parent_only_subprocess_view,
)
from ..layout_core.elk_validation import validate_elk_request_namespaces
from ..layout_core.lane_support import (
    GENERATED_LANE_IDS,
    generated_lane_ids,
    lane_specs,
)
from ..layout_core.models import LayoutResult
from ..options import RenderOptions
from .labels import NODE_FONT_PX, NODE_LINE_PX, node_label_lines


def build_swimlane_elk_layout_request(
    process: dict[str, Any] | Any, options: RenderOptions | None = None
) -> ElkLayoutRequest:
    """Build an ELK request for the swimlane renderer."""
    render_options = options or RenderOptions(diagram="swimlane")
    if render_options.diagram != "swimlane":
        raise ValueError("Swimlane ELK request builder requires diagram='swimlane'.")

    if isinstance(process, IR):
        process = ir_to_schema_dict(process)
    nodes, edges = extract_nodes_and_edges(process)
    if render_options.subprocess_view == "parent_only":
        nodes, edges = project_parent_only_subprocess_view(nodes, edges)

    direction = _elk_direction(render_options)
    request = ElkLayoutRequest(
        diagram="swimlane",
        direction=direction,
        lanes=lane_specs(process=process, nodes=nodes),
        nodes=ordered_nodes(
            nodes, options=render_options, size_resolver=_swimlane_node_size
        ),
        edges=ordered_edges(
            edges,
            node_kinds=_node_kind_map(nodes),
        ),
        strict_diagnostics=render_options.layout_fit == "fit-strict",
        serialization=ElkSerialization(
            root_options={
                "elk.algorithm": "layered",
                "elk.direction": direction,
                "elk.edgeRouting": "ORTHOGONAL",
                "elk.partitioning.activate": "true",
                "elk.hierarchyHandling": "INCLUDE_CHILDREN",
            }
        ),
    )
    validate_elk_request_namespaces(
        request,
        reserved_ids=GENERATED_LANE_IDS,
        synthetic_lane_ids=generated_lane_ids(request),
    )
    return request


def layout_swimlane_with_elk(
    process: dict[str, Any] | Any,
    *,
    engine: Callable[[dict[str, Any]], dict[str, Any]] | None = None,
    options: RenderOptions | None = None,
) -> LayoutResult:
    """Return intermediate SWIMLANE engine geometry, not a complete artifact.

    This layout-only diagnostic API neither prepares standalone viewport budgets
    nor emits SVG. Artifact consumers use ``flo.render.render_execution``.
    """
    render_options = options or RenderOptions(diagram="swimlane")
    if render_options.diagram != "swimlane":
        raise ValueError("Swimlane ELK adapter requires diagram='swimlane'.")

    request = build_swimlane_elk_layout_request(process, options=render_options)
    result = execute_elk_layout(request, engine=engine or run_elkjs_layout)
    return result


def _node_kind_map(nodes: list[dict[str, Any]]) -> dict[str, str]:
    return {
        str(node.get("id") or ""): str(node.get("kind") or "task")
        for node in nodes
        if str(node.get("id") or "")
    }


def _swimlane_node_size(
    node: dict[str, Any], options: RenderOptions
) -> tuple[int, int]:
    kind = str(node.get("kind") or "task").lower()
    lines = node_label_lines(str(node.get("name") or node.get("id") or ""), kind)
    scale = options.resolved_theme.typography_scale
    label_width = max(map(len, lines)) * NODE_FONT_PX
    # At mid-height a triangular queue has half of its top-edge width.
    width = max(140, 24 + label_width * (2 if kind == "queue" else 1))
    height = max(52, 20 + len(lines) * NODE_LINE_PX)
    return round(width * scale), round(height * scale)


def _elk_direction(options: RenderOptions) -> ElkDirection:
    return "DOWN" if options.orientation == "tb" else "RIGHT"


__all__ = ["build_swimlane_elk_layout_request", "layout_swimlane_with_elk"]
