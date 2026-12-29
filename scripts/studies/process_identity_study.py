"""Study I. Compare projections of exported descriptions and mapped observations."""

import json
import sys
from collections import Counter
from decimal import Decimal
from pathlib import Path

import yaml

import flo
from scripts.studies.measurement_scope import ROOT, inputs


def export(source):
    """Compile through the public JSON export."""
    result = flo.export(source)
    if not result.ok or result.value is None:
        raise ValueError(result)
    return json.loads(result.value)


def reference(name):
    """Read a checked-in reference source."""
    return export((ROOT / "examples/reference" / f"{name}.flo").read_text())


def site(tasks, dryer="electric", operator="staff"):
    """Small fictional site. Keep the equipment inventory separate from performers."""
    steps = [{"id": "start", "kind": "start", "name": "Order received"}]
    for task in tasks:
        steps.append(
            {
                "id": task,
                "name": task.title(),
                "kind": "task",
                "performed_by": [operator if task == "dry" else "staff"],
            }
        )
    steps.append({"id": "end", "kind": "end", "name": "Order ready"})
    resources = [
        {"id": "dryer", "name": dryer, "kind": "equipment"},
        {"id": "staff", "name": "Staff", "kind": "person"},
    ]
    if operator != "staff":
        resources.append({"id": operator, "name": "Contractor", "kind": "person"})
    return export(
        yaml.safe_dump(
            {
                "spec_version": "0.1",
                "process": {
                    "id": "site",
                    "name": "Laundry",
                    "version": 1,
                    "resources": resources,
                },
                "steps": steps,
            }
        )
    )


def route(model):
    """Compare local IDs, kinds and outcome-labelled adjacency."""
    return (
        sorted((n["id"], n["kind"]) for n in model["nodes"]),
        sorted(
            (e["source"], e["target"], e.get("outcome", "")) for e in model["edges"]
        ),
    )


def compare(left, right):
    """Isolate routing, inventory and node changes."""

    def nodes(model):
        return {n["id"]: n for n in model["nodes"]}

    a, b = nodes(left), nodes(right)
    changed = {}
    for key in sorted(a.keys() & b.keys()):
        fields = sorted(
            k for k in a[key].keys() | b[key].keys() if a[key].get(k) != b[key].get(k)
        )
        if fields:
            changed[key] = fields
    return {
        "same_route": route(left) == route(right),
        "same_inventory": left["process"].get("resources")
        == right["process"].get("resources"),
        "added": sorted(b.keys() - a.keys()),
        "removed": sorted(a.keys() - b.keys()),
        "changed_fields": changed,
    }


def inspection_trials(ordinary, inspected):
    """Group different histories by what a recorder without inspection can see."""
    worlds = {
        "domestic": ordinary,
        "commercial_waived": ordinary,
        "commercial_unauthorized": ordinary,
        "commercial_performed": inspected,
    }
    return {
        "complete": len(set(worlds.values())),
        "blind": len({tuple(x for x in t if x != "inspect") for t in worlds.values()}),
        "worlds": len(worlds),
    }


def models():
    """Exercise reference and controlled comparisons."""
    standard = ("wash", "dry", "fold", "notify")
    commercial = (*standard[:-1], "inspect", "notify")
    base = site(standard)
    book = reference("book_washnfold")
    old = reference("washnfold")
    current = reference("riverside/current")
    proposed = reference("riverside/proposed")
    return {
        "inspection_trials": inspection_trials(standard, commercial),
        "references": [
            [
                m["process"]["id"],
                m["process"]["version"],
                sorted(e["source"] for e in m["edges"] if e["target"] == "end"),
            ]
            for m in (old, book, current, proposed)
        ],
        "riverside": compare(current, proposed),
        "equipment": compare(base, site(standard, dryer="gas")),
        "extra_inspection": compare(base, site(commercial)),
        "reordered": compare(
            site(commercial), site(("wash", "dry", "inspect", "fold", "notify"))
        ),
        "outsourced": compare(base, site(standard, operator="vendor")),
        "book_check_exits": sorted(
            e["outcome"] for e in book["edges"] if e["source"] == "packaging_check"
        ),
    }


def traces(records):
    """Use order-level sequences. Forget times and flags after sorting."""
    full = Counter()
    for rows in records.values():
        ordered = sorted(
            rows, key=lambda r: (Decimal(r[2]["Work Start (elapsed min)"]), r[0])
        )
        full[tuple(step for _, step, _ in ordered)] += 1

    def project(hidden):
        counts = Counter()
        for trace, n in full.items():
            # Represent each load activity once per order in this single-pass fixture.
            steps = tuple(
                step
                for i, step in enumerate(trace)
                if step not in hidden
                and (step not in {"wash", "dry"} or step not in trace[:i])
            )
            counts[" ".join(steps)] += n
        return counts

    return {
        "events": sum(map(len, records.values())),
        "sequences": {" ".join(t): n for t, n in full.items()},
        "order_projection": project(set()),
        "without_correction": project({"fold_correction"}),
        "orders_with_check": sum(n for t, n in full.items() if "packaging_check" in t),
    }


if __name__ == "__main__":
    records, _ = inputs(Path(sys.argv[1]))
    print(
        json.dumps(
            {"models": models(), "observations": traces(records)},
            indent=2,
            sort_keys=True,
        )
    )
