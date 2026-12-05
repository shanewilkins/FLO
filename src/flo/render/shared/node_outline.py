"""Connector attachment geometry for process-map node outlines."""

from __future__ import annotations

from ..layout_core.models import LayoutBounds, LayoutPoint


def shape_edge_point(
    *, bounds: LayoutBounds, kind: str, toward: LayoutPoint
) -> LayoutPoint:
    """Find the connector contact point on a process-map shape."""
    cx = float(bounds.x_px + (bounds.width_px / 2.0))
    cy = float(bounds.y_px + (bounds.height_px / 2.0))
    dx = float(toward.x_px - cx)
    dy = float(toward.y_px - cy)
    if dx == 0.0 and dy == 0.0:
        return LayoutPoint(x_px=cx, y_px=cy)

    normalized_kind = str(kind or "task").lower()
    if normalized_kind == "decision":
        return _diamond_edge_point(bounds=bounds, dx=dx, dy=dy, cardinalize=True)
    if normalized_kind in {"start", "end"}:
        return _rounded_rect_edge_point(
            bounds=bounds,
            dx=dx,
            dy=dy,
            radius_px=18.0,
            cardinalize=True,
        )
    if normalized_kind == "subprocess":
        return _ellipse_edge_point(bounds=bounds, dx=dx, dy=dy)
    if normalized_kind in {"queue", "wait"}:
        return _queue_triangle_edge_point(bounds=bounds, dx=dx, dy=dy, cardinalize=True)
    return _rect_edge_point(bounds=bounds, dx=dx, dy=dy, cardinalize=True)


def _rect_edge_point(
    *, bounds: LayoutBounds, dx: float, dy: float, cardinalize: bool = False
) -> LayoutPoint:
    cx = float(bounds.x_px + (bounds.width_px / 2.0))
    cy = float(bounds.y_px + (bounds.height_px / 2.0))
    if cardinalize:
        dx, dy = _cardinal_direction(dx=dx, dy=dy)
    half_w = max(0.5, float(bounds.width_px) / 2.0)
    half_h = max(0.5, float(bounds.height_px) / 2.0)
    tx = float("inf") if dx == 0.0 else abs(half_w / dx)
    ty = float("inf") if dy == 0.0 else abs(half_h / dy)
    t = min(tx, ty)
    return LayoutPoint(x_px=cx + (dx * t), y_px=cy + (dy * t))


def _diamond_edge_point(
    *, bounds: LayoutBounds, dx: float, dy: float, cardinalize: bool = False
) -> LayoutPoint:
    cx = float(bounds.x_px + (bounds.width_px / 2.0))
    cy = float(bounds.y_px + (bounds.height_px / 2.0))
    if cardinalize:
        dx, dy = _cardinal_direction(dx=dx, dy=dy)
    half_w = max(0.5, float(bounds.width_px) / 2.0)
    half_h = max(0.5, float(bounds.height_px) / 2.0)
    scale = (abs(dx) / half_w) + (abs(dy) / half_h)
    if scale <= 0.0:
        return LayoutPoint(x_px=cx, y_px=cy)
    t = 1.0 / scale
    return LayoutPoint(x_px=cx + (dx * t), y_px=cy + (dy * t))


def _ellipse_edge_point(*, bounds: LayoutBounds, dx: float, dy: float) -> LayoutPoint:
    cx = float(bounds.x_px + (bounds.width_px / 2.0))
    cy = float(bounds.y_px + (bounds.height_px / 2.0))
    rx = max(0.5, float(bounds.width_px) / 2.0)
    ry = max(0.5, float(bounds.height_px) / 2.0)
    denom = ((dx * dx) / (rx * rx)) + ((dy * dy) / (ry * ry))
    if denom <= 0.0:
        return LayoutPoint(x_px=cx, y_px=cy)
    t = 1.0 / (denom**0.5)
    return LayoutPoint(x_px=cx + (dx * t), y_px=cy + (dy * t))


def _queue_triangle_edge_point(
    *, bounds: LayoutBounds, dx: float, dy: float, cardinalize: bool = False
) -> LayoutPoint:
    cx = float(bounds.x_px + (bounds.width_px / 2.0))
    cy = float(bounds.y_px + (bounds.height_px / 2.0))
    if cardinalize:
        dx, dy = _cardinal_direction(dx=dx, dy=dy)
    triangle = (
        LayoutPoint(x_px=float(bounds.x_px), y_px=float(bounds.y_px)),
        LayoutPoint(x_px=float(bounds.x_px + bounds.width_px), y_px=float(bounds.y_px)),
        LayoutPoint(
            x_px=float(bounds.x_px + (bounds.width_px / 2.0)),
            y_px=float(bounds.y_px + bounds.height_px),
        ),
    )

    intersections: list[tuple[float, LayoutPoint]] = []
    for start, end in (
        (triangle[0], triangle[1]),
        (triangle[1], triangle[2]),
        (triangle[2], triangle[0]),
    ):
        hit = _ray_segment_intersection(
            origin=LayoutPoint(x_px=cx, y_px=cy),
            direction=LayoutPoint(x_px=dx, y_px=dy),
            segment_start=start,
            segment_end=end,
        )
        if hit is None:
            continue
        intersections.append(hit)

    if not intersections:
        return _rect_edge_point(bounds=bounds, dx=dx, dy=dy)
    _, point = min(intersections, key=lambda item: item[0])
    return point


def _rounded_rect_edge_point(
    *,
    bounds: LayoutBounds,
    dx: float,
    dy: float,
    radius_px: float,
    cardinalize: bool = False,
) -> LayoutPoint:
    cx = float(bounds.x_px + (bounds.width_px / 2.0))
    cy = float(bounds.y_px + (bounds.height_px / 2.0))
    half_w = max(0.5, float(bounds.width_px) / 2.0)
    half_h = max(0.5, float(bounds.height_px) / 2.0)
    corner_radius = max(0.0, min(float(radius_px), half_w, half_h))
    if cardinalize:
        dx, dy = _cardinal_direction(dx=dx, dy=dy)
    if dx == 0.0 and dy == 0.0:
        return LayoutPoint(x_px=cx, y_px=cy)

    axis_eps = 1e-9
    if abs(dx) < axis_eps:
        y = cy + (half_h if dy > 0.0 else -half_h)
        return LayoutPoint(x_px=cx, y_px=y)
    if abs(dy) < axis_eps:
        x = cx + (half_w if dx > 0.0 else -half_w)
        return LayoutPoint(x_px=x, y_px=cy)

    inner_half_w = half_w - corner_radius
    inner_half_h = half_h - corner_radius

    tx = float("inf") if dx == 0.0 else abs(inner_half_w / dx)
    ty = float("inf") if dy == 0.0 else abs(inner_half_h / dy)
    t_inner = min(tx, ty)
    inner_x = cx + (dx * t_inner)
    inner_y = cy + (dy * t_inner)

    corner_cx = cx + (inner_half_w if dx > 0.0 else -inner_half_w)
    corner_cy = cy + (inner_half_h if dy > 0.0 else -inner_half_h)
    radial_x = inner_x - corner_cx
    radial_y = inner_y - corner_cy
    radial_len = (radial_x * radial_x + radial_y * radial_y) ** 0.5
    if radial_len <= axis_eps:
        return LayoutPoint(x_px=inner_x, y_px=inner_y)
    scale = corner_radius / radial_len
    return LayoutPoint(
        x_px=corner_cx + (radial_x * scale),
        y_px=corner_cy + (radial_y * scale),
    )


def _cardinal_direction(*, dx: float, dy: float) -> tuple[float, float]:
    if abs(dx) >= abs(dy):
        return (1.0 if dx >= 0.0 else -1.0), 0.0
    return 0.0, (1.0 if dy >= 0.0 else -1.0)


def _ray_segment_intersection(
    *,
    origin: LayoutPoint,
    direction: LayoutPoint,
    segment_start: LayoutPoint,
    segment_end: LayoutPoint,
) -> tuple[float, LayoutPoint] | None:
    px = float(origin.x_px)
    py = float(origin.y_px)
    rx = float(direction.x_px)
    ry = float(direction.y_px)
    qx = float(segment_start.x_px)
    qy = float(segment_start.y_px)
    sx = float(segment_end.x_px - segment_start.x_px)
    sy = float(segment_end.y_px - segment_start.y_px)

    rxs = (rx * sy) - (ry * sx)
    if abs(rxs) < 1e-9:
        return None

    qmpx = qx - px
    qmpy = qy - py
    t = ((qmpx * sy) - (qmpy * sx)) / rxs
    u = ((qmpx * ry) - (qmpy * rx)) / rxs
    if t < 0.0 or u < 0.0 or u > 1.0:
        return None
    return (
        t,
        LayoutPoint(x_px=px + (t * rx), y_px=py + (t * ry)),
    )
