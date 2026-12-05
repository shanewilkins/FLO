from pathlib import Path
from typing import Any

import pytest

from flo.errors import RenderError
from flo.render.layout_core import (
    serialize_elk_layout_request,
)
from flo.render.options import RenderOptions
from flo.render.shared.node_content import build_sppm_node_content
from flo.render.sppm.layout import build_sppm_elk_layout_request
from flo.render.swimlane.layout import build_swimlane_elk_layout_request
from flo.source import compile_adapter, parse_adapter


def _collect_nodes_with_ports(payload: dict[str, Any]) -> dict[str, dict[str, Any]]:
    all_nodes: dict[str, dict[str, Any]] = {}
    for child in payload["children"]:
        child_id = child.get("id")
        if isinstance(child_id, str) and "ports" in child:
            all_nodes[child_id] = child
        nested_children = child.get("children")
        if not isinstance(nested_children, list):
            continue
        for nested in nested_children:
            if not isinstance(nested, dict):
                continue
            nested_id = nested.get("id")
            if isinstance(nested_id, str):
                all_nodes[nested_id] = nested
    return all_nodes


def _assert_has_cardinal_ports(node_payload: dict[str, Any]) -> None:
    assert {
        port["layoutOptions"]["elk.port.side"] for port in node_payload["ports"]
    } == {"NORTH", "EAST", "SOUTH", "WEST"}


def _sppm_helper_nodes(payload: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        child
        for child in payload["children"]
        if isinstance(child, dict)
        and str(child.get("id", "")).startswith("__sppm_branch_anchor_")
    ]


def _sppm_helper_edges(payload: dict[str, Any]) -> list[dict[str, Any]]:
    return [
        edge
        for edge in payload["edges"]
        if str(edge.get("id", "")).startswith("__sppm_helper_")
    ]


def test_build_swimlane_elk_layout_request_preserves_lane_order_and_edges():
    process = {
        "lanes": [
            {"id": "sales", "name": "Sales"},
            {"id": "ops", "name": "Operations"},
        ],
        "nodes": [
            {"id": "start", "kind": "start", "name": "Start", "lane": "sales"},
            {"id": "review", "kind": "task", "name": "Review", "lane": "ops"},
            {"id": "finish", "kind": "end", "name": "Finish", "lane": "ops"},
        ],
        "edges": [
            {"source": "start", "target": "review"},
            {"source": "review", "target": "finish", "outcome": "approved"},
        ],
    }

    request = build_swimlane_elk_layout_request(
        process,
        options=RenderOptions(diagram="swimlane", orientation="lr"),
    )

    assert request.diagram == "swimlane"
    assert request.direction == "RIGHT"
    assert [lane.id for lane in request.lanes] == ["sales", "ops"]
    assert request.lanes[0].label == "Sales"
    assert request.lanes[1].label == "Operations"
    assert request.lanes[0].node_ids == ("start",)
    assert request.lanes[1].node_ids == ("review", "finish")
    assert [node.id for node in request.nodes] == ["start", "review", "finish"]
    assert request.nodes[1].lane_id == "ops"
    assert [edge.id for edge in request.edges] == [
        "e0:start->review",
        "e1:review->finish",
    ]
    assert request.edges[1].label == "approved"


def test_build_swimlane_elk_layout_request_accepts_reference_example():
    path = Path("examples/reference/swimlane.flo")
    adapter_model = compile_adapter(
        parse_adapter(path.read_text(encoding="utf-8"), source_path=str(path))
    )

    request = build_swimlane_elk_layout_request(
        adapter_model,
        options=RenderOptions(diagram="swimlane", orientation="tb"),
    )

    assert request.direction == "DOWN"
    assert [lane.id for lane in request.lanes] == [
        "requester",
        "manager",
        "finance",
        "procurement",
        "vendor",
    ]
    assert any(
        node.id == "manager_review" and node.lane_id == "manager"
        for node in request.nodes
    )
    assert any(
        edge.source_id == "manager_review"
        and edge.target_id == "budget_check"
        and edge.label == "approved"
        for edge in request.edges
    )
    assert any(
        edge.source_id == "budget_check"
        and edge.target_id == "request_revision"
        and edge.label == "rejected"
        for edge in request.edges
    )


def test_build_sppm_elk_layout_request_parent_only_subprocess_edges_are_stable():
    path = Path("examples/reference/chocolate_chip_cookies.flo")
    adapter_model = compile_adapter(
        parse_adapter(path.read_text(encoding="utf-8"), source_path=str(path))
    )
    options = RenderOptions.from_mapping(
        {
            "diagram": "sppm",
            "orientation": "lr",
            "subprocess_view": "parent-only",
        }
    )

    first = build_sppm_elk_layout_request(adapter_model, options=options)
    second = build_sppm_elk_layout_request(adapter_model, options=options)

    assert [edge.id for edge in first.edges] == [
        "e0:start->prep_subprocess",
        "e1:prep_subprocess->wet_mix_subprocess",
        "e2:wet_mix_subprocess->add_dry_ingredients",
        "e3:add_dry_ingredients->rest_dough",
        "e4:rest_dough->preheat",
        "e5:preheat->bake",
        "e6:bake->end",
    ]
    assert [edge.id for edge in second.edges] == [edge.id for edge in first.edges]


def test_build_sppm_elk_layout_request_accepts_reference_example_without_inventing_lanes():
    path = Path("examples/reference/washnfold.flo")
    adapter_model = compile_adapter(
        parse_adapter(path.read_text(encoding="utf-8"), source_path=str(path))
    )

    request = build_sppm_elk_layout_request(
        adapter_model,
        options=RenderOptions(diagram="sppm", orientation="lr"),
    )

    assert request.diagram == "sppm"
    assert request.direction == "RIGHT"
    assert request.lanes == ()
    assert any(
        node.id == "sort_tag_wait_queue" and node.kind == "queue"
        for node in request.nodes
    )
    assert any(node.id == "wash" and node.kind == "task" for node in request.nodes)
    assert any(
        edge.source_id == "stage_notify" and edge.target_id == "payment_delivery"
        for edge in request.edges
    )


def test_sppm_edge_label_overrides_machine_readable_outcome_for_display():
    process = {
        "nodes": [
            {"id": "decision", "kind": "decision", "name": "Approved?"},
            {"id": "finish", "kind": "end", "name": "Finish"},
        ],
        "edges": [
            {
                "source": "decision",
                "target": "finish",
                "outcome": "approved",
                "label": "Yes — publish",
            }
        ],
    }

    request = build_sppm_elk_layout_request(
        process,
        options=RenderOptions(diagram="sppm", orientation="lr"),
    )

    assert request.edges[0].label == "Yes — publish"


def test_build_sppm_elk_layout_request_builds_deterministic_wrap_rows():
    path = Path("examples/reference/washnfold.flo")
    adapter_model = compile_adapter(
        parse_adapter(path.read_text(encoding="utf-8"), source_path=str(path))
    )
    options = RenderOptions.from_mapping(
        {
            "diagram": "sppm",
            "sppm_output_profile": "book",
            "layout_target_columns": 4,
        }
    )

    request = build_sppm_elk_layout_request(adapter_model, options=options)
    payload = serialize_elk_layout_request(request)

    assert [lane.node_ids for lane in request.lanes] == [
        ("start", "dropoff", "sort_tag_wait_queue", "sort_tag"),
        ("wash_wait_queue", "wash", "dry_wait_queue", "dry"),
        (
            "fold_package_wait_queue",
            "fold_package",
            "stage_notify_wait_queue",
            "stage_notify",
        ),
        ("payment_delivery", "end"),
    ]
    boundary_edges = {
        (edge.source_id, edge.target_id): edge
        for edge in request.edges
        if edge.source_port_side == "SOUTH"
    }
    assert set(boundary_edges) == {
        ("sort_tag", "wash_wait_queue"),
        ("dry", "fold_package_wait_queue"),
        ("stage_notify", "payment_delivery"),
    }
    assert all(edge.target_port_side == "NORTH" for edge in boundary_edges.values())
    assert payload["layoutOptions"]["elk.direction"] == "DOWN"
    assert payload["layoutOptions"]["elk.hierarchyHandling"] == "INCLUDE_CHILDREN"


def test_build_sppm_elk_layout_request_preserves_explicit_lane_structure_when_present():
    process = {
        "lanes": [{"id": "front", "name": "Front Office"}],
        "nodes": [
            {"id": "start", "kind": "start", "name": "Start", "lane": "front"},
            {"id": "finish", "kind": "end", "name": "Done", "lane": "front"},
        ],
        "edges": [{"source": "start", "target": "finish"}],
    }

    request = build_sppm_elk_layout_request(
        process,
        options=RenderOptions(diagram="sppm", orientation="tb"),
    )

    assert [lane.id for lane in request.lanes] == ["front"]
    assert request.lanes[0].node_ids == ("start", "finish")
    assert [node.lane_id for node in request.nodes] == ["front", "front"]


def test_build_sppm_elk_layout_request_rejects_lane_node_namespace_collisions():
    with pytest.raises(RenderError, match="namespace collision"):
        build_sppm_elk_layout_request(
            {
                "lanes": [{"id": "bake", "name": "Bake"}],
                "nodes": [
                    {"id": "bake", "kind": "task", "name": "Bake", "lane": "bake"},
                    {"id": "finish", "kind": "end", "name": "Done", "lane": "bake"},
                ],
                "edges": [{"source": "bake", "target": "finish"}],
            },
            options=RenderOptions(diagram="sppm", orientation="tb"),
        )


def test_build_sppm_elk_layout_request_flattens_synthetic_rows_into_partitions(
    monkeypatch,
):
    monkeypatch.setenv("FLO_SPPM_PARTITION_MODE", "branch_aligned")
    request = build_sppm_elk_layout_request(
        {
            "nodes": [
                {"id": "start", "kind": "start", "name": "Start"},
                {"id": "review", "kind": "task", "name": "Review"},
                {"id": "decision", "kind": "decision", "name": "Approved?"},
                {"id": "rework_queue", "kind": "queue", "name": "Rework Queue"},
                {"id": "rework_task", "kind": "task", "name": "Fix"},
                {"id": "finish", "kind": "end", "name": "Finish"},
            ],
            "edges": [
                {"source": "start", "target": "review"},
                {"source": "review", "target": "decision"},
                {"source": "decision", "target": "finish", "outcome": "yes"},
                {
                    "source": "decision",
                    "target": "rework_queue",
                    "outcome": "no",
                    "rework": {"reason": "Correction"},
                },
                {"source": "rework_queue", "target": "rework_task"},
                {
                    "source": "rework_task",
                    "target": "decision",
                    "rework": {"reason": "Correction"},
                },
            ],
        },
        options=RenderOptions(diagram="sppm", orientation="lr"),
    )

    assert request.lanes == ()
    node_by_id = {node.id: node for node in request.nodes}
    assert (
        node_by_id["decision"].partition_index
        == node_by_id["rework_queue"].partition_index
    )
    assert (
        node_by_id["rework_task"].partition_index
        == node_by_id["rework_queue"].partition_index
    )


def test_build_sppm_elk_layout_request_measures_richer_node_content_for_elk():
    request = build_sppm_elk_layout_request(
        {
            "nodes": [
                {
                    "id": "queue",
                    "kind": "queue",
                    "name": "Intake Queue",
                    "wait_time": {
                        "basis": "observed",
                        "primary": "mean",
                        "results": {
                            "mean": {"method": "mean", "value": 12, "unit": "min"}
                        },
                    },
                },
                {
                    "id": "task",
                    "kind": "task",
                    "name": "Review Request Context",
                    "performed_by": ["Coordinator", "Requester"],
                    "description": "Capture request details and clarify missing context.",
                    "cycle_time": {
                        "basis": "observed",
                        "primary": "mean",
                        "results": {
                            "mean": {"method": "mean", "value": 4, "unit": "min"}
                        },
                    },
                },
            ],
            "edges": [{"source": "queue", "target": "task"}],
        },
        options=RenderOptions(diagram="sppm", orientation="lr"),
    )

    queue_node = next(node for node in request.nodes if node.id == "queue")
    task_node = next(node for node in request.nodes if node.id == "task")

    assert queue_node.width_px >= 150
    assert queue_node.height_px >= 150
    assert task_node.width_px > 140
    assert task_node.height_px > 52


def test_build_sppm_elk_layout_request_expands_decision_nodes_for_long_titles():
    request = build_sppm_elk_layout_request(
        {
            "nodes": [
                {
                    "id": "triage",
                    "kind": "decision",
                    "name": "Information Complete?",
                },
                {"id": "finish", "kind": "end", "name": "Done"},
            ],
            "edges": [{"source": "triage", "target": "finish", "outcome": "yes"}],
        },
        options=RenderOptions(diagram="sppm", orientation="lr"),
    )

    decision_node = next(node for node in request.nodes if node.id == "triage")

    assert decision_node.width_px > 158
    assert decision_node.height_px > 90
    assert decision_node.height_px >= round(decision_node.width_px * 0.57)


def test_build_sppm_elk_layout_request_wraps_queue_titles_without_forcing_ellipsis():
    content = build_sppm_node_content(
        node_id="queue",
        kind="queue",
        name="Assess Scope Wait Queue",
        metadata={},
        workers=[],
        note="",
        options=RenderOptions(diagram="sppm", orientation="lr"),
    )
    request = build_sppm_elk_layout_request(
        {
            "nodes": [
                {
                    "id": "queue",
                    "kind": "queue",
                    "name": "Assess Scope Wait Queue",
                },
                {"id": "task", "kind": "task", "name": "Next"},
            ],
            "edges": [{"source": "queue", "target": "task"}],
        },
        options=RenderOptions(diagram="sppm", orientation="lr"),
    )

    queue_node = next(node for node in request.nodes if node.id == "queue")

    assert "..." not in content.title
    assert queue_node.width_px >= 150
    assert queue_node.width_px > 150


def test_build_sppm_elk_layout_request_preserves_rework_callout_content():
    request = build_sppm_elk_layout_request(
        {
            "nodes": [
                {"id": "decision", "kind": "decision", "name": "Approved?"},
                {"id": "rework", "kind": "task", "name": "Rework"},
            ],
            "edges": [
                {
                    "source": "decision",
                    "target": "rework",
                    "outcome": "no",
                    "rework": {
                        "reason": "Missing approvals",
                        "frequency": {
                            "basis": "observed",
                            "numerator": 8,
                            "denominator": 100,
                            "observation_unit": "cases",
                        },
                    },
                }
            ],
        },
        options=RenderOptions(diagram="sppm", orientation="lr"),
    )

    rework_edge = request.edges[0]

    assert rework_edge.label == "no"
    assert rework_edge.is_rework is True
    assert rework_edge.rework_variant == "branch"
    assert rework_edge.callout_lines == (
        "Rate: 8%",
        "Reason: Missing approvals",
    )
    assert rework_edge.callout_near_source is True


def test_build_sppm_request_derives_branch_route_for_explicit_rework_return():
    request = build_sppm_elk_layout_request(
        {
            "nodes": [
                {"id": "inspect", "kind": "decision", "name": "Defective?"},
                {"id": "correct", "kind": "task", "name": "Correct"},
                {"id": "done", "kind": "end", "name": "Done"},
            ],
            "edges": [
                {
                    "source": "inspect",
                    "target": "correct",
                    "outcome": "yes",
                },
                {
                    "source": "correct",
                    "target": "inspect",
                    "rework": {"reason": "Correction"},
                    "label": "Recheck",
                },
                {"source": "inspect", "target": "done", "outcome": "no"},
            ],
        },
        options=RenderOptions(diagram="sppm", orientation="lr"),
    )

    branch = next(
        edge
        for edge in request.edges
        if (edge.source_id, edge.target_id) == ("inspect", "correct")
    )
    rework_return = next(
        edge
        for edge in request.edges
        if (edge.source_id, edge.target_id) == ("correct", "inspect")
    )
    ordinary = next(
        edge
        for edge in request.edges
        if (edge.source_id, edge.target_id) == ("inspect", "done")
    )

    assert branch.is_rework is False
    assert branch.rework_variant == "branch"
    assert branch.source_port_side == "SOUTH"
    assert branch.target_port_side == "NORTH"
    assert rework_return.is_rework is True
    assert rework_return.rework_variant == "return"
    assert ordinary.is_rework is False
    assert ordinary.rework_variant is None


def test_serialize_sppm_rework_labels_do_not_participate_in_routing():
    request = build_sppm_elk_layout_request(
        {
            "nodes": [
                {"id": "inspect", "kind": "decision", "name": "Defective?"},
                {"id": "correct", "kind": "task", "name": "Correct"},
                {"id": "done", "kind": "end", "name": "Done"},
            ],
            "edges": [
                {
                    "source": "inspect",
                    "target": "correct",
                    "outcome": "yes",
                    "label": "Needs correction",
                },
                {
                    "source": "correct",
                    "target": "inspect",
                    "rework": {"reason": "Correction"},
                    "label": "Recheck",
                },
                {"source": "inspect", "target": "done", "outcome": "no"},
            ],
        },
        options=RenderOptions(diagram="sppm", orientation="lr"),
    )

    payload = serialize_elk_layout_request(request)
    serialized_edges = {
        (edge["sources"][0], edge["targets"][0]): edge for edge in payload["edges"]
    }

    assert all(
        "labels" not in edge
        for edge in serialized_edges.values()
        if "correct" in edge["sources"][0] or "correct" in edge["targets"][0]
    )
    assert {edge.label for edge in request.edges if edge.rework_variant} == {
        "Needs correction",
        "Recheck",
    }


def test_build_sppm_elk_layout_request_preserves_explicit_continuation_tokens():
    request = build_sppm_elk_layout_request(
        {
            "nodes": [
                {"id": "handoff", "kind": "task", "name": "Handoff"},
                {"id": "end", "kind": "end", "name": "End"},
            ],
            "edges": [
                {
                    "source": "handoff",
                    "target": "end",
                    "extensions": {
                        "flo:continuation": {
                            "outgoing": "P2-OPS",
                            "incoming": "P1-H",
                        }
                    },
                }
            ],
        },
        options=RenderOptions(diagram="sppm", orientation="lr"),
    )

    edge = request.edges[0]

    assert edge.outgoing_token == "P2-OPS"  # noqa: S105 - SVG label, not a credential.
    assert edge.incoming_token == "P1-H"  # noqa: S105 - SVG label, not a credential.


def test_serialize_sppm_elk_layout_request_activates_partitioning_and_preserves_step_order():
    request = build_sppm_elk_layout_request(
        {
            "nodes": [
                {"id": "start", "kind": "start", "name": "Start"},
                {"id": "queue", "kind": "queue", "name": "Queue"},
                {"id": "task", "kind": "task", "name": "Task"},
                {"id": "decision", "kind": "decision", "name": "Decision?"},
            ],
            "edges": [
                {"source": "start", "target": "queue"},
                {"source": "queue", "target": "task"},
                {"source": "task", "target": "decision"},
            ],
        },
        options=RenderOptions(diagram="sppm", orientation="lr"),
    )

    payload = serialize_elk_layout_request(request)

    assert payload["layoutOptions"]["elk.partitioning.activate"] == "true"
    assert (
        payload["layoutOptions"]["elk.layered.considerModelOrder.strategy"]
        == "NODES_AND_EDGES"
    )
    assert payload["layoutOptions"]["elk.layered.feedbackEdges"] == "true"
    assert payload["layoutOptions"]["elk.edgeRouting"] == "ORTHOGONAL"
    assert payload["layoutOptions"]["elk.spacing.nodeNode"] == "160"
    assert payload["layoutOptions"]["elk.layered.spacing.nodeNodeBetweenLayers"] == "56"
    assert (
        payload["layoutOptions"]["elk.layered.nodePlacement.strategy"]
        == "BRANDES_KOEPF"
    )
    assert (
        payload["layoutOptions"]["elk.layered.nodePlacement.bk.fixedAlignment"] == "TOP"
    )
    assert (
        payload["layoutOptions"]["elk.layered.nodePlacement.favorStraightEdges"]
        == "true"
    )
    assert [child["id"] for child in payload["children"]] == [
        "start",
        "queue",
        "task",
        "decision",
    ]
    assert [
        child["layoutOptions"]["elk.partitioning.partition"]
        for child in payload["children"]
    ] == ["0", "1", "2", "3"]


def test_serialize_sppm_elk_layout_request_preserves_safe_terminal_constraints():
    request = build_sppm_elk_layout_request(
        {
            "nodes": [
                {"id": "start", "kind": "start", "name": "Start"},
                {"id": "task", "kind": "task", "name": "Task"},
                {"id": "end", "kind": "end", "name": "End"},
            ],
            "edges": [
                {"source": "start", "target": "task"},
                {"source": "task", "target": "end"},
            ],
        },
        options=RenderOptions(diagram="sppm", orientation="lr"),
    )

    payload = serialize_elk_layout_request(request)
    children = {child["id"]: child for child in payload["children"]}

    assert (
        children["start"]["layoutOptions"]["elk.layered.layering.layerConstraint"]
        == "FIRST"
    )
    assert (
        children["end"]["layoutOptions"]["elk.layered.layering.layerConstraint"]
        == "LAST"
    )
    assert children["start"]["layoutOptions"]["elk.partitioning.partition"] == "0"
    assert children["end"]["layoutOptions"]["elk.partitioning.partition"] == "2"


def test_serialize_sppm_elk_layout_request_omits_unsafe_multi_end_constraints():
    request = build_sppm_elk_layout_request(
        {
            "nodes": [
                {"id": "start", "kind": "start", "name": "Start"},
                {"id": "decision", "kind": "decision", "name": "Choose"},
                {"id": "left", "kind": "end", "name": "Left"},
                {"id": "right", "kind": "end", "name": "Right"},
            ],
            "edges": [
                {"source": "start", "target": "decision"},
                {"source": "decision", "target": "left", "outcome": "left"},
                {"source": "decision", "target": "right", "outcome": "right"},
            ],
        },
        options=RenderOptions(diagram="sppm", orientation="lr"),
    )

    payload = serialize_elk_layout_request(request)
    children = {child["id"]: child for child in payload["children"]}

    for node_id in ("start", "left", "right"):
        assert (
            "elk.layered.layering.layerConstraint"
            not in children[node_id]["layoutOptions"]
        )


def test_serialize_sppm_elk_layout_request_emits_cardinal_ports_and_port_attached_edges(
    monkeypatch,
):
    monkeypatch.setenv("FLO_SPPM_HELPER_ANCHORS", "always")
    request = build_sppm_elk_layout_request(
        {
            "nodes": [
                {"id": "triage", "kind": "decision", "name": "Triage?"},
                {"id": "rework_queue", "kind": "queue", "name": "Rework Queue"},
            ],
            "edges": [
                {
                    "source": "triage",
                    "target": "rework_queue",
                    "outcome": "no",
                    "rework": {"reason": "Correction"},
                }
            ],
        },
        options=RenderOptions(diagram="sppm", orientation="lr"),
    )

    payload = serialize_elk_layout_request(request)
    all_nodes = _collect_nodes_with_ports(payload)
    _assert_has_cardinal_ports(all_nodes["triage"])
    _assert_has_cardinal_ports(all_nodes["rework_queue"])
    assert all_nodes["triage"]["layoutOptions"]["elk.portConstraints"] == "FIXED_ORDER"

    edge = payload["edges"][0]
    assert edge["sources"] == ["triage__port_south"]
    assert edge["targets"] == ["rework_queue__port_north"]

    helper_nodes = _sppm_helper_nodes(payload)
    assert len(helper_nodes) == 1
    helper_node_id = str(helper_nodes[0]["id"])
    assert helper_nodes[0]["layoutOptions"]["elk.partitioning.partition"] == "0"

    helper_edges = _sppm_helper_edges(payload)
    assert len(helper_edges) == 2
    assert helper_edges[0]["sources"] == ["triage__port_south"]
    assert helper_edges[0]["targets"] == [helper_node_id]
    assert helper_edges[1]["sources"] == [helper_node_id]
    assert helper_edges[1]["targets"] == ["rework_queue__port_north"]


def test_serialize_sppm_return_rework_edge_targets_south_port():
    request = build_sppm_elk_layout_request(
        {
            "nodes": [
                {"id": "rework", "kind": "task", "name": "Rework"},
                {"id": "decision", "kind": "decision", "name": "Approved?"},
            ],
            "edges": [
                {
                    "source": "rework",
                    "target": "decision",
                    "rework": {"reason": "Correction"},
                }
            ],
        },
        options=RenderOptions(diagram="sppm", orientation="lr"),
    )

    payload = serialize_elk_layout_request(request)

    assert payload["edges"][0]["sources"] == ["rework__port_north"]
    assert payload["edges"][0]["targets"] == ["decision__port_south"]


def test_build_sppm_synthetic_rows_follow_authored_rework_chain_direction():
    request = build_sppm_elk_layout_request(
        {
            "nodes": [
                {"id": "start", "kind": "start", "name": "Start"},
                {"id": "decision", "kind": "decision", "name": "Ready?"},
                {"id": "rework_queue", "kind": "queue", "name": "Rework Queue"},
                {"id": "rework_task", "kind": "task", "name": "Fix"},
                {"id": "finish", "kind": "end", "name": "Finish"},
            ],
            "edges": [
                {"source": "start", "target": "decision"},
                {"source": "decision", "target": "finish", "outcome": "yes"},
                {
                    "source": "decision",
                    "target": "rework_queue",
                    "outcome": "no",
                    "rework": {"reason": "Correction"},
                },
                {"source": "rework_queue", "target": "rework_task"},
                {
                    "source": "rework_task",
                    "target": "decision",
                    "rework": {"reason": "Correction"},
                },
            ],
        },
        options=RenderOptions(diagram="sppm", orientation="lr"),
    )

    edge_by_pair = {(edge.source_id, edge.target_id): edge for edge in request.edges}

    assert edge_by_pair[("rework_queue", "rework_task")].source_port_side == "EAST"
    assert edge_by_pair[("rework_queue", "rework_task")].target_port_side == "WEST"


def test_build_sppm_synthetic_rows_reverse_ports_when_rework_returns_earlier():
    request = build_sppm_elk_layout_request(
        {
            "nodes": [
                {"id": "start", "kind": "start", "name": "Start"},
                {"id": "early_task", "kind": "task", "name": "Initial work"},
                {"id": "decision", "kind": "decision", "name": "Ready?"},
                {"id": "rework_queue", "kind": "queue", "name": "Rework Queue"},
                {"id": "rework_task", "kind": "task", "name": "Fix"},
                {"id": "finish", "kind": "end", "name": "Finish"},
            ],
            "edges": [
                {"source": "start", "target": "early_task"},
                {"source": "early_task", "target": "decision"},
                {"source": "decision", "target": "finish", "outcome": "yes"},
                {
                    "source": "decision",
                    "target": "rework_queue",
                    "outcome": "no",
                    "rework": {"reason": "Correction"},
                },
                {"source": "rework_queue", "target": "rework_task"},
                {
                    "source": "rework_task",
                    "target": "early_task",
                    "rework": {"reason": "Correction"},
                },
            ],
        },
        options=RenderOptions(diagram="sppm", orientation="lr"),
    )

    edge_by_pair = {(edge.source_id, edge.target_id): edge for edge in request.edges}

    assert edge_by_pair[("rework_queue", "rework_task")].source_port_side == "WEST"
    assert edge_by_pair[("rework_queue", "rework_task")].target_port_side == "EAST"


def test_build_sppm_synthetic_rows_align_rework_partition_with_branch_decision(
    monkeypatch,
):
    monkeypatch.setenv("FLO_SPPM_PARTITION_MODE", "branch_aligned")
    request = build_sppm_elk_layout_request(
        {
            "nodes": [
                {"id": "start", "kind": "start", "name": "Start"},
                {"id": "review", "kind": "task", "name": "Review"},
                {"id": "decision", "kind": "decision", "name": "Ready?"},
                {"id": "rework_queue", "kind": "queue", "name": "Rework Queue"},
                {"id": "rework_task", "kind": "task", "name": "Fix"},
                {"id": "finish", "kind": "end", "name": "Finish"},
            ],
            "edges": [
                {"source": "start", "target": "review"},
                {"source": "review", "target": "decision"},
                {"source": "decision", "target": "finish", "outcome": "yes"},
                {
                    "source": "decision",
                    "target": "rework_queue",
                    "outcome": "no",
                    "rework": {"reason": "Correction"},
                },
                {"source": "rework_queue", "target": "rework_task"},
                {
                    "source": "rework_task",
                    "target": "decision",
                    "rework": {"reason": "Correction"},
                },
            ],
        },
        options=RenderOptions(diagram="sppm", orientation="lr"),
    )

    node_by_id = {node.id: node for node in request.nodes}
    assert (
        node_by_id["decision"].partition_index
        == node_by_id["rework_queue"].partition_index
    )
    assert (
        node_by_id["rework_task"].partition_index
        == node_by_id["rework_queue"].partition_index
    )


def test_build_sppm_synthetic_rows_anchor_return_source_to_reintegration_target(
    monkeypatch,
):
    monkeypatch.setenv("FLO_SPPM_PARTITION_MODE", "chain_progressive")
    request = build_sppm_elk_layout_request(
        {
            "nodes": [
                {"id": "start", "kind": "start", "name": "Start"},
                {"id": "review", "kind": "task", "name": "Review"},
                {"id": "qa", "kind": "decision", "name": "QA Pass?"},
                {
                    "id": "rework_queue",
                    "kind": "queue",
                    "name": "Rework Queue",
                },
                {"id": "rework_task", "kind": "task", "name": "Rework"},
                {"id": "finish", "kind": "end", "name": "Finish"},
            ],
            "edges": [
                {"source": "start", "target": "review"},
                {"source": "review", "target": "qa"},
                {"source": "qa", "target": "finish", "outcome": "yes"},
                {
                    "source": "qa",
                    "target": "rework_queue",
                    "outcome": "no",
                    "rework": {"reason": "Correction"},
                },
                {"source": "rework_queue", "target": "rework_task"},
                {
                    "source": "rework_task",
                    "target": "review",
                    "rework": {"reason": "Correction"},
                },
            ],
        },
        options=RenderOptions(diagram="sppm", orientation="lr"),
    )

    node_by_id = {node.id: node for node in request.nodes}
    assert (
        node_by_id["rework_queue"].partition_index == node_by_id["qa"].partition_index
    )
    assert (
        node_by_id["rework_task"].partition_index
        == node_by_id["review"].partition_index
    )


def test_serialize_lr_sppm_flattens_business_lanes_for_process_order():
    request = build_sppm_elk_layout_request(
        {
            "lanes": [{"id": "front", "name": "Front"}],
            "nodes": [
                {"id": "start", "kind": "start", "name": "Start", "lane": "front"},
                {"id": "finish", "kind": "end", "name": "Finish", "lane": "front"},
            ],
            "edges": [{"source": "start", "target": "finish"}],
        },
        options=RenderOptions(diagram="sppm", orientation="lr"),
    )

    payload = serialize_elk_layout_request(request)

    assert "elk.hierarchyHandling" not in payload["layoutOptions"]
    assert [child["id"] for child in payload["children"]] == ["start", "finish"]
