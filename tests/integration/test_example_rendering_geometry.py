from __future__ import annotations

from itertools import combinations
from pathlib import Path
from typing import Literal, cast

import pytest

from flo.render import RenderOptions, render_artifact_and_contract
from flo.render.layout_core import (
    LayoutBounds,
    LayoutPoint,
    execute_elk_layout,
    run_elkjs_layout,
)
from flo.render.shared.process_map_nodes import ProcessMapNode
from flo.render.sppm.layout import build_sppm_elk_layout_request
from flo.render.swimlane.layout import build_swimlane_elk_layout_request
from flo.source import compile_adapter, parse_adapter

REPO_ROOT = Path(__file__).resolve().parents[2]
YB_ROOT = REPO_ROOT / "examples" / "yb"


def _compile(name: str):
    path = YB_ROOT / name
    adapter = parse_adapter(path.read_text(encoding="utf-8"), source_path=str(path))
    return compile_adapter(adapter)


def _overlaps(left: LayoutBounds, right: LayoutBounds) -> bool:
    return not (
        left.x_px + left.width_px <= right.x_px
        or right.x_px + right.width_px <= left.x_px
        or left.y_px + left.height_px <= right.y_px
        or right.y_px + right.height_px <= left.y_px
    )


@pytest.mark.parametrize(
    ("source_name", "diagram"),
    [
        ("linear.flo", "sppm"),
        ("simple_decision.flo", "sppm"),
        ("three_lane_handoff.flo", "swimlane"),
        ("rework_loop.flo", "sppm"),
    ],
)
def test_yb_acceptance_models_render_complete_nonoverlapping_svg(
    source_name: str, diagram: str
):
    ir = _compile(source_name)
    options = RenderOptions(
        diagram=cast(Literal["swimlane", "spaghetti", "sppm", "value_stream"], diagram)
    )
    builder = (
        build_sppm_elk_layout_request
        if diagram == "sppm"
        else build_swimlane_elk_layout_request
    )
    request = builder(ir, options=options)
    result = execute_elk_layout(request, engine=run_elkjs_layout)
    artifact, _contract = render_artifact_and_contract(ir, options=options)

    assert artifact.kind == "svg"
    assert f'data-flo-diagram="{diagram}"' in artifact.content
    assert set(result.node_bounds) == {node.id for node in request.nodes}
    assert set(result.edge_paths) == {
        (edge.source_id, edge.target_id) for edge in request.edges
    }
    assert not result.diagnostics
    for left, right in combinations(result.node_bounds.values(), 2):
        assert not _overlaps(left, right)

    start = next(node for node in request.nodes if node.kind == "start")
    finish = next(node for node in request.nodes if node.kind == "end")
    start_bounds = result.node_bounds[start.id]
    finish_bounds = result.node_bounds[finish.id]
    assert start_bounds.x_px < finish_bounds.x_px


def test_three_lane_handoff_preserves_responsibility_order_and_labels():
    ir = _compile("three_lane_handoff.flo")
    options = RenderOptions(diagram="swimlane")
    request = build_swimlane_elk_layout_request(ir, options=options)
    result = execute_elk_layout(request, engine=run_elkjs_layout)
    artifact, _contract = render_artifact_and_contract(ir, options=options)

    lane_ids = [lane.id for lane in result.lanes]
    assert lane_ids == [
        "unassigned_start",
        "requester",
        "manager",
        "operations",
        "unassigned_end",
    ]
    assert len({lane.bounds.x_px for lane in result.lanes}) == 1
    assert len({lane.bounds.width_px for lane in result.lanes}) == 1
    assert [lane.bounds.y_px for lane in result.lanes] == sorted(
        lane.bounds.y_px for lane in result.lanes
    )
    for label in ("Process start", "Requester", "Manager", "Operations", "Process end"):
        assert f">{label}</text>" in artifact.content


@pytest.mark.parametrize("orientation", ["lr", "tb"])
def test_ap17_swimlane_keeps_flow_and_lane_order_on_separate_axes(orientation):
    path = REPO_ROOT / "examples" / "reference" / "riverside" / "ap17-intake.flo"
    ir = compile_adapter(parse_adapter(path.read_text(), source_path=str(path)))
    request = build_swimlane_elk_layout_request(
        ir, options=RenderOptions(diagram="swimlane", orientation=orientation)
    )
    result = execute_elk_layout(request, engine=run_elkjs_layout)
    flow_axis, lane_axis = ("x_px", "y_px") if orientation == "lr" else ("y_px", "x_px")
    assert [lane.id for lane in result.lanes] == ["central_intake", "ap17"]
    assert getattr(result.lanes[0].bounds, lane_axis) < getattr(
        result.lanes[1].bounds, lane_axis
    )
    assert len({getattr(lane.bounds, flow_axis) for lane in result.lanes}) == 1
    assert len({getattr(lane.bounds, lane_axis) for lane in result.lanes}) == 2
    for edge in request.edges:
        source = getattr(result.node_bounds[edge.source_id], flow_axis)
        target = getattr(result.node_bounds[edge.target_id], flow_axis)
        assert (
            (source > target) if edge.rework_variant == "return" else (source < target)
        )
    loop = result.path_for("supply_documents", "review_packet")
    assert loop is not None and loop.is_rework and loop.label == "Return to review"
    decision = result.node_bounds["packet_complete"]
    incoming = result.path_for("review_packet", "packet_complete")
    assert incoming is not None
    tip = (
        LayoutPoint(decision.x_px, decision.y_px + decision.height_px / 2)
        if orientation == "lr"
        else LayoutPoint(decision.x_px + decision.width_px / 2, decision.y_px)
    )
    assert incoming.points[-1] == tip


@pytest.mark.parametrize(
    "fixture",
    [
        "riverside/ap17-intake.flo",
        "sppm_feature_showcase.flo",
        "chocolate_chip_cookies.flo",
    ],
)
def test_process_map_views_share_measured_node_faces(fixture):
    path = REPO_ROOT / "examples" / "reference" / fixture
    ir = compile_adapter(parse_adapter(path.read_text(), source_path=str(path)))
    sppm = build_sppm_elk_layout_request(
        ir, RenderOptions(diagram="sppm", theme="print")
    )
    swimlane = build_swimlane_elk_layout_request(
        ir, RenderOptions(diagram="swimlane", theme="print")
    )

    def measured_faces(request):
        faces = {}
        for node in request.nodes:
            assert isinstance(node, ProcessMapNode)
            faces[node.id] = (node.width_px, node.height_px, node.face)
        return faces

    assert measured_faces(swimlane) == measured_faces(sppm)


def test_swimlane_rework_returns_do_not_change_the_showcase_flow_order():
    source = REPO_ROOT / "examples" / "reference" / "sppm_feature_showcase.flo"
    ir = compile_adapter(parse_adapter(source.read_text(), source_path=str(source)))
    request = build_swimlane_elk_layout_request(
        ir, RenderOptions(diagram="swimlane", orientation="lr")
    )
    result = execute_elk_layout(request, engine=run_elkjs_layout)

    for edge in request.edges:
        start = result.node_bounds[edge.source_id].x_px
        end = result.node_bounds[edge.target_id].x_px
        if edge.rework_variant == "return":
            assert start > end
            path = result.path_for(edge.source_id, edge.target_id)
            assert path is not None and path.is_rework
        else:
            assert start < end


def test_rework_loop_has_explicit_branch_and_return_geometry():
    ir = _compile("rework_loop.flo")
    request = build_sppm_elk_layout_request(
        ir,
        options=RenderOptions(diagram="sppm"),
    )
    result = execute_elk_layout(request, engine=run_elkjs_layout)

    rework_edges = [edge for edge in request.edges if edge.is_rework]
    assert [edge.rework_variant for edge in rework_edges] == ["branch", "return"]
    assert all(
        result.path_for(edge.source_id, edge.target_id) is not None
        for edge in rework_edges
    )
    assert (
        result.node_bounds["correct_request"].y_px
        > result.node_bounds["review_request"].y_px
    )
