"""Compare three Prepare order representations without extending FLO syntax."""

import argparse
import json
from copy import deepcopy
from pathlib import Path

import yaml
from washnfold_control import MANIFEST, checked, require

import flo

MEMBERS = ["fold_package", "packaging_check", "correction_queue", "fold_correction"]
EXITS = {"packaging_check": "accepted", "fold_correction": "corrected"}


def export(source):
    """Validate and export a real FLO source through the public API."""
    result = flo.export(yaml.safe_dump(source, sort_keys=False))
    if not result.ok or result.value is None:
        raise ValueError(str(result.diagnostics))
    return json.loads(result.value)


def parent_work(source, members):
    """Insert an actual work-bearing parent on the entry path."""
    model = deepcopy(source)
    for node in model["steps"]:
        if node["id"] in members:
            node["subprocess_parent"] = "prepare"
    entry = next(e for e in model["transitions"] if e["target"] == "fold_package")
    entry["target"] = "prepare"
    model["transitions"].append({"source": "prepare", "target": "fold_package"})
    model["steps"].insert(
        6, {"id": "prepare", "kind": "subprocess", "name": "Prepare order"}
    )
    return model


def boundary(source, members):
    """Check the proposed single-entry rule before hiding member IDs."""
    incoming, outgoing = [], []
    for i, edge in enumerate(source["transitions"]):
        inside = edge["source"] in members
        if inside == (edge["target"] in members):
            continue
        if inside:
            outgoing.append(i)
        else:
            require(
                edge["target"] == "fold_package",
                f"transitions[{i}].target: {edge['target']} bypasses Prepare order entry",
            )
            incoming.append(i)
    require(len(incoming) == 1, "Expected a single incoming transition")
    require(
        sorted(source["transitions"][i]["source"] for i in outgoing) == sorted(EXITS),
        "Expected both packaging exits",
    )
    return incoming[0], outgoing


def region(source, members):
    """Add membership over the existing graph with no operational visit."""
    incoming, outgoing = boundary(source, members)
    return {
        "model": deepcopy(source),
        "region": {
            "id": "prepare",
            "name": "Prepare order",
            "members": members,
            "incoming": incoming,
            "outgoing": outgoing,
        },
    }


def reference(source, members):
    """Extract one definition and bind named exits at one use site."""
    incoming, outgoing = boundary(source, members)
    outer = deepcopy(source)
    steps = outer.pop("steps")
    edges = outer.pop("transitions")
    body: dict = {"entry": "fold_package", "steps": [], "transitions": [], "exits": {}}
    outer.update(
        steps=[],
        transitions=[],
        use={"id": "prepare", "definition": "preparation", "bindings": {}},
    )
    order = {"steps": [], "transitions": []}
    for node in steps:
        internal = node["id"] in members
        order["steps"].append(internal)
        (body if internal else outer)["steps"].append(node)
    for i, edge in enumerate(edges):
        internal = edge["source"] in members
        order["transitions"].append(internal)
        if i == incoming:
            edge["target"] = "prepare"
        if i in outgoing:
            port = EXITS[edge["source"]]
            outer["use"]["bindings"][port] = edge.pop("target")
            body["exits"][port] = edge["source"]
            edge["exit"] = port
        (body if internal else outer)["transitions"].append(edge)
    return {"model": outer, "definitions": {"preparation": body}, "source_order": order}


def expand_reference(case):
    """Resolve the use and restore original declaration order for exact comparison."""
    outer = deepcopy(case["model"])
    use = outer.pop("use")
    body = deepcopy(case["definitions"][use["definition"]])
    for edge in outer["transitions"]:
        if edge["target"] == use["id"]:
            edge["target"] = body["entry"]
    for edge in body["transitions"]:
        if "exit" in edge:
            port = edge.pop("exit")
            require(body["exits"][port] == edge["source"], "Wrong exit source")
            edge["target"] = use["bindings"][port]
    for key in ("steps", "transitions"):
        inside, outside = iter(body[key]), iter(outer[key])
        outer[key] = [
            next(inside if flag else outside) for flag in case["source_order"][key]
        ]
    return outer


def overview(case):
    """Contract members for review, keeping distinct crossings and their origins."""
    group = case["region"]
    members = group["members"]
    edges = []
    for i, edge in enumerate(case["model"]["transitions"]):
        if edge["source"] in members and edge["target"] in members:
            continue
        visible = dict(edge)
        if i == group["incoming"]:
            visible["target"] = group["id"]
        if i in group["outgoing"]:
            visible["source"] = group["id"]
        edges.append({"origin": i, "visible": visible})
    return edges


def variants(source, members):
    """Round-trip experimental envelopes through plain JSON and compare outputs."""
    baseline = export(source)
    a = parent_work(source, members)
    b = json.loads(json.dumps(region(source, members)))
    c = json.loads(json.dumps(reference(source, members)))
    visible = overview(b)
    exits = [
        item["visible"] for item in visible if item["visible"]["source"] == "prepare"
    ]
    require(
        len(exits) == 2 and all(e["target"] == "notification_queue" for e in exits),
        "Merged exits or incorrect destination",
    )
    require(
        exits[0].get("outcome") == "pass" and "rework" in exits[1],
        "Lost outcome or corrected return",
    )
    expanded = expand_reference(c)
    require(export(b["model"]) == baseline, "Region drift")
    require(export(expanded) == baseline, "Definition expansion drift")
    current = export(a)
    require(
        [n["id"] for n in current["nodes"] if n.get("subprocess_parent") == "prepare"]
        == members,
        "Child membership drift",
    )
    restored = deepcopy(current)
    restored["nodes"] = [n for n in restored["nodes"] if n["id"] != "prepare"]
    for n in restored["nodes"]:
        n.pop("subprocess_parent", None)
    restored["edges"] = [e for e in restored["edges"] if e["source"] != "prepare"]
    for edge in restored["edges"]:
        if edge["target"] == "prepare":
            edge["target"] = "fold_package"
    require(restored == baseline, "Unexpected changes beyond parent and entry")
    return {
        "work": a,
        "region": b,
        "reference": c,
        "expanded": expanded,
        "overview": visible,
    }


def choice(source, target, name):
    """Insert a synthetic direct-to-correction alternative with a handoff."""
    model = deepcopy(source)
    edge = next(e for e in model["transitions"] if e["target"] == target)
    edge["target"] = name
    model["steps"].insert(-1, {"id": name, "kind": "decision", "name": "Use queue?"})
    model["transitions"].extend(
        [
            {"source": name, "target": target, "outcome": "normal"},
            {
                "source": name,
                "target": "fold_correction",
                "outcome": "direct",
                "handoff": {"type": "responsibility"},
            },
        ]
    )
    return model


def main():
    """Run the bounded probes and optionally save inspectable examples locally."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    fixture = args.checkout / "tests/fixtures/ecosystem/book-model"
    hashes = json.loads(checked(fixture / "manifest.json", MANIFEST))[
        "artifacts_sha256"
    ]
    source = yaml.safe_load(checked(fixture / "washnfold.flo", hashes["washnfold.flo"]))
    frozen = json.loads(
        checked(fixture / "process-export.json", hashes["process-export.json"])
    )
    require(export(source) == frozen, "Flat control changed")
    cases = variants(source, MEMBERS)
    if args.out:
        args.out.mkdir(parents=True, exist_ok=False)
        for name, model in cases.items():
            if name in ("region", "reference", "overview"):
                (args.out / f"{name}.json").write_text(
                    json.dumps(model, indent=2) + "\n"
                )
            else:
                (args.out / f"{name}.flo").write_text(
                    yaml.safe_dump(model, sort_keys=False)
                )
    renamed = deepcopy(source)
    next(n for n in renamed["steps"] if n["id"] == "fold_package")["name"] = "Package"
    changed = variants(renamed, MEMBERS)
    require(
        changed["reference"]["model"] == cases["reference"]["model"],
        "Label change leaked into caller",
    )
    require(changed["overview"] == cases["overview"], "Label change altered crossings")
    nested = choice(source, "correction_queue", "queue_choice")
    detailed = variants(nested, [*MEMBERS, "queue_choice"])
    require(
        detailed["reference"]["model"] == cases["reference"]["model"],
        "Internal extension leaked into caller",
    )
    require(
        detailed["overview"] == cases["overview"], "Internal choice altered crossings"
    )
    print(
        "Flat, renamed and nested: A adds one visit. B and C preserve each source export."
    )
    external = choice(source, "fold_package", "outside")
    export(external)
    export(parent_work(external, MEMBERS))
    print("A accepts a bypass of the parent.")
    for build in (region, reference):
        try:
            build(external, MEMBERS)
        except ValueError as error:
            require("bypasses" in str(error), str(error))
            print(f"{build.__name__}: {error}")
        else:
            raise ValueError("Undeclared entry accepted")


if __name__ == "__main__":
    main()
