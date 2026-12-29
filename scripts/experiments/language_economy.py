"""Measure FLO vocabulary by schema context and challenge redundant source forms."""

import json
from collections import Counter, defaultdict
from copy import deepcopy
from pathlib import Path

import yaml
from pydantic import BaseModel

import flo
from flo.source._adapter_normalization import flatten_source_nodes
from flo.source.composition import resolve_includes
from flo.source.models import SourceFragment

ROOT = Path(__file__).resolve().parents[2]
EXAMPLES = ROOT / "examples/reference"


def check(condition, message):
    """Stop if evidence is lost or a fixture cannot be interpreted."""
    if not condition:
        raise ValueError(message)


def inventory(value, counts, kinds):
    """Count declared fields, excluding user keys and compiler defaults."""
    if isinstance(value, BaseModel):
        for field in value.model_fields_set:
            if field in type(value).model_fields:
                counts[field] += 1
            inventory(getattr(value, field), counts, kinds)
        if type(value).__name__ == "SourceStep":
            kinds[value.kind] += 1
    elif isinstance(value, dict):
        for child in value.values():
            inventory(child, counts, kinds)
    elif isinstance(value, list):
        for child in value:
            inventory(child, counts, kinds)


def exported(doc, path):
    """Use the public validated export, returning None for rejected variants."""
    result = flo.export(yaml.safe_dump(doc, sort_keys=False), source_path=str(path))
    return json.loads(result.value) if result.ok and result.value else None


def comparison(expected, actual):
    """Separate ordered export equality from graph equivalence and rejection."""
    if actual is None:
        return "invalid"
    if expected == actual:
        return "exact"

    def canonical(model):
        return model | {
            "edges": sorted(json.dumps(e, sort_keys=True) for e in model["edges"])
        }

    return "edge_order_only" if canonical(expected) == canonical(actual) else "changed"


def compact(steps, edges):
    """Encode only exceptional outgoing paths at their source step."""
    by_source = defaultdict(list)
    for edge in edges:
        by_source[edge["source"]].append(
            {k: v for k, v in edge.items() if k != "source"}
        )
    overrides = {}
    for i, step in enumerate(steps):
        direct = (
            [{"target": steps[i + 1]["id"]}]
            if i + 1 < len(steps) and step["kind"] != "end"
            else []
        )
        outgoing = by_source[step["id"]]
        if outgoing != direct:
            overrides[step["id"]] = outgoing
    return overrides


def expand(steps, overrides):
    """Reconstruct the transition list in source order, without edge ordinals."""
    edges = []
    for i, step in enumerate(steps):
        key = step["id"]
        if key in overrides:
            edges.extend({"source": key, **e} for e in overrides[key])
        elif step["kind"] != "end" and i + 1 < len(steps):
            edges.append({"source": key, "target": steps[i + 1]["id"]})
    return edges


def shorthand(doc, restore):
    """Try three reversible omissions, never guessing the analytical selector."""
    for model in [doc["process"], *doc.get("steps", [])]:
        if model is not doc["process"]:
            if restore:
                model.setdefault("kind", "task")
            elif model.get("kind") == "task":
                del model["kind"]
            if "steps" in model:
                shorthand({"process": {}, "steps": model["steps"]}, restore)
        for key in ("cycle_time", "changeover_time", "wait_time", "lead_time"):
            profile = model.get(key, {})
            results = profile.get("results", {})
            if len(results) == 1:
                if restore:
                    profile.setdefault("primary", next(iter(results)))
                else:
                    profile.pop("primary")
            for label, result in results.items():
                if restore:
                    result.setdefault("method", label)
                elif label == result["method"]:
                    del result["method"]


def investigate(doc, path):
    """Remove the global list or replace it with per-step exceptions."""
    baseline = exported(doc, path)
    check(baseline is not None, str(path))
    model = resolve_includes(deepcopy(doc), source_path=str(path))
    flat = flatten_source_nodes(model["steps"])
    reduced = deepcopy(model)
    shorthand(reduced, False)
    reduced = yaml.safe_load(yaml.safe_dump(reduced, sort_keys=False))
    shorthand(reduced, True)
    row: dict = {"defaults": comparison(baseline, exported(reduced, path))}
    boundaries = [node for node in flat if node["kind"] in {"start", "end"}]
    row["boundaries"] = len(boundaries)
    row["boundary_context"] = sum(
        bool(set(n) - {"id", "name", "kind"}) for n in boundaries
    )
    row["multiple_ends"] = sum(n["kind"] == "end" for n in boundaries) > 1
    check(row["defaults"] == "exact", str(path))
    if any(n["kind"] == "wait" for n in flat):
        changed = deepcopy(flat)
        for node in changed:
            if node["kind"] == "wait":
                node["kind"] = "queue"
        row["wait_as_queue"] = comparison(
            baseline, exported(model | {"steps": changed}, path)
        )
    shadowed = [
        n for n in flat if ("outcomes" in n or "routes" in n) and "transitions" in model
    ]
    if shadowed:
        clean = deepcopy(flat)
        for node in clean:
            node.pop("outcomes", None)
            node.pop("routes", None)
        row["drop_local"] = comparison(
            baseline, exported(model | {"steps": clean}, path)
        )
        row["shadowed"] = len(shadowed)
        row["local_mismatches"] = []
        for node in shadowed:
            for label, dest in node.get("outcomes", {}).items():
                key = {True: "yes", False: "no"}.get(label, label)
                target = dest if isinstance(dest, str) else dest["target"]
                if not any(
                    e["source"] == node["id"]
                    and e.get("outcome") == key
                    and e["target"] == target
                    for e in baseline["edges"]
                ):
                    row["local_mismatches"].append([node["id"], key, target])
    if "include" in doc:
        plural = deepcopy(doc)
        plural["includes"] = [plural.pop("include")]
        row["plural_only"] = comparison(baseline, exported(plural, path))
    if "transitions" not in model:
        return row
    edges = model.pop("transitions")
    row["explicit"] = len(edges)
    row["drop_list"] = comparison(baseline, exported(model, path))
    overrides = compact(flat, edges)
    row["retained"] = sum(map(len, overrides.values()))
    row["exceptions"] = list(overrides)
    model["transitions"] = expand(flat, overrides)
    row["local"] = comparison(baseline, exported(model, path))
    check(row["local"] in {"exact", "edge_order_only"}, str(path))
    return row


def probes():
    """Use small valid counterexamples to test apparently interchangeable fields."""
    model = yaml.safe_load((EXAMPLES / "riverside/ap17-intake.flo").read_text())
    base = exported(model, EXAMPLES / "riverside/ap17-intake.flo")
    check(base is not None, "missing AP17 baseline")
    decision = next(n for n in model["steps"] if n["kind"] == "decision")
    decision["outcomes"]["yes"] = "request_documents"
    shadow = comparison(base, exported(model, EXAMPLES / "riverside/ap17-intake.flo"))
    profile = {
        "basis": "estimated",
        "primary": "typical",
        "results": {"typical": {"method": "mean", "value": 1, "unit": "min"}},
    }
    path = EXAMPLES / "washnfold.flo"
    model = yaml.safe_load(path.read_text())
    model["steps"][1]["cycle_time"] = profile
    base = exported(model, path)
    check(base is not None, "named statistic unavailable")
    profile["results"]["typical"]["method"] = "typical"
    inferred = comparison(base, exported(model, path))
    profile["results"]["typical"]["method"] = "mean"
    profile["analysis_input"] = "typical"
    analytical = comparison(base, exported(model, path))
    return {
        "AP17_conflicting_local_target": shadow,
        "assume_result_name_is_method": inferred,
        "assume_primary_is_analysis_input": analytical,
    }


def main():
    """Emit the reproducible source inventory and experimental results."""
    schema = json.loads((ROOT / "schema/flo_source.json").read_text())
    owners = defaultdict(list)
    for name, record in {"Document": schema, **schema["$defs"]}.items():
        for field in record.get("properties", {}):
            owners[field].append(name)
    counts = Counter()
    kinds = Counter()
    profiles = Counter()
    files = Counter()
    entries = {}
    for path in sorted(EXAMPLES.rglob("*.flo")):
        doc = yaml.safe_load(path.read_text())
        local = Counter()
        inventory(SourceFragment.model_validate(doc), local, kinds)
        counts.update(local)
        files.update(local.keys())
        for step in [
            *flatten_source_nodes(doc.get("steps", [])),
            doc.get("process", {}),
        ]:
            for key in ("cycle_time", "changeover_time", "wait_time", "lead_time"):
                p = step.get(key, {})
                if "results" in p:
                    profiles["profiles"] += 1
                    profiles["display_only"] += int("analysis_input" not in p)
                    profiles["single_result"] += int(len(p["results"]) == 1)
                    for label, result in p["results"].items():
                        profiles[
                            "matching_method"
                            if label == result["method"]
                            else "other_method"
                        ] += 1
        if "spec_version" in doc:
            entries[str(path.relative_to(EXAMPLES))] = investigate(doc, path)
    check(set(counts) <= set(owners), "unexpected schema fields")
    report = {
        "fields": {k: [counts[k], files[k], owners[k]] for k in owners},
        "kinds": {
            k: kinds[k]
            for k in schema["$defs"]["SourceStep"]["properties"]["kind"]["enum"]
        },
        "measurements": dict(profiles),
        "entry_points": entries,
        "counterexamples": probes(),
    }
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
