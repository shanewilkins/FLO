"""Test one authority per source using current FLO field names in a private dialect."""

import argparse
from copy import deepcopy
from pathlib import Path

import yaml
from language_economy import EXAMPLES, check, compact, comparison, expand, exported

from flo.source._adapter_normalization import flatten_source_nodes
from flo.source.composition import resolve_includes


def group_edges(edges):
    """Retain all outgoing edges in author order for each source."""
    groups = {}
    for edge in edges:
        groups.setdefault(edge["source"], []).append(
            {k: v for k, v in edge.items() if k != "source"}
        )
    return groups


def candidate(model):
    """Use compiled routes as the migration baseline, including edge evidence."""
    steps = flatten_source_nodes(model["steps"])
    exceptions = compact(steps, model["transitions"])
    extra = []
    for step in steps:
        step.pop("outcomes", None)
        step.pop("routes", None)
        edges = exceptions.get(step["id"], [])
        if step["kind"] in {"decision", "branch"} and edges:
            name, field = (
                ("outcome", "outcomes")
                if step["kind"] == "decision"
                else ("route", "routes")
            )
            if all(name in edge for edge in edges) and len(
                {e[name] for e in edges}
            ) == len(edges):
                step[field] = {}
                for edge in edges:
                    label = edge.pop(name)
                    step[field][label] = (
                        edge["target"] if set(edge) == {"target"} else edge
                    )
                continue
        extra.extend({"source": step["id"], **e} for e in edges)
    return {k: v for k, v in model.items() if k != "transitions"} | {
        "steps": steps,
        **({"transitions": extra} if extra else {}),
    }


def localize(doc):
    """Move remaining exceptions beside their sources and remove source IDs."""
    model = deepcopy(doc)
    groups = group_edges(model.pop("transitions", []))
    for step in model["steps"]:
        if step["id"] in groups:
            step["transitions"] = groups.pop(step["id"])
    check(not groups, "unresolved sources")
    return model


def lower(doc):
    """Reject competing declarations and expand exceptions before public validation."""
    steps = deepcopy(doc["steps"])
    edges = doc.get("transitions", [])
    overrides = group_edges(edges)
    known = {s["id"] for s in steps}
    check(set(overrides) <= known, "unknown transition source")
    for i, step in enumerate(steps):
        key = step["id"]
        if "transitions" in step:
            check(
                key not in overrides and not {"outcomes", "routes"}.intersection(step),
                f"steps[{i}] declares competing paths",
            )
            overrides[key] = step.pop("transitions")
            check(
                all("source" not in e for e in overrides[key]), "local source override"
            )
        for field, name in [("outcomes", "outcome"), ("routes", "route")]:
            if field not in step:
                continue
            if key in overrides:
                j = next(j for j, e in enumerate(edges) if e["source"] == key)
                raise ValueError(
                    f"steps[{i}].{field} and transitions[{j}].source both direct {key}. Keep one account, preserving edge evidence."
                )
            overrides[key] = []
            for label, value in step.pop(field).items():
                edge = {"target": value} if isinstance(value, str) else value
                overrides[key].append({name: label, **edge})
    return doc | {"steps": steps, "transitions": expand(steps, overrides)}


def expect_conflict(doc):
    """Verify an ambiguous declaration names both locations."""
    try:
        lower(doc)
    except ValueError as exc:
        check("both direct" in str(exc), str(exc))
        return str(exc)
    raise ValueError("missed competing declarations")


def edit_cases(doc, path):
    """Check an insertion, a redirection and an insertion across a pinned handoff."""

    def insert(previous):
        changed = deepcopy(doc)
        i = next(i for i, s in enumerate(changed["steps"]) if s["id"] == previous)
        changed["steps"].insert(i + 1, {"kind": "task", "id": "verify"})
        return exported(lower(changed), path)

    before = exported(lower(doc), path)
    redirected = localize(doc)
    supply = next(s for s in redirected["steps"] if s["id"] == "supply_documents")
    supply["transitions"][0]["target"] = "receive_order"
    supply["transitions"][0]["label"] = "Return to intake"
    wanted = deepcopy(before)
    edge = next(e for e in wanted["edges"] if e["source"] == "supply_documents")
    edge.update(target="receive_order", label="Return to intake")
    check(exported(lower(redirected), path) == wanted, "redirect drift")
    after = insert("receive_order")
    check(after is not None, "ordinary insertion failed")

    def key(e):
        return e["source"], e["target"]

    old = {key(e) for e in before["edges"]}
    new = {key(e) for e in after["edges"]}
    check(
        old - new == {("receive_order", "review_packet")}
        and new - old == {("receive_order", "verify"), ("verify", "review_packet")},
        "wrong insertion",
    )
    check(insert("request_documents") is None, "pinned handoff bypass was missed")
    changed = deepcopy(doc)
    decision = next(s for s in changed["steps"] if s["id"] == "packet_complete")
    decision["outcomes"]["no"] = "supply_documents"
    check(
        exported(lower(changed), path) is None, "stranded request_documents was missed"
    )
    print(
        "AP17: ordinary insertion spliced, bypassed insert and stranded branch rejected"
    )


def main():
    """Check all composed explicit examples and optionally save experiment inputs."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.out:
        args.out.mkdir(parents=True, exist_ok=False)
    full = remaining = 0
    for path in sorted(EXAMPLES.rglob("*.flo")):
        doc = yaml.safe_load(path.read_text())
        if "spec_version" not in doc:
            continue
        model = resolve_includes(deepcopy(doc), source_path=str(path))
        if "transitions" not in model:
            continue
        if any("outcomes" in n or "routes" in n for n in model["steps"]):
            print(path.name, expect_conflict(model))
        text = yaml.safe_dump(candidate(model), sort_keys=False)
        local = yaml.safe_load(text)
        expected = exported(doc, path)
        actual = exported(lower(local), path)
        only = yaml.safe_dump(localize(local), sort_keys=False)
        check(exported(lower(yaml.safe_load(only)), path) == actual, "local-only drift")
        full += len(model["transitions"])
        remaining += len(local.get("transitions", []))
        status = comparison(expected, actual)
        check(status in {"exact", "edge_order_only"}, f"{path.name}: {status}")
        print(
            path.name,
            status,
            len(model["transitions"]),
            "->",
            len(local.get("transitions", [])),
            "global transitions",
        )
        if path.name == "ap17-intake.flo":
            edit_cases(local, path)
        if args.out:
            (args.out / f"{path.stem}.yaml").write_text(text)
            (args.out / f"{path.stem}-local.yaml").write_text(only)
    print(
        f"{full} global transitions -> {remaining} exceptions -> 0 global with local-only form"
    )


if __name__ == "__main__":
    main()
