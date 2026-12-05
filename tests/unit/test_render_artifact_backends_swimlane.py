from __future__ import annotations

import xml.etree.ElementTree as ET
from pathlib import Path

from flo.process.ir import ensure_schema_aligned, validate_ir
from flo.render import render_artifact
from flo.source import compile_adapter, parse_adapter


def test_reference_swimlane_svg_artifact_is_deterministic():
    artifact = _render_reference_swimlane()
    rerun_artifact = _render_reference_swimlane()

    assert artifact.kind == "svg"
    assert artifact.backend == "svg"
    assert artifact.content == rerun_artifact.content
    assert _swimlane_svg_signature(artifact.content) == {
        "diagram": "swimlane",
        "backend": "svg",
        "layout_engine": "elk",
        "lanes": (
            "requester",
            "manager",
            "finance",
            "procurement",
            "vendor",
        ),
        "nodes": (
            "start",
            "draft_request",
            "manager_review",
            "budget_check",
            "request_revision",
            "create_po",
            "vendor_fulfillment",
            "receive_goods",
            "close_request",
            "notify_reject",
        ),
        "edges": (
            "budget_check->create_po",
            "budget_check->request_revision",
            "create_po->vendor_fulfillment",
            "draft_request->manager_review",
            "manager_review->budget_check",
            "manager_review->notify_reject",
            "receive_goods->close_request",
            "request_revision->draft_request",
            "start->draft_request",
            "vendor_fulfillment->receive_goods",
        ),
        "labels": ("approved", "rejected"),
    }


def test_compiled_swimlane_preserves_lane_names_and_fits_long_labels():
    artifact = _render_reference_swimlane(
        lane_name="AP17 referring practice",
        task_name="Record administrative completion",
    )
    root = ET.fromstring(artifact.content)  # noqa: S314 - Renderer-produced SVG.
    lane = next(
        element for element in root.iter() if element.get("data-lane-id") == "requester"
    )
    node = next(
        element
        for element in root.iter()
        if element.get("data-node-id") == "draft_request"
    )

    assert lane.get("aria-label") == "AP17 referring practice"
    assert any(element.text == "AP17 referring practice" for element in root.iter())
    shape = node[0]
    labels = [
        element
        for element in node
        if element.tag.endswith("}text") and element.get("font-weight") == "600"
    ]
    lines = [label.text or "" for label in labels]
    assert " ".join(lines) == "Record administrative completion"
    assert len(labels) > 1
    assert max(map(len, lines)) * 7 < float(shape.attrib["width"])
    top = float(shape.attrib["y"])
    bottom = top + float(shape.attrib["height"])
    assert all(top < float(label.attrib["y"]) < bottom for label in labels)


def _render_reference_swimlane(
    *, lane_name: str = "Requester", task_name: str = "Draft Request"
):
    path = Path("examples/reference/swimlane.flo")
    source = path.read_text(encoding="utf-8")
    source = source.replace("name: Requester", f"name: {lane_name}")
    source = source.replace("name: Draft Request", f"name: {task_name}")
    adapter_model = parse_adapter(source, source_path=str(path))
    ir = compile_adapter(adapter_model)
    validate_ir(ir)
    ensure_schema_aligned(ir)
    return render_artifact(
        ir,
        options={"diagram": "swimlane", "render_backend": "svg"},
    )


def _swimlane_svg_signature(svg: str) -> dict[str, object]:
    root = ET.fromstring(svg)  # noqa: S314 - Renderer-produced SVG.
    lanes = tuple(
        element.attrib["data-lane-id"]
        for element in root.iter()
        if "data-lane-id" in element.attrib
    )
    nodes = tuple(
        element.attrib["data-node-id"]
        for element in root.iter()
        if "data-node-id" in element.attrib
    )
    edges = tuple(
        f"{element.attrib['data-edge-source']}->{element.attrib['data-edge-target']}"
        for element in root.iter()
        if "data-edge-source" in element.attrib and "data-edge-target" in element.attrib
    )
    labels = tuple(
        sorted(
            {
                (element.text or "").strip()
                for element in root.iter()
                if (element.text or "").strip() in {"approved", "rejected"}
            }
        )
    )
    return {
        "diagram": root.attrib.get("data-flo-diagram"),
        "backend": root.attrib.get("data-flo-backend"),
        "layout_engine": root.attrib.get("data-flo-layout-engine"),
        "lanes": lanes,
        "nodes": nodes,
        "edges": edges,
        "labels": labels,
    }
