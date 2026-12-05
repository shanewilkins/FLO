"""Authored floor boundaries for spaghetti maps."""

from html import escape
from typing import Any

from flo.process.ir.metadata import extract_process_field

from ..options import RenderOptions


def extract_boundary(process: Any) -> dict[str, Any] | None:
    """Read an authored floor boundary from the process extension."""
    extensions = extract_process_field(process, "extensions") or {}
    boundary_candidate = (extensions.get("flo:spaghetti") or {}).get("boundary")
    points = _boundary_points(boundary_candidate)
    if len(points) < 3:
        return None
    boundary: dict[str, Any] = {"points": points}
    if isinstance(boundary_candidate, dict):
        boundary["name"] = boundary_candidate.get("name")
        boundary["label"] = boundary_candidate.get("label")
    return boundary


def _boundary_points(boundary: Any) -> list[tuple[float, float]]:
    if boundary is None:
        return []
    if isinstance(boundary, list):
        return _parse_boundary_points(boundary)
    if not isinstance(boundary, dict):
        return []
    points = _parse_boundary_points(boundary.get("points"))
    if points:
        return points
    vertices = _parse_boundary_points(boundary.get("vertices"))
    if vertices:
        return vertices
    return _rectangle_boundary_points(boundary)


def _parse_boundary_points(raw_points: Any) -> list[tuple[float, float]]:
    if not isinstance(raw_points, list):
        return []
    points: list[tuple[float, float]] = []
    for raw_point in raw_points:
        if not isinstance(raw_point, dict):
            continue
        x = _as_number(raw_point.get("x"))
        y = _as_number(raw_point.get("y"))
        if x is None or y is None:
            continue
        points.append((x, y))
    return points


def _rectangle_boundary_points(boundary: dict[str, Any]) -> list[tuple[float, float]]:
    bounds = _rectangle_bounds(boundary)
    if bounds is None:
        return []
    min_x, min_y, max_x, max_y = bounds
    return [(min_x, min_y), (max_x, min_y), (max_x, max_y), (min_x, max_y)]


def _rectangle_bounds(
    boundary: dict[str, Any],
) -> tuple[float, float, float, float] | None:
    origin_x = _as_number(boundary.get("x"))
    origin_y = _as_number(boundary.get("y"))
    width = _as_number(boundary.get("width"))
    height = _as_number(boundary.get("height"))
    if (
        origin_x is not None
        and origin_y is not None
        and width
        and height
        and width > 0
        and height > 0
    ):
        return origin_x, origin_y, origin_x + width, origin_y + height

    min_x = _as_number(boundary.get("min_x"))
    min_y = _as_number(boundary.get("min_y"))
    max_x = _as_number(boundary.get("max_x"))
    max_y = _as_number(boundary.get("max_y"))
    if min_x is None or min_y is None or max_x is None or max_y is None:
        return None
    if min_x == max_x or min_y == max_y:
        return None
    return min(min_x, max_x), min(min_y, max_y), max(min_x, max_x), max(min_y, max_y)


def _as_number(value: Any) -> float | None:
    if isinstance(value, bool):
        return None
    if isinstance(value, (int, float)):
        return float(value)
    return None


def boundary_svg(
    boundary: dict[str, Any], project: Any, options: RenderOptions
) -> list[str]:
    """Draw the floor outline and optional label."""
    points = boundary.get("points", [])
    if len(points) < 3:
        return []
    svg_points = [project(point) for point in points]
    point_attr = " ".join(f"{x:.1f},{y:.1f}" for x, y in svg_points)
    role = options.resolved_theme.role("boundary")
    parts = [
        f'<polygon points="{point_attr}" fill="none" stroke="{role.border}" stroke-width="1.5" stroke-dasharray="6 4" />'
    ]
    label = _boundary_label(boundary)
    if label:
        centroid = _boundary_centroid(points)
        x, y = project(centroid)
        parts.append(
            f'<text x="{x:.1f}" y="{y:.1f}" text-anchor="middle" font-family="Helvetica" font-size="11" fill="{role.title_text}">{escape(label)}</text>'
        )
    return parts


def _boundary_label(boundary: dict[str, Any]) -> str | None:
    for key in ("label", "name"):
        value = boundary.get(key)
        if value is None:
            continue
        text = str(value).strip()
        if text:
            return text
    return None


def _boundary_centroid(points: list[tuple[float, float]]) -> tuple[float, float]:
    if not points:
        return 0.0, 0.0
    x_sum = sum(point[0] for point in points)
    y_sum = sum(point[1] for point in points)
    count = float(len(points))
    return x_sum / count, y_sum / count
