"""Place ELK flow layers into aligned responsibility bands."""

from __future__ import annotations

from collections import defaultdict
from collections.abc import Iterable
from dataclasses import replace
from itertools import pairwise

from ..layout_core.elk_contracts import ElkLayoutRequest
from ..layout_core.models import (
    LayoutBounds,
    LayoutLaneFrame,
    LayoutPoint,
    LayoutResult,
    RoutedEdgePath,
)
from ..shared.node_outline import shape_edge_point

_STAGE_GAP = 48.0
_BAND_GUTTER = 32.0
_TRACK_GAP = 26.0


def arrange_swimlane_bands(
    request: ElkLayoutRequest, result: LayoutResult
) -> LayoutResult:
    """Keep ELK's process layers and lay out lane membership on the other axis."""
    if not result.node_bounds:
        return result
    vertical = request.direction == "DOWN"
    boxes = {
        node_id: _rotate_bounds(bounds, vertical)
        for node_id, bounds in result.node_bounds.items()
    }
    stages: dict[float, list[str]] = defaultdict(list)
    for node_id, box in boxes.items():
        stages[round(box.x_px + box.width_px / 2, 3)].append(node_id)
    ordered_stages = [stages[key] for key in sorted(stages)]
    flow_position = _flow_positions(ordered_stages, boxes)
    stage_by_node = {
        node_id: index
        for index, stage in enumerate(ordered_stages)
        for node_id in stage
    }
    flow_span = max(start + width for start, width in flow_position.values()) + 24
    lane_index = {
        node_id: index
        for index, lane in enumerate(request.lanes)
        for node_id in lane.node_ids
    }
    connected_lanes: dict[str, list[int]] = defaultdict(list)
    for edge in request.edges:
        if edge.rework_variant == "return":
            continue
        if edge.source_id in lane_index and edge.target_id in lane_index:
            connected_lanes[edge.source_id].append(lane_index[edge.target_id])
            connected_lanes[edge.target_id].append(lane_index[edge.source_id])
    lanes = []
    placed: dict[str, LayoutBounds] = {}
    bypass: dict[str, float] = {}
    lane_gutter: dict[str, float] = {}
    cross = 0.0
    for lane in request.lanes:
        cells: dict[int, list[str]] = defaultdict(list)
        for node_id in lane.node_ids:
            if node_id in stage_by_node:
                cells[stage_by_node[node_id]].append(node_id)
        sizes = {
            stage: sum(boxes[node].height_px + _TRACK_GAP for node in members)
            - _TRACK_GAP
            for stage, members in cells.items()
        }
        band_size = max(sizes.values(), default=0.0) + 2 * _BAND_GUTTER
        if vertical:
            band_size = max(band_size, 24 + 8 * len(lane.label))
        for stage, members in cells.items():
            position = cross + (band_size - sizes[stage]) / 2
            # Keep parallel steps closer to the lanes they hand work to.
            members.sort(
                key=lambda node: (
                    sum(connected_lanes[node]) / len(connected_lanes[node])
                    if connected_lanes[node]
                    else lane_index[node]
                )
            )
            for node_id in members:
                box = boxes[node_id]
                start, width = flow_position[stage]
                placed[node_id] = LayoutBounds(
                    start + (width - box.width_px) / 2,
                    position,
                    box.width_px,
                    box.height_px,
                )
                bypass[node_id] = position + box.height_px + _TRACK_GAP / 2
                lane_gutter[node_id] = cross + band_size - _BAND_GUTTER / 2
                position += box.height_px + _TRACK_GAP
        lanes.append(
            LayoutLaneFrame(
                lane.id,
                lane.label,
                _rotate_bounds(LayoutBounds(0, cross, flow_span, band_size), vertical),
                lane.node_ids,
            )
        )
        cross += band_size

    kinds = {node.id: node.kind for node in request.nodes}
    node_bounds = {key: _rotate_bounds(box, vertical) for key, box in placed.items()}
    routed = {}
    for (source, target), path in _swimlane_paths(request, result).items():
        if source not in placed or target not in placed:
            continue
        source_stage = stage_by_node[source]
        target_stage = stage_by_node[target]
        points = _route(
            placed[source],
            placed[target],
            flow_position[source_stage],
            flow_position[target_stage],
            lane_gutter[source] if target_stage > source_stage + 1 else bypass[source],
            bypass[target],
            source_stage,
            target_stage,
        )
        label_segment = max(pairwise(points), key=_segment_length)
        (ax, ay), (bx, by) = label_segment
        if target_stage == source_stage + 1:
            (ax, ay), (bx, by) = points[-2:]
        mapped = [_point(x, y, vertical) for x, y in points]
        mapped[0] = shape_edge_point(
            bounds=node_bounds[source], kind=kinds[source], toward=mapped[1]
        )
        mapped[-1] = shape_edge_point(
            bounds=node_bounds[target], kind=kinds[target], toward=mapped[-2]
        )
        routed[path.edge] = replace(
            path,
            points=tuple(mapped),
            label_point=_point((ax + bx) / 2, (ay + by) / 2, vertical),
        )
    return replace(
        result,
        canvas_bounds=_rotate_bounds(LayoutBounds(0, 0, flow_span, cross), vertical),
        node_bounds=node_bounds,
        edge_paths=routed,
        lanes=tuple(lanes),
    )


def _swimlane_paths(
    request: ElkLayoutRequest, result: LayoutResult
) -> dict[tuple[str, str], RoutedEdgePath]:
    """Restore explicit rework returns to the graph prepared for routing."""
    paths = dict(result.edge_paths)
    for edge in request.edges:
        if edge.id in request.serialization.excluded_edge_ids:
            key = (edge.source_id, edge.target_id)
            paths[key] = RoutedEdgePath(
                edge=key,
                points=(),
                label=edge.label,
                is_rework=edge.is_rework,
                rework_variant=edge.rework_variant,
            )
    return paths


def _flow_positions(
    stages: Iterable[list[str]],
    boxes: dict[str, LayoutBounds],
) -> dict[int, tuple[float, float]]:
    position = 24.0
    positions = {}
    for index, members in enumerate(stages):
        width = max(boxes[node].width_px for node in members)
        positions[index] = (position, width)
        position += width + _STAGE_GAP
    return positions


def _route(
    source: LayoutBounds,
    target: LayoutBounds,
    source_layer: tuple[float, float],
    target_layer: tuple[float, float],
    bypass: float,
    target_bypass: float,
    source_stage: int,
    target_stage: int,
) -> list[tuple[float, float]]:
    sy = source.y_px + source.height_px / 2
    ty = target.y_px + target.height_px / 2
    if target_stage > source_stage:
        sx, tx = source.x_px + source.width_px, target.x_px
        depart = sum(source_layer) + _STAGE_GAP / 2
        arrive = target_layer[0] - _STAGE_GAP / 2
        if target_stage == source_stage + 1:
            return [(sx, sy), (depart, sy), (depart, ty), (tx, ty)]
        depart += _STAGE_GAP / 4
        arrive -= _STAGE_GAP / 4
    elif target_stage < source_stage:
        sx = source.x_px + source.width_px / 2
        tx = target.x_px + target.width_px / 2
        depart = source_layer[0] - _STAGE_GAP / 4
        arrive = sum(target_layer) + _STAGE_GAP / 3
        return [
            (sx, source.y_px + source.height_px),
            (sx, bypass),
            (depart, bypass),
            (arrive, bypass),
            (arrive, target_bypass),
            (tx, target_bypass),
            (tx, target.y_px + target.height_px),
        ]
    else:
        sx = source.x_px + source.width_px
        tx = target.x_px + target.width_px
        depart = arrive = sum(source_layer) + _STAGE_GAP / 3
        if source != target:
            return [(sx, sy), (depart, sy), (depart, ty), (tx, ty)]
        return [
            (sx, sy),
            (depart, sy),
            (depart, bypass),
            (source.x_px + source.width_px / 2, bypass),
            (source.x_px + source.width_px / 2, source.y_px + source.height_px),
        ]
    return [
        (sx, sy),
        (depart, sy),
        (depart, bypass),
        (arrive, bypass),
        (arrive, ty),
        (tx, ty),
    ]


def _segment_length(segment: tuple[tuple[float, float], tuple[float, float]]) -> float:
    (ax, ay), (bx, by) = segment
    return abs(ax - bx) + abs(ay - by)


def _rotate_bounds(box: LayoutBounds, vertical: bool) -> LayoutBounds:
    if vertical:
        return LayoutBounds(box.y_px, box.x_px, box.height_px, box.width_px)
    return box


def _point(flow: float, cross: float, vertical: bool) -> LayoutPoint:
    return LayoutPoint(cross, flow) if vertical else LayoutPoint(flow, cross)
