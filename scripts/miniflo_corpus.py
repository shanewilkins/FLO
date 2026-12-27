"""Translate the FLO reference corpus, then independently compile and compare it."""

import argparse
import itertools
import json
from copy import deepcopy
from pathlib import Path

import yaml
from language_economy import EXAMPLES, comparison, exported, shorthand
from local_flow_experiment import candidate, localize
from miniflo import FEATURES, Compiler, require

from flo.source.composition import resolve_includes


def basic(node):
    """Convert one local step without retaining an operational graph."""
    node = deepcopy(node)
    key = node.pop("id")
    kind = node.pop("kind")
    paths = node.pop("transitions", [])
    if paths:
        require(len(paths) == 1, f"unstructured fork: {key}")
        node["next"] = paths[0] if len(paths[0]) > 1 else paths[0]["target"]
    return {("process" if kind == "task" else kind): key, **node}


def block(steps):
    """Recognize the contiguous paired parallel motifs in the reference corpus."""
    output = []
    pending = iter(steps)
    for node in pending:
        if node["kind"] != "parallel_split":
            output.append(basic(node))
            continue
        split = deepcopy(node)
        split.pop("kind")
        key = split.pop("id")
        branches = []
        incoming = split.pop("transitions")
        arms = [next(pending) for _ in incoming]
        join = deepcopy(next(pending))
        require(join.pop("kind") == "parallel_join", "unpaired fork")
        for edge, arm in zip(incoming, arms, strict=True):
            require(edge["target"] == arm["id"], "noncontiguous arm")
            branch = {k: v for k, v in edge.items() if k != "target"}
            work = basic(arm)
            if "next" in work:
                path = work.pop("next")
                path = {"target": path} if isinstance(path, str) else path
                require(path.pop("target") == join["id"], "nonlocal arm exit")
                if path:
                    work["next"] = path
            branches.append({**branch, "steps": [work]})
        output.append({"parallel": key, **split, "branches": branches, "join": join})
    return output


def translate(model):
    """Use existing explicit routing as the authority, then discard global edges."""
    source = deepcopy(model)
    shorthand(source, False)

    # Restore task tags for the migration helpers, which read v0.1 source nodes.
    def restore_tags(steps):
        for node in steps:
            node.setdefault("kind", "task")
            restore_tags(node.get("steps", []))

    restore_tags(source["steps"])
    if "transitions" in source:
        source = localize(candidate(source))
    steps = []
    parents = {}
    for node in source["steps"]:
        if "subprocess_parent" in node:
            parents[node.pop("subprocess_parent")]["steps"].append(node)
        else:
            steps.append(node)
            if node["kind"] == "subprocess":
                node["steps"] = []
                parents[node["id"]] = node
    for parent in parents.values():
        parent["steps"] = block(parent["steps"])
    context = source["process"]
    result = {"process": context.pop("id"), **context}
    if "lanes" in source:
        result["lanes"] = source["lanes"]
    result["steps"] = block(steps)
    return yaml.safe_dump(result, sort_keys=False)


def extract_pairs(text, baseline):
    """Try each adjacent pair of interior expressions as a new inline and referenced group."""
    model = yaml.safe_load(text)
    steps = model.pop("steps")
    attempts = 0
    exit_counts = {"single_destination": 0, "multiple_destinations": 0, "no_exit": 0}
    rejected = []
    sample = None
    for i in range(len(steps) - 1):
        pair = steps[i : i + 2]
        if any("start" in x or "end" in x for x in pair):
            continue
        attempts += 1
        body = {"process": "trial_group", "steps": pair}

        def replace_pair(value, start=i):
            return model | {"steps": [*steps[:start], value, *steps[start + 2 :]]}

        inline = yaml.safe_dump(replace_pair(body), sort_keys=False)
        separate = yaml.safe_dump_all(
            [replace_pair({"ref": "trial_group"}), body], sort_keys=False
        )
        try:
            first = Compiler(inline)
        except ValueError as exc:
            require("outside entry" in str(exc), str(exc))
            rejected.append(str(exc))
            try:
                Compiler(separate)
            except ValueError as other:
                require(str(other) == str(exc), "different boundary error")
            else:
                raise ValueError("reference missed bypass") from exc
            continue
        second = Compiler(separate)
        require(
            first.source == baseline == second.source and first.groups == second.groups,
            "extraction drift",
        )
        members = set(first.groups["trial_group"]["members"])
        destinations = {
            e["target"]
            for e in first.edges
            if e["source"] in members and e["target"] not in members
        }
        exit_counts[
            "no_exit"
            if not destinations
            else "single_destination"
            if len(destinations) == 1
            else "multiple_destinations"
        ] += 1
        if sample is None:
            sample = separate
    return {"pairs": attempts, "rejected": rejected, "exits": exit_counts}, sample


def fallthrough(nodes, edges):
    """Remove ordinary jumps without serializing the arms of a parallel block."""
    protected = {n["id"] for n in nodes if n["kind"] == "parallel_split"}
    joins = {n["id"] for n in nodes if n["kind"] == "parallel_join"}
    protected.update(e["source"] for e in edges if e["target"] in joins)
    successors = {a["id"]: b["id"] for a, b in itertools.pairwise(nodes)}
    for edge in edges:
        if (
            "outcome" not in edge
            and edge["source"] in successors
            and edge["source"] not in protected
        ):
            edge["target"] = successors[edge["source"]]


def challenge(compiler, expected):
    """Try weaker encodings instead of treating a disabled keyword as proof of necessity."""
    results = {}
    for feature in sorted(compiler.used - {"parent_work"}):
        doc = deepcopy(compiler.source)
        nodes = doc["steps"]
        edges = doc["transitions"]
        if feature == "evidence":
            for e in edges:
                for field in ("handoff", "rework", "extensions", "label", "id"):
                    e.pop(field, None)
        elif feature == "jump":
            fallthrough(nodes, edges)
        else:
            replacements = {
                "choice": {"decision": "task"},
                "waiting": {"wait": "task", "queue": "task"},
                "wait_kind": {"wait": "queue"},
                "parallel": {"parallel_split": "decision", "parallel_join": "task"},
            }[feature]
            for node in nodes:
                kind = node["kind"]
                node["kind"] = replacements.get(kind, kind)
                if feature == "choice" and kind == "decision":
                    for edge in edges:
                        if edge["source"] == node["id"]:
                            edge.pop("outcome", None)
                if feature == "parallel" and kind == "parallel_split":
                    for edge in edges:
                        if edge["source"] == node["id"]:
                            edge["outcome"] = edge["target"]
        results[feature] = comparison(
            expected, exported(doc, EXAMPLES / "experiment.flo")
        )
    return results


def trial(text, expected):
    """Find the first working stage and independently remove each used capability."""
    failures = []
    for i in range(len(FEATURES) + 1):
        try:
            compiler = Compiler(text, FEATURES[:i])
        except ValueError as error:
            if not str(error).startswith("requires "):
                raise
            failures.append(str(error))
            continue
        status = comparison(expected, compiler.export())
        require(status in {"exact", "edge_order_only"}, f"export {status}")
        for feature in compiler.used:
            try:
                Compiler(text, set(FEATURES) - {feature})
            except ValueError as error:
                require(str(error) == f"requires {feature}", str(error))
            else:
                raise ValueError(f"unexpected success without {feature}")
        pairs, sample = extract_pairs(text, compiler.source)
        weaker = challenge(compiler, expected)
        if "parent_work" in compiler.used:
            model = yaml.safe_load(text)
            for node in model["steps"]:
                if "subprocess" in node:
                    node["process"] = node.pop("subprocess")
            pure = Compiler(yaml.safe_dump(model, sort_keys=False)).export()
            weaker["parent_work"] = comparison(expected, pure)
            pairs["missing_work_ids"] = sorted(
                {n["id"] for n in expected["nodes"]} - {n["id"] for n in pure["nodes"]}
            )
        return {
            "stage": i,
            "uses": sorted(compiler.used),
            "comparison": status,
            "weaker": weaker,
            **pairs,
        }, sample
    raise ValueError(str(failures))


def main():
    """Write standalone translations on request and print coverage as JSON."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.out:
        args.out.mkdir(parents=True, exist_ok=False)
    rows = {}
    for path in sorted(EXAMPLES.rglob("*.flo")):
        raw = yaml.safe_load(path.read_text())
        if "spec_version" not in raw:
            continue
        name = str(path.relative_to(EXAMPLES))
        model = resolve_includes(deepcopy(raw), source_path=str(path))
        text = translate(model)
        if args.out:
            dest = args.out / Path(name).with_suffix(".yaml")
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_text(text)
        try:
            rows[name], sample = trial(text, exported(raw, path))
            if args.out and sample:
                dest.with_suffix(".ref.yaml").write_text(sample)
        except ValueError as exc:
            raise ValueError(f"{name}: {exc}") from exc
    print(json.dumps(rows, indent=2))


if __name__ == "__main__":
    main()
