"""Study III. Compare what six pairs of descriptions let observers recover."""

import json
from collections import defaultdict
from itertools import permutations

from scripts.experiments.miniflo import Compiler
from scripts.studies.measurement_scope import LAUNDRY
from scripts.studies.process_identity_study import reference


def fixture(name):
    """Resolve a private miniFLO fixture and check the public export."""
    compiler = Compiler(LAUNDRY.with_name(name + ".mini").read_text())
    return compiler.export()["edges"], compiler.groups


def schedules(serial):
    """Enumerate two start/finish pairs with distinct event positions."""
    result = set()
    for events in permutations(("A+", "A-", "B+", "B-")):
        if any(events.index(k + "+") > events.index(k + "-") for k in "AB"):
            continue
        if not serial or events[1].endswith("-"):
            result.add(events)
    return result


def reviews():
    """Compare legal overlap and assignment on the Riverside review fragment."""
    model = reference("riverside/current")
    tasks = sorted(e["target"] for e in model["edges"] if e["source"] == "split")
    divided = {n["id"]: n["performed_by"] for n in model["nodes"] if n["id"] in tasks}
    team = sorted({person for people in divided.values() for person in people})
    shared = dict.fromkeys(tasks, team)
    free, serial = schedules(False), schedules(True)

    def ends(runs):
        return sorted({"".join(x[0] for x in run if x.endswith("-")) for run in runs})

    return {
        "tasks": tasks,
        "parallel_finishes": ends(free),
        "serial_finishes": ends(serial),
        "parallel_only": sorted(free - serial),
        "divided": divided,
        "shared": shared,
        "same_team": set(team) == {p for people in shared.values() for p in people},
        "changed_assignments": sorted(k for k in divided if divided[k] != shared[k]),
    }


def inspections():
    """Follow the acceptable path with incoming inspection required or waived."""
    edges, groups = fixture("inspection")
    names = {g["entry"]: k for k, g in groups.items()}
    result = {}
    for answer in ("waived", "required"):
        node = "receive"
        uses = []
        for _ in range(len(edges)):
            if node == "complete":
                break
            if node in names:
                uses.append(names[node])
            (node,) = (
                e["target"]
                for e in edges
                if e["source"] == node
                and e.get("outcome") in (None, answer, "acceptable")
            )
        if node != "complete":
            raise ValueError("inspection path did not complete")
        result[answer] = {
            "uses": uses,
            "definitions": sorted({groups[k]["definition"] for k in uses}),
        }
    return result


def freedom(confirmed=()):
    """Separate uncertainty over policies from alternatives under one policy."""
    results = {}
    for name, policies in {
        "either": [{"AB", "BA"}],
        "unknown": [{"AB"}, {"BA"}, {"AB", "BA"}],
    }.items():
        policies = [policy for policy in policies if set(confirmed) <= policy]
        if not policies:
            raise ValueError("no compatible policies")
        results[name] = {
            "possible": sorted(set.union(*policies)),
            "established": sorted(set.intersection(*policies)),
            "both_permitted": sorted({len(p) == 2 for p in policies}),
        }
    return results


def completion(edges):
    """Find terminal and repeatable paths in a finite, unguarded review graph."""
    successors = defaultdict(list)
    for edge in edges:
        successors[edge["source"]].append(edge["target"])
    cycles = []
    terminals = set()

    def visit(node, path):
        if node in path:
            cycles.append((*path[path.index(node) :], node))
        elif not successors[node]:
            terminals.add(node)
        else:
            for child in successors[node]:
                visit(child, (*path, node))

    visit("referral_order", ())
    return {
        "terminals": sorted(terminals),
        "cycles": cycles,
        "can_complete": "intake_scope_end" in terminals,
        "must_complete": terminals == {"intake_scope_end"} and not cycles,
    }


def standards():
    """Hold a complete activity history fixed under two stipulated requirements."""
    history = ("fold", "inspect", "correct", "notify")
    initial = "inspect" in history[history.index("fold") + 1 : history.index("correct")]
    repeat = (
        "inspect" in history[history.index("correct") + 1 : history.index("notify")]
    )
    results = {"initial_check": initial, "repeat_after_correction": initial and repeat}
    return {"history": history, "satisfies": results}


def report():
    """Run all paired comparisons without a partner checkout."""
    edges, _ = fixture("riverside")
    direct = [e for e in edges if e.get("outcome") != "no"]
    return {
        "reviews": reviews(),
        "inspection": inspections(),
        "order": freedom(),
        "after_confirming_AB": freedom(("AB",)),
        "completion": {"direct": completion(direct), "return": completion(edges)},
        "standards": standards(),
    }


if __name__ == "__main__":
    print(json.dumps(report(), indent=2, sort_keys=True))
