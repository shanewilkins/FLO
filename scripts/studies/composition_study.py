"""Study IV. Bounded laws and counterexamples using the private miniFLO compiler."""

import json
from copy import deepcopy
from itertools import permutations

import yaml

from scripts.experiments.miniflo import Compiler
from scripts.studies.measurement_scope import LAUNDRY


def model(*steps):
    """Wrap a synthetic expression in a fixed caller."""
    root = {
        "process": "trial",
        "name": "Trial",
        "steps": [{"start": "begin"}, *steps, {"end": "finish"}],
    }
    return Compiler(yaml.safe_dump(root, sort_keys=False))


def group(name, *steps):
    """Introduce a named boundary with unaltered leaf identities."""
    return {"process": name, "steps": list(steps)}


def canonical(items):
    """Ignore list position while retaining multiplicity and all fields."""
    return sorted(json.dumps(x, sort_keys=True) for x in items)


def compare(left, right):
    """Compare operational facts, named interfaces, lexical ownership and fork arms."""

    def flat(c):
        data = c.export()
        for k in ("nodes", "edges"):
            data[k] = canonical(data[k])
        return data

    def groups(c):
        data = deepcopy(c.groups)
        for item in data.values():
            item["members"].sort()
            for result in item.get("returns", {}).values():
                result["sources"] = canonical(result["sources"])
        return data

    def arms(c):
        return sorted((s, j, m[0], sorted(m)) for s, j, m in c.arms)

    return {
        "operational": flat(left) == flat(right),
        "groups": groups(left) == groups(right),
        "owners": left.owners == right.owners,
        "arms": arms(left) == arms(right),
    }


def paths(c):
    """Read both complete labelled paths of the acyclic sequence fixture."""

    def walk(node):
        if node == "finish":
            return {()}
        return {
            ((node, e.get("outcome")), *suffix)
            for e in c.edges
            if e["source"] == node
            for suffix in walk(e["target"])
        }

    return walk("receive")


def sequence_laws(left, right):
    """Check the path interpretation against two independently compiled nestings."""

    def then(first, second):
        return {x + y for x in first for y in second}

    empty = {()}
    a = {(("receive", None),)}
    b = {(("ready", "ok"),), (("ready", "hold"), ("settle", None))}
    c = {(("send", None),)}
    expected = then(then(a, b), c)
    return {
        "associative": paths(left) == expected == then(a, then(b, c)) == paths(right),
        "left_identity": then(empty, expected) == paths(left),
        "right_identity": then(expected, empty) == paths(right),
    }


def sequences():
    """Reassociate a choice between two activities, then reverse two unary wrappers."""
    a = {"process": "receive"}
    b = {"decision": "ready", "outcomes": {"ok": [], "hold": [{"wait": "settle"}]}}
    c = {"process": "send"}
    left = model(group("order", group("pair", a, b), c))
    right = model(group("order", a, group("pair", b, c)))
    outer = model(group("order", group("pair", a)))
    inner = model(group("pair", group("order", a)))
    explicit: dict = deepcopy(b)
    explicit["outcomes"]["ok"] = {"target": "send"}
    baseline = model(group("order", a, b, c))
    direct = model(group("order", a, explicit, c))
    explicit["outcomes"]["ok"]["label"] = "Released by supervisor"
    labeled = model(group("order", a, explicit, c))
    return {
        "path_laws": sequence_laws(left, right),
        "associate": compare(left, right),
        "empty": compare(baseline, direct),
        "edge_annotation": compare(baseline, labeled),
        "reverse_wrappers": compare(outer, inner),
        "ownership": [outer.owners, inner.owners],
    }


def fork(order):
    """Keep the nested decision and its alternatives attached to their branch."""
    arms = {
        "a": {"process": "a"},
        "b": {"process": "b"},
        "c": {
            "decision": "c",
            "outcomes": {"normal": [], "repair": [{"process": "fix"}]},
        },
    }
    return {
        "parallel": "split",
        "branches": [{"steps": [arms[k]]} for k in order],
        "join": {"id": "join"},
    }


def branches():
    """Test permutations, rebindings and escapes from a required branch."""
    base = model(group("reviews", fork("abc")))
    permutations_ok = 0
    for order in permutations("abc"):
        block = fork(order)
        for choice in (
            {"normal": [], "repair": [{"process": "fix"}]},
            {"repair": [{"process": "fix"}], "normal": []},
        ):
            next(b for b in block["branches"] if "decision" in b["steps"][0])["steps"][
                0
            ]["outcomes"] = choice
            changed = model(group("reviews", block))
            permutations_ok += all(compare(base, changed).values())
    changed = fork("abc")
    changed["branches"][2]["steps"][0]["outcomes"] = {
        "repair": [],
        "normal": [{"process": "fix"}],
    }
    escapes = {}
    for target in ("finish", "b"):
        flat = model(fork("abc"))
        next(e for e in flat.edges if e["source"] == "a")["target"] = target
        exported = flat.export()
        broken = fork("abc")
        broken["branches"][0]["steps"][0]["next"] = target
        try:
            model(broken)
        except ValueError as exc:
            escapes[target] = {
                "flat_join_edges": sum(
                    e["target"] == "join" for e in exported["edges"]
                ),
                "diagnostic": str(exc),
            }
        else:
            raise AssertionError("escaped branch accepted")
    return {
        "permutations_preserved": permutations_ok,
        "rebind": compare(base, model(group("reviews", changed))),
        "escapes": escapes,
    }


def substitution():
    """Vary just the incoming use of a shared inspection under a choice."""
    text = LAUNDRY.with_name("inspection.mini").read_text()
    original = Compiler(text)
    root, definition = yaml.safe_load_all(text)
    use = root["steps"][1]["outcomes"]["required"][0]
    use.pop("ref")
    use.update(deepcopy(definition))

    def compile_use():
        return Compiler(yaml.safe_dump_all([root, definition], sort_keys=False))

    inline = compile_use()
    use["process"] = "inspect_with_seal"
    use["steps"][0] = group(
        "verify_details", {"process": "verify"}, {"process": "check_seal"}
    )
    refined = compile_use()
    use["process"] = "inspect_with_retry"
    use["steps"][0]["steps"].insert(
        1, {"decision": "repeat", "outcomes": {"again": "verify", "done": []}}
    )
    loop = compile_use()

    def public(c):
        members = set(c.groups["incoming"]["members"])
        data = c.export()
        return {
            "nodes": canonical(n for n in data["nodes"] if n["id"] not in members),
            "edges": canonical(
                e
                for e in data["edges"]
                if not (e["source"] in members and e["target"] in members)
            ),
            "returns": c.groups["incoming"]["returns"],
            "other": c.groups["outgoing"],
        }

    def cycle(c):
        members = c.groups["incoming"]["members"]
        links = [
            (e["source"], e["target"])
            for e in c.edges
            if e["source"] in members and e["target"] in members
        ]

        def visits(node, path):
            return node in path or any(
                visits(t, path | {node}) for s, t in links if s == node
            )

        return visits(c.groups["incoming"]["entry"], set())

    return {
        "inline": compare(original, inline),
        "refined": compare(original, refined),
        "same_caller": [public(original) == public(c) for c in (refined, loop)],
        "reachable_internal_cycle": [cycle(c) for c in (original, refined, loop)],
    }


def laundry():
    """Compare a result permutation before and after distinguishing the continuations."""
    text = LAUNDRY.read_text()
    swap = (
        text.replace("return: acceptable", "return: tmp")
        .replace("return: corrected", "return: acceptable")
        .replace("return: tmp", "return: corrected")
    )

    def redirect(t):
        return Compiler(t.replace("corrected: []", "corrected: notify_customer"))

    return {
        "shared": compare(Compiler(text), Compiler(swap)),
        "separate": compare(redirect(text), redirect(swap)),
    }


def report():
    """Run the bounded comparisons."""
    return {
        "sequences": sequences(),
        "branches": branches(),
        "substitution": substitution(),
        "laundry": laundry(),
    }


if __name__ == "__main__":
    print(json.dumps(report(), sort_keys=True, indent=2))
