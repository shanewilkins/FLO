"""Try inline, mixed and referenced FLO outlines on three bounded examples."""

import argparse
import itertools
import json
from copy import deepcopy
from pathlib import Path

import yaml
from prepare_order_experiment import export
from washnfold_control import MANIFEST, ROOT, checked, require

EXAMPLES = ROOT / "scripts/experiments/ref_experiment"


def inline(outline, keep):
    """Expand definitions selectively, retaining an explicit named boundary."""

    def expand(steps):
        result = []
        for original in steps:
            step = deepcopy(original)
            if isinstance(step, dict):
                if "ref" in step and step["ref"] not in keep:
                    name = step.pop("ref")
                    step.update(
                        process=name, steps=expand(outline["definitions"][name])
                    )
                if "outcomes" in step:
                    step["outcomes"] = {
                        k: expand(v) for k, v in step["outcomes"].items()
                    }
            result.append(step)
        return result

    return {
        "steps": expand(outline["steps"]),
        "definitions": {
            k: expand(v) for k, v in outline["definitions"].items() if k in keep
        },
    }


def extract(outline):
    """Recover definitions, rejecting divergent local copies of one name."""
    definitions = {}

    def walk(steps):
        result = []
        for step in deepcopy(steps):
            if isinstance(step, dict):
                if "process" in step:
                    name = step.pop("process")
                    body = walk(step.pop("steps"))
                    require(
                        definitions.setdefault(name, body) == body,
                        f"divergent definition: {name}",
                    )
                    step["ref"] = name
                if "outcomes" in step:
                    step["outcomes"] = {k: walk(v) for k, v in step["outcomes"].items()}
            result.append(step)
        return result

    for name, steps in outline["definitions"].items():
        body = walk(steps)
        require(
            definitions.setdefault(name, body) == body, f"divergent definition: {name}"
        )
    return {"steps": walk(outline["steps"]), "definitions": definitions}


class Probe:
    """Resolve a small language of single-entry blocks with a shared continuation."""

    def __init__(self, outline):
        """Keep definition identity separate from occurrence and leaf identities."""
        self.definitions = outline["definitions"]
        self.ids = []
        self.groups = {}
        self.edges = []
        self.block(outline["steps"], None)
        require(len(self.ids) == len(set(self.ids)), "duplicate leaf identity")
        require(not set(self.groups).intersection(self.ids), "group shadows a leaf")

    def block(self, steps, after, prefix="", trail=(), bindings=None):
        """Connect backwards so every ordinary exit inherits the next step."""
        for index, step in reversed(list(enumerate(steps))):
            if isinstance(step, str):
                key = prefix + step
                self.ids.append(key)
                if after is not None:
                    self.edges.append((key, after, None))
                after = key
            elif "return_to" in step:
                require(index == len(steps) - 1, "return_to must end a route")
                after = prefix + step["return_to"]
            elif "decision" in step:
                key = prefix + step["decision"]
                self.ids.append(key)
                if "exits" in step:
                    require(
                        index == len(steps) - 1 and bindings is not None,
                        "unbound exits",
                    )
                    routes = bindings or {}
                else:
                    routes = {
                        k: self.block(v, after, prefix, trail)
                        for k, v in step["outcomes"].items()
                    }
                self.edges.extend(
                    (key, target, name) for name, target in routes.items()
                )
                after = key
            else:
                after = self.process(step, after, prefix, trail)
        return after

    def process(self, step, after, prefix, trail):
        """Bind external outcomes in caller scope and resolve internal work locally."""
        require(
            set(step) - {"id", "outcomes"} in ({"ref"}, {"process", "steps"}),
            "unsupported field",
        )
        name = step.get("ref", step.get("process"))
        require(name not in trail, f"recursive ref: {name}")
        body = self.definitions.get(name) if "ref" in step else step.get("steps")
        require(bool(body), f"unknown or empty process: {name}")
        key = prefix + step.get("id", name)
        nested = key + "__" if "id" in step else prefix
        outcomes = step.get("outcomes", {})
        last = body[-1]
        exits = last.get("exits", []) if isinstance(last, dict) else []
        require(set(exits) == set(outcomes), f"unmatched outcomes: {key}")
        routes = {k: self.block(v, after, prefix, trail) for k, v in outcomes.items()}
        before = len(self.ids)
        entry = self.block(body, after, nested, (*trail, name), routes)
        require(key not in self.groups, f"duplicate use: {key}")
        self.groups[key] = {
            "definition": name,
            "entry": entry,
            "members": sorted(self.ids[before:]),
        }
        return entry


def edge_key(edge):
    """Identify the unique labeled transitions in these fixtures."""
    return edge["source"], edge["target"], edge.get("outcome")


def compare(probe, source):
    """Require independent connectivity equality before reattaching source evidence."""
    steps = {s["id"]: s for s in source["steps"]}
    edges = {edge_key(e): e for e in source["transitions"]}
    require(len(edges) == len(source["transitions"]), "ambiguous edge")
    require(set(probe.ids) == set(steps), "step identity drift")
    require(
        len(probe.edges) == len(edges) and set(probe.edges) == set(edges), "route drift"
    )
    # Retain original declaration order, including noncontiguous correction steps.
    rank = {k: i for i, k in enumerate(steps)}
    edge_rank = {k: i for i, k in enumerate(edges)}
    rebuilt = source | {
        "steps": [steps[k] for k in sorted(probe.ids, key=rank.__getitem__)],
        "transitions": [
            edges[k] for k in sorted(probe.edges, key=edge_rank.__getitem__)
        ],
    }
    return export(rebuilt)


def inspection():
    """Provide an independent oracle for two uses with different responses."""
    order = [
        "start",
        "incoming__verify",
        "incoming__condition",
        "repair",
        "store",
        "outgoing__verify",
        "outgoing__condition",
        "repack",
        "ship",
        "end",
    ]
    edges = []
    for left, right in itertools.pairwise(order):
        if left.endswith("__condition"):
            target = "store" if left.startswith("incoming") else "ship"
            edges.extend(
                [
                    {"source": left, "target": target, "outcome": "acceptable"},
                    {"source": left, "target": right, "outcome": "damaged"},
                ]
            )
        else:
            edges.append({"source": left, "target": right})
    kinds = {"start": "start", "end": "end"}
    return {
        "spec_version": "0.1",
        "process": {"id": "warehouse", "name": "Warehouse"},
        "steps": [
            {
                "id": k,
                "name": k,
                "kind": "decision"
                if k.endswith("__condition")
                else kinds.get(k, "task"),
            }
            for k in order
        ],
        "transitions": edges,
    }


def check_reuse(outline):
    """Exercise identity stability and the limits of extraction."""
    first = deepcopy(outline)
    first["steps"] = ["start", first["steps"][1], "end"]
    first["steps"][1].pop("id")
    second = deepcopy(first)
    second["steps"].insert(-1, outline["steps"][3])
    require(
        Probe(first).groups["inspect"] == Probe(second).groups["inspect"],
        "adding a use renamed existing observations",
    )
    copies = inline(outline, set())
    copies["steps"][3]["steps"].insert(0, "weigh")
    try:
        extract(copies)
    except ValueError as exc:
        require(str(exc) == "divergent definition: inspect", str(exc))
    else:
        raise ValueError("different bodies merged silently")
    copies["steps"][3]["process"] = "dispatch_inspection"
    revised = extract(copies)
    require("outgoing__weigh" in Probe(revised).ids, "lost local variation")
    require("incoming__weigh" not in Probe(revised).ids, "local variation leaked")


def negatives():
    """Reject unresolved references, cycles, collisions and incomplete exits."""
    cases = [
        ([{"ref": "typo"}], "unknown or empty"),
        ([{"ref": "cycle"}], "recursive ref"),
        ([{"ref": "check"}, {"ref": "check"}], "duplicate use"),
        ([{"ref": "inspect", "outcomes": {"pass": []}}], "unmatched outcomes"),
        ([{"ref": "check", "with": {}}], "unsupported field"),
    ]
    definitions = {
        "cycle": [{"ref": "cycle"}],
        "check": ["verify"],
        "inspect": [{"decision": "ok", "exits": ["pass", "fail"]}],
    }
    for steps, error in cases:
        try:
            Probe({"steps": steps, "definitions": definitions})
        except ValueError as exc:
            require(error in str(exc), str(exc))
        else:
            raise ValueError(f"expected {error}")


def vocabulary(steps, *, restore):
    """Translate only the experimental outline grammar, never user labels."""
    result = []
    for original in steps:
        step = deepcopy(original)
        if isinstance(step, dict):
            if restore and isinstance(step.get("outcomes"), list):
                step["exits"] = step.pop("outcomes")
            if "outcomes" in step:
                step["outcomes"] = {
                    k: vocabulary(v, restore=restore)
                    for k, v in step["outcomes"].items()
                }
            if not restore and "exits" in step:
                step["outcomes"] = step.pop("exits")
            if "steps" in step:
                step["steps"] = vocabulary(step["steps"], restore=restore)
            old, new = ("target", "return_to") if restore else ("return_to", "target")
            if old in step:
                step[new] = step.pop(old)
        result.append(step)
    return result


def declarations(name, case):
    """Test process-only declarations under an explicit first-document root rule."""
    docs = [
        {"process": key, "steps": vocabulary(steps, restore=False)}
        for key, steps in [(name, case["steps"]), *case["definitions"].items()]
    ]
    text = yaml.safe_dump_all(docs, sort_keys=False)
    root, *others = yaml.safe_load_all(text)
    require(
        len({d["process"] for d in (root, *others)}) == len(docs), "duplicate process"
    )
    restored = {
        "steps": vocabulary(root["steps"], restore=True),
        "definitions": {
            d["process"]: vocabulary(d["steps"], restore=True) for d in others
        },
    }
    require(root["process"] == name and restored == case, "declaration drift")
    return text


def main():
    """Run the comparison in the FLO environment against the frozen source."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    if args.out:
        args.out.mkdir(parents=True, exist_ok=False)
    fixture = args.checkout / "tests/fixtures/ecosystem/book-model"
    hashes = json.loads(checked(fixture / "manifest.json", MANIFEST))[
        "artifacts_sha256"
    ]
    laundry = yaml.safe_load(
        checked(fixture / "washnfold.flo", hashes["washnfold.flo"])
    )
    require(
        export(laundry)
        == json.loads(
            checked(fixture / "process-export.json", hashes["process-export.json"])
        ),
        "baseline drift",
    )
    riverside = yaml.safe_load(
        (ROOT / "examples/reference/riverside/ap17-intake.flo").read_text()
    )
    for name, source, keep in [
        ("laundry", laundry, {"prepare"}),
        ("riverside", riverside, {"clarify"}),
        ("inspection", inspection(), set()),
    ]:
        outline = yaml.safe_load((EXAMPLES / f"{name}.yaml").read_text())
        original = Probe(outline)
        mixed = inline(outline, keep)
        if name == "inspection":
            check_reuse(outline)
            mixed["steps"][1] = outline["steps"][1]
            mixed["definitions"] = outline["definitions"]
        target = export(source)
        for style, case in [
            ("ref", outline),
            ("inline", inline(outline, set())),
            ("mixed", mixed),
        ]:
            text = yaml.safe_dump(case, sort_keys=False)
            restored = yaml.safe_load(text)
            require(extract(restored) == outline, "extraction drift")
            minimal = declarations(name, restored)
            probe = Probe(restored)
            require(probe.groups == original.groups, "membership drift")
            require(compare(probe, source) == target, "export drift")
            if args.out:
                (args.out / f"{name}-{style}.yaml").write_text(text)
                (args.out / f"{name}-{style}-minimal.yaml").write_text(minimal)
            print(
                name,
                style,
                len(probe.ids),
                "nodes",
                len(probe.edges),
                "edges",
                len(probe.groups),
                "groups",
            )
    negatives()
    print("Five negative controls rejected")


if __name__ == "__main__":
    main()
