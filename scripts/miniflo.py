"""Experimental process authoring front end for trusted, bounded design fixtures."""

import argparse
import json
from copy import deepcopy
from pathlib import Path

import yaml

import flo

FEATURES = (
    "choice",
    "waiting",
    "jump",
    "evidence",
    "parallel",
    "wait_kind",
    "parent_work",
)
KINDS = {
    "process": "task",
    "decision": "decision",
    "start": "start",
    "end": "end",
    "queue": "queue",
    "wait": "wait",
    "parallel": "parallel_split",
    "subprocess": "subprocess",
}


def require(ok, message):
    """Stop on ambiguous or unsupported forms."""
    if not ok:
        raise ValueError(message)


def measures(fields):
    """Expand only display and result shorthand, never analytical permission."""
    for key in ("lead_time", "cycle_time", "wait_time", "changeover_time"):
        profile = fields.get(key, {})
        results = profile.get("results", {})
        if len(results) == 1:
            profile.setdefault("primary", next(iter(results)))
        for label, result in results.items():
            if label in {
                "mean",
                "median",
                "minimum",
                "maximum",
                "sum",
                "percentile",
                "standard_deviation",
            }:
                result.setdefault("method", label)


class UniqueLoader(yaml.SafeLoader):
    """Keep duplicate author instructions from disappearing during parsing."""

    def construct_mapping(self, node, deep=False):
        """Report both locations before YAML can discard the first declaration."""
        seen = {}
        for key, _ in node.value:
            label = self.construct_object(key, deep=deep)
            require(
                isinstance(label, (str, int, float, bool)),
                f"invalid key on line {key.start_mark.line + 1}",
            )
            line = key.start_mark.line + 1
            if label in seen:
                raise ValueError(
                    f"duplicate {key.value!r} on lines {seen[label]} and {line}. Keep one declaration."
                )
            seen[label] = line
        return super().construct_mapping(node, deep=deep)


class Compiler:
    """Build operational steps, ordered edges and a separate membership index."""

    def __init__(self, text, features=FEATURES):
        """Resolve declarations from the stream, taking the first as the root."""
        docs = list(yaml.load_all(text, Loader=UniqueLoader))
        require(
            docs and all(isinstance(d, dict) and "process" in d for d in docs),
            "expected process declarations",
        )
        root, *others = docs
        self.defs = {d["process"]: d for d in others}
        identity = root.pop("process")
        require(
            len(self.defs) == len(others) and identity not in self.defs,
            "duplicate process",
        )
        self.features = set(features)
        self.used = set()
        self.nodes = []
        self.edges = []
        self.groups = {}
        self.active = set()
        self.names = set()
        self.boundary = None
        self.arms = []
        self.direct = []
        self.owners = {}
        self.scope = ""
        self.parent = None
        steps = root.pop("steps")
        lanes = root.pop("lanes", None)
        require(
            not {"id", "transitions", "include", "includes"} & root.keys(),
            "unsupported root declaration",
        )
        measures(root)
        self.sequence(steps, None)
        for edge in self.edges:
            target = edge["target"]
            if target in self.groups:
                edge["target"] = self.groups[target]["entry"]
        for name, group in self.groups.items():
            members = set(group["members"])
            for edge in self.edges:
                if edge["source"] not in members and edge["target"] in members:
                    require(
                        edge["target"] == group["entry"],
                        f"{name}: outside entry to {edge['target']} bypasses {group['entry']}",
                    )
        self.check_arms()
        for source, target, owner in self.direct:
            require(target in self.owners, f"{source}: unknown target {target}")
            require(
                self.owners[target] == owner,
                f"{source}: target {target} crosses a boundary. Use the process entry or a named return.",
            )
        self.source = {
            "spec_version": "0.1",
            "process": {"id": identity, **root},
            "steps": self.nodes,
            "transitions": self.edges,
        }
        if lanes is not None:
            self.source["lanes"] = lanes

    def need(self, key):
        """Record the exercised capability and enforce experiment boundaries."""
        require(key in self.features, f"requires {key}")
        self.used.add(key)

    def claim(self, key):
        """Reject conflicting identities instead of silently renaming an earlier use."""
        require(key not in self.names, f"duplicate identity: {key}")
        self.names.add(key)
        self.owners[key] = self.boundary["key"] if self.boundary else None

    def identity(self, step):
        """Read a stable identity without using the display name."""
        keys = set(step) & (set(KINDS) | {"ref"})
        require(len(keys) == 1, "expected one step form")
        tag = next(iter(keys))
        compound = tag == "ref" or (tag == "process" and "steps" in step)
        value = step.get("id", step[tag]) if compound else step[tag]
        require(isinstance(value, str) and value.strip(), "expected an identifier")
        return tag, self.scope + value

    def sequence(self, steps, after):
        """Use the next step as continuation, including across compound boundaries."""
        require(isinstance(steps, list) and steps, "expected a nonempty sequence")
        for i, raw in enumerate(steps):
            step = deepcopy(raw)
            tag, key = self.identity(step)
            following = self.identity(steps[i + 1])[1] if i + 1 < len(steps) else after
            if tag == "ref" or (tag == "process" and "steps" in step):
                self.group(step, tag, key, following)
            else:
                self.visit(step, tag, key, following)

    def group(self, step, tag, key, after):
        """Expand a reference or inline group without creating a work visit."""
        name = step[tag]
        require(name not in self.active, f"recursive reference: {name}")
        self.claim(key)
        routes = step.pop("outcomes", {})
        require(isinstance(routes, dict), f"{key}: expected outcome bindings")
        require(not routes or "next" not in step, f"{key}: competing continuations")
        if "next" in step:
            path = step.pop("next")
            if isinstance(path, dict) and set(path) == {"return"}:
                after = self.result(key, path["return"])
            else:
                self.need("jump")
                after = self.destination(key, path)
        if tag == "ref":
            require(set(step) <= {"ref", "id"}, f"unsupported reference fields: {key}")
            require(name in self.defs, f"unknown reference: {name}")
            body = self.defs[name]
        else:
            body = {k: v for k, v in step.items() if k != "id"}
        require(
            set(body) <= {"process", "name", "steps", "lane"},
            f"unresolved group fields: {name}",
        )
        bindings = {}
        pending = []
        for label, route in routes.items():
            require(
                isinstance(label, str) and label.strip(),
                f"{key}: expected a named outcome",
            )
            if isinstance(route, list):
                bindings[label] = self.identity(route[0])[1] if route else after
                if route:
                    pending.append(route)
            elif isinstance(route, dict) and set(route) == {"return"}:
                bindings[label] = self.result(key, route["return"], label)
            else:
                bindings[label] = self.destination(key, route)
        outer = self.boundary
        self.boundary = {"key": key, "bindings": bindings, "used": {}}
        previous = self.scope
        if "id" in step:
            self.scope = key + "__"
        self.active.add(name)
        start = len(self.nodes)
        self.sequence(body["steps"], None if routes else after)
        used = self.boundary["used"]
        unused = set(bindings) - set(used)
        require(not unused, f"{key}: unknown outcome bindings {sorted(unused)}")
        self.boundary = outer
        members = [n["id"] for n in self.nodes[start:]]
        self.groups[key] = {
            "definition": name,
            **({"returns": used} if used else {}),
            "name": body.get("name", name),
            **({"lane": body["lane"]} if "lane" in body else {}),
            "members": members,
            "entry": members[0],
        }
        self.active.remove(name)
        self.scope = previous
        for path in pending:
            self.sequence(path, after)

    def destination(self, key, target):
        """Record the lexical owner before resolving forward references."""
        require(
            isinstance(target, str) and target.strip(), f"{key}: expected target name"
        )
        target = self.scope + target
        self.direct.append(
            (key, target, self.boundary["key"] if self.boundary else None)
        )
        return target

    def result(self, key, label, outcome=None):
        """Resolve an exposed result in the nearest enclosing process."""
        if self.boundary is None:
            raise ValueError(f"{key}: return outside a process use")
        require(
            isinstance(label, str) and label.strip(), f"{key}: expected result name"
        )
        frame = self.boundary
        require(
            label in frame["bindings"],
            f"{frame['key']}: missing binding for {label} from {key}",
        )
        target = frame["bindings"][label]
        frame["used"].setdefault(label, {"sources": [], "target": target})[
            "sources"
        ].append(
            {"source": key, **({"outcome": outcome} if outcome is not None else {})}
        )
        return target

    def connect(self, key, after, spec, outcome=None):
        """Keep path evidence on its edge even when the endpoint is implicit."""
        if isinstance(spec, str):
            spec = {"target": spec}
        require(
            isinstance(spec, dict)
            and set(spec)
            <= {"target", "return", "id", "label", "rework", "handoff", "extensions"},
            f"bad edge: {key}",
        )
        spec = deepcopy(spec)
        require(
            not ("return" in spec and "target" in spec),
            f"{key}: competing destinations",
        )
        if "return" in spec:
            target = self.result(key, spec.pop("return"), outcome)
        elif "target" in spec:
            target = self.destination(key, spec.pop("target"))
            if outcome is None and target != after:
                self.need("jump")
        else:
            target = after
        require(target is not None, f"missing continuation: {key}")
        if spec:
            self.need("evidence")
        edge = {"source": key, "target": target, **spec}
        if outcome is not None:
            edge["outcome"] = outcome
        self.edges.append(edge)

    def node(self, key, kind, fields):
        """Emit one node while retaining ordinary domain descriptors."""
        self.claim(key)
        require(
            not {
                "id",
                "kind",
                "subprocess_parent",
                "transitions",
                "steps",
                "outcomes",
                "routes",
            }
            & fields.keys(),
            f"unexpected node fields: {key}",
        )
        measures(fields)
        waiting = fields.get("wait_time", {})
        if self.scope and "ref" in waiting:
            waiting["ref"] = self.scope + waiting["ref"]
        if self.parent:
            fields["subprocess_parent"] = self.parent
        self.nodes.append({"id": key, "kind": kind, **fields})

    def alternatives(self, key, choices, after):
        """Let an outcome contain work that rejoins at the ordinary continuation."""
        require(isinstance(choices, dict), f"expected named outcomes: {key}")
        pending = []
        for label, route in choices.items():
            path = {"steps": route} if isinstance(route, list) else deepcopy(route)
            entry = after
            if isinstance(path, dict) and "steps" in path:
                require(
                    not {"target", "return"} & path.keys(),
                    "choose either steps or a destination",
                )
                body = path.pop("steps")
                require(isinstance(body, list), "expected outcome steps")
                if body:
                    entry = self.identity(body[0])[1]
                    pending.append(body)
            self.connect(key, entry, path, label)
        for body in pending:
            self.sequence(body, after)

    def visit(self, step, tag, key, after):
        """Distinguish sequential work, alternatives, parallel work and compatibility forms."""
        step.pop(tag)
        if tag == "parallel":
            self.parallel(step, key, after)
            return
        if tag == "decision":
            self.need("choice")
            choices = step.pop("outcomes")
            require(
                "next" not in step and len(choices) >= 2,
                "decision needs distinct outcomes only",
            )
            self.node(key, "decision", step)
            self.alternatives(key, choices, after)
            return
        if tag == "subprocess":
            self.need("parent_work")
            children = step.pop("steps")
            self.node(key, "subprocess", step)
            self.connect(key, self.identity(children[0])[1], {})
            prior = self.parent
            self.parent = key
            self.sequence(children, after)
            self.parent = prior
            return
        if tag in {"queue", "wait"}:
            self.need("waiting")
            if tag == "wait":
                self.need("wait_kind")
        require(tag != "end" or "next" not in step, "end cannot continue")
        path = step.pop("next", {})
        self.node(key, KINDS[tag], step)
        if tag != "end":
            self.connect(key, after, path)

    def parallel(self, step, key, after):
        """Lower a structured parallel block with explicit endpoints and branch handoffs."""
        self.need("parallel")
        branches = step.pop("branches")
        finish = step.pop("join")
        join = self.scope + finish.pop("id")
        require(len(branches) >= 2, "parallel requires at least two branches")
        self.node(key, "parallel_split", step)
        for branch in branches:
            require(
                set(branch) <= {"steps", "handoff"} and branch["steps"],
                "invalid branch",
            )
            incoming = {k: v for k, v in branch.items() if k != "steps"}
            self.connect(key, self.identity(branch["steps"][0])[1], incoming)
        for branch in branches:
            first = len(self.nodes)
            self.sequence(branch["steps"], join)
            self.arms.append((key, join, [node["id"] for node in self.nodes[first:]]))
        self.node(join, "parallel_join", finish)
        self.connect(join, after, {})

    def check_arms(self):
        """Check local fork boundaries and possible reunion, without simulating work."""
        for split, join, arm in self.arms:
            members = set(arm)
            predecessors = {}
            for edge in self.edges:
                source, target = edge["source"], edge["target"]
                if source in members:
                    require(
                        target in members or target == join,
                        f"{split}: {source} leaves its branch for {target}. Rejoin at {join}.",
                    )
                    predecessors.setdefault(target, []).append(source)
                elif target in members:
                    require(
                        source == split and target == arm[0],
                        f"{split}: {source} enters branch at {target}. Enter through {split}.",
                    )
            pending = [join]
            reachable = {join}
            while pending:
                for node in predecessors.get(pending.pop(), []):
                    if node not in reachable:
                        reachable.add(node)
                        pending.append(node)
            missing = members - reachable
            require(not missing, f"{split}: no path to {join} from {sorted(missing)}")

    def export(self):
        """Delegate final domain validation and serialization to the current FLO package."""
        result = flo.export(yaml.safe_dump(self.source, sort_keys=False))
        if not result.ok or result.value is None:
            raise ValueError(str(result.diagnostics))
        return json.loads(result.value)


def main():
    """Compile a standalone experimental YAML stream and print both projections."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    args = parser.parse_args()
    compiler = Compiler(args.file.read_text())
    print(
        json.dumps(
            {"operational": compiler.export(), "groups": compiler.groups}, indent=2
        )
    )


if __name__ == "__main__":
    main()
