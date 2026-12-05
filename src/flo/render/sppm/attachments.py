"""Shape attachment and connector normalization policy for SPPM finalization."""

from __future__ import annotations

from .._diagnostics import RenderDiagnostic
from ..layout_core.models import LayoutBounds, LayoutPoint
from ..shared.node_outline import shape_edge_point as _shape_edge_point

_ATTACHMENT_MISS_WARN_PX = 24.0


def _normalize_rework_edge_points(
    points: tuple[LayoutPoint, ...], *, is_rework: bool, rework_variant: str
) -> tuple[LayoutPoint, ...]:
    if not is_rework:
        return _dedupe_points(points)
    normalized_variant = str(rework_variant or "")
    if normalized_variant not in {"branch", "return"}:
        return points
    deduped = _dedupe_points(points)
    if len(deduped) < 3:
        return deduped
    start = deduped[0]
    end = deduped[-1]
    aligned_x = all(abs(point.x_px - start.x_px) <= 1e-6 for point in deduped)
    aligned_y = all(abs(point.y_px - start.y_px) <= 1e-6 for point in deduped)
    if aligned_x or aligned_y:
        return (start, end)
    return deduped


def _dedupe_points(points: tuple[LayoutPoint, ...]) -> tuple[LayoutPoint, ...]:
    deduped: list[LayoutPoint] = []
    for point in points:
        if (
            deduped
            and abs(deduped[-1].x_px - point.x_px) < 1e-6
            and abs(deduped[-1].y_px - point.y_px) < 1e-6
        ):
            continue
        if len(deduped) >= 2:
            first, second = deduped[-2:]
            vertical = (
                abs(first.x_px - second.x_px) < 1e-6
                and abs(second.x_px - point.x_px) < 1e-6
                and (second.y_px - first.y_px) * (point.y_px - second.y_px) >= 0
            )
            horizontal = (
                abs(first.y_px - second.y_px) < 1e-6
                and abs(second.y_px - point.y_px) < 1e-6
                and (second.x_px - first.x_px) * (point.x_px - second.x_px) >= 0
            )
            if vertical or horizontal:
                deduped.pop()
        deduped.append(point)
    return tuple(deduped)


def _clip_edge_points_to_node_bounds(
    points: tuple[LayoutPoint, ...],
    *,
    source_bounds: LayoutBounds | None,
    source_kind: str,
    target_bounds: LayoutBounds | None,
    target_kind: str,
    diagnostics: list[RenderDiagnostic] | None = None,
    edge_id: str | None = None,
) -> tuple[LayoutPoint, ...]:
    if len(points) < 2:
        return points

    clipped_points = list(points)
    if source_bounds is not None:
        original_source = clipped_points[0]
        clipped_points[0] = _shape_edge_point(
            bounds=source_bounds,
            kind=source_kind,
            toward=clipped_points[1],
        )
        _record_attachment_quality_diagnostic(
            diagnostics=diagnostics,
            edge_id=edge_id,
            endpoint_role="source",
            node_kind=source_kind,
            node_bounds=source_bounds,
            original_point=original_source,
            clipped_point=clipped_points[0],
        )
    if target_bounds is not None:
        original_target = clipped_points[-1]
        clipped_points[-1] = _shape_edge_point(
            bounds=target_bounds,
            kind=target_kind,
            toward=clipped_points[-2],
        )
        _record_attachment_quality_diagnostic(
            diagnostics=diagnostics,
            edge_id=edge_id,
            endpoint_role="target",
            node_kind=target_kind,
            node_bounds=target_bounds,
            original_point=original_target,
            clipped_point=clipped_points[-1],
        )
    return tuple(clipped_points)


def _record_attachment_quality_diagnostic(
    *,
    diagnostics: list[RenderDiagnostic] | None,
    edge_id: str | None,
    endpoint_role: str,
    node_kind: str,
    node_bounds: LayoutBounds,
    original_point: LayoutPoint,
    clipped_point: LayoutPoint,
) -> None:
    if diagnostics is None:
        return
    miss_distance_px = _point_distance(original_point, clipped_point)
    allowed_miss_px = _attachment_miss_warn_px(
        node_kind=node_kind,
        node_bounds=node_bounds,
    )
    if miss_distance_px <= allowed_miss_px:
        return
    diagnostics.append(
        RenderDiagnostic(
            code="sppm-attachment-miss-distance",
            severity="warning",
            message=(
                "SPPM endpoint clipping required a large attachment correction from the ELK endpoint."
            ),
            metadata={
                "edge": edge_id,
                "endpoint_role": endpoint_role,
                "node_kind": str(node_kind or "task").lower(),
                "miss_distance_px": round(miss_distance_px, 2),
                "max_expected_miss_px": round(allowed_miss_px, 2),
                "original_x": round(original_point.x_px, 2),
                "original_y": round(original_point.y_px, 2),
                "clipped_x": round(clipped_point.x_px, 2),
                "clipped_y": round(clipped_point.y_px, 2),
            },
        )
    )


def _attachment_miss_warn_px(*, node_kind: str, node_bounds: LayoutBounds) -> float:
    normalized_kind = str(node_kind or "task").lower()
    if normalized_kind in {"queue", "wait"}:
        # ELK attaches to the queue's bounding box, while SVG clips to the inset
        # triangle face. The expected horizontal correction is one quarter width.
        return max(_ATTACHMENT_MISS_WARN_PX, float(node_bounds.width_px) / 4.0)
    return _ATTACHMENT_MISS_WARN_PX


def _point_distance(first: LayoutPoint, second: LayoutPoint) -> float:
    dx = float(first.x_px - second.x_px)
    dy = float(first.y_px - second.y_px)
    return (dx * dx + dy * dy) ** 0.5
