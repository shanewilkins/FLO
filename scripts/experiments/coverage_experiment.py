"""Challenge coverage with existing FLO forms and an isolated alternative accounting rule."""

import argparse
import json
from copy import deepcopy
from decimal import Decimal
from itertools import product
from pathlib import Path

import yaml

from scripts.experiments.washnfold_control import require
from scripts.studies.measurement_scope import (
    LAUNDRY,
    Compiler,
    classifications,
    compare,
    inputs,
    notification,
    timing,
)


def measure(minutes, selected=True):
    """Make a synthetic one-order profile for a controlled test of selection."""
    return {
        "basis": "estimated",
        "results": {"mean": {"method": "mean", "value": minutes, "unit": "min"}},
        "primary": "mean",
        "observation_count": 1,
        "observation_unit": "order",
        "cohort": "Synthetic order",
        "aggregation_level": "activity",
        **({"analysis_input": "mean"} if selected else {}),
    }


def compile_case(steps, **fields):
    """Lower shorthand to current syntax and verify the public export."""
    model = Compiler(
        yaml.safe_dump(
            {
                "process": "trial",
                "name": "Trial",
                "steps": [{"start": "begin"}, *steps, {"end": "finish"}],
                **fields,
            },
            sort_keys=False,
        )
    )
    model.export()
    return model


def path(model):
    """Separate the known subtotal from a complete modeled result."""
    analysis = timing(model)
    require(len(analysis.paths) == 1, "expected a single path")
    return {
        "known_minutes": None
        if analysis.paths[0].totals.elapsed_time_seconds is None
        else analysis.paths[0].totals.elapsed_time_seconds / 60,
        "complete_minutes": None
        if analysis.modeled_lead_time_seconds is None
        else analysis.modeled_lead_time_seconds / 60,
        "missing": list(analysis.missing_timing_node_ids),
    }


def fold_case(mask, whole=10):
    """Preserve all profiles while varying only the three analysis selectors."""
    parent, fold, package = mask
    return compile_case(
        [
            {
                "subprocess": "fold_package",
                "cycle_time": measure(whole, parent),
                "steps": [
                    {"process": "fold", "cycle_time": measure(4, fold)},
                    {"process": "package", "cycle_time": measure(6, package)},
                ],
            }
        ]
    )


def exact_cover(model, field):
    """Try the proposed semantics on one pure group of disjoint serial parts."""
    parent, fold, package = model.nodes[1:-1]
    require(
        all(n["subprocess_parent"] == parent["id"] for n in [fold, package]),
        "unexpected boundary",
    )
    selected = {}
    for n in (parent, fold, package):
        profile = n.get(field, {})
        if "analysis_input" in profile:
            result = profile["results"][profile["analysis_input"]]
            require(
                result["unit"] == "min"
                and result["method"] == "mean"
                and profile["observation_count"] == 1
                and profile["observation_unit"] == "order"
                and profile["cohort"] == "Synthetic order",
                "outside serial trial",
            )
            selected[n["id"]] = result["value"]
    if parent["id"] in selected:
        if len(selected) > 1:
            return "overlap"
    elif len(selected) < 2:
        return "incomplete"
    return sum(selected.values())


def selection_trial():
    """Exhaust all choices and challenge assumptions about parent work."""
    rows = {}
    for mask in product([False, True], repeat=3):
        model = fold_case(mask)
        rows["".join(str(int(x)) for x in mask)] = {
            **path(model),
            "pure_group_minutes": exact_cover(model, "cycle_time"),
        }
    separate = fold_case((False, True, True))
    separate.nodes[1]["changeover_time"] = measure(2)
    # Whole setup is independent of processing. No child setup is selected.
    rows["setup_at_whole"] = {
        "cycle": exact_cover(separate, "cycle_time"),
        "setup": exact_cover(separate, "changeover_time"),
        "current": path(separate),
    }
    rows["different_whole"] = {
        key: exact_cover(fold_case(mask, 12), "cycle_time")
        for key, mask in [
            ("whole", (True, False, False)),
            ("parts", (False, True, True)),
            ("both", (True, True, True)),
        ]
    }
    root = compile_case(
        [{"process": "fold"}, {"process": "package"}], lead_time=measure(12)
    )
    a = timing(root)
    require(
        a.supplied_lead_time is not None and a.modeled_lead_time_seconds is None,
        "supplied time substituted",
    )
    rows["standalone"] = {
        "supplied_elapsed": a.supplied_lead_time["results"]["mean"]["value"],
        "missing": list(a.missing_timing_node_ids),
    }
    return rows


def notice_trial(definition):
    """Compare copied data, an explicit alias and a locally scoped alias."""
    external = notification(definition, ["use0", "use1"])
    local = deepcopy(definition)
    local["steps"].insert(
        0, {"queue": "notice", "wait_time": {"ref": "stage_collection.wait_time"}}
    )
    root = {
        "process": "twice",
        "name": "Twice",
        "steps": [
            {"start": "begin"},
            {"ref": "notify_customer", "id": "use0"},
            {"ref": "notify_customer", "id": "use1"},
            {"end": "end"},
        ],
    }
    internal = Compiler(yaml.safe_dump_all([root, local], sort_keys=False))
    internal.export()
    refs = [n["wait_time"]["ref"] for n in internal.nodes if n["kind"] == "queue"]
    require(
        refs
        == ["use0__stage_collection.wait_time", "use1__stage_collection.wait_time"],
        "alias escaped",
    )

    def wait(model):
        return timing(model).paths[0].totals.wait_time_seconds / 60

    copied = deepcopy(internal)
    for queue in copied.nodes:
        if queue["kind"] == "queue":
            target = queue["wait_time"]["ref"].removesuffix(".wait_time")
            work = next(n for n in copied.nodes if n["id"] == target)
            queue["wait_time"] = deepcopy(work["wait_time"])
    copied.export()
    return {
        "outside": wait(external),
        "inside": wait(internal),
        "copies": wait(copied),
        "targets": refs,
        "external_entry": external.groups["use0"]["entry"],
        "internal_entry": internal.groups["use0"]["entry"],
    }


def wash_trial(text):
    """Challenge aliases, provenance, sample context and analytical selection on the same paths."""
    variants = {}
    for mode in (
        "original",
        "alias",
        "same_provenance",
        "unselect_load",
        "unselect_order",
        "same_level",
        "order_filter",
    ):
        model = Compiler(text)
        steps = {n["id"]: n for n in model.nodes}
        release = steps["wash_release_queue"]["wait_time"]
        load = steps["wash"]["wait_time"]
        if mode == "alias":
            steps["wash_release_queue"]["wait_time"] = {"ref": "wash.wait_time"}
        elif mode == "same_provenance":
            # A common dataset name supplies no information about overlap.
            release["evidence_ref"] = load["evidence_ref"] = "trial:friday91"
        elif mode == "order_filter":
            for node in model.nodes:
                for field in ("cycle_time", "wait_time", "changeover_time"):
                    profile = node.get(field, {})
                    if profile.get("observation_unit") == "load":
                        profile.pop("analysis_input")
        elif mode == "same_level":
            load["aggregation_level"] = release["aggregation_level"]
        elif mode.startswith("unselect"):
            (release if mode == "unselect_order" else load).pop("analysis_input")
        exported = model.export()
        analysis = timing(model)
        variants[mode] = {
            "known_wait_minutes": sorted(
                p.totals.wait_time_seconds / 60 for p in analysis.paths
            ),
            "complete": analysis.timing_complete,
            "missing": list(analysis.missing_timing_node_ids),
            "retains_order_profile": any(
                n["id"] == "wash_release_queue"
                and n["wait_time"].get("observation_unit") == "order"
                for n in exported["nodes"]
            ),
        }
    return variants


def interval_trial():
    """Hold both duration profiles fixed while varying when the second load queues."""
    scenarios = {}
    for name, start in [("together", Decimal("0")), ("staggered", Decimal("2.4"))]:
        spans = [(Decimal(0), Decimal("2.4")), (start, start + Decimal("3.6"))]
        delays = [b - a for a, b in spans]
        first = min(b for _, b in spans)
        union = sum(delays) - max(
            0, min(b for _, b in spans) - max(a for a, _ in spans)
        )
        scenarios[name] = {
            "first_release": first,
            "load_waits": delays,
            "any_load_waiting": union,
        }
    return scenarios


def order_projection(model, ledger, outcome=None):
    """Generate a separate order-only modeled projection from reconstructed contributions."""
    derived = deepcopy(model)
    derived.source["process"]["id"] = "friday91_order_projection"
    derived.source["process"]["name"] = "Friday 91 order envelopes (derived trial)"
    if outcome:
        derived.source["process"]["id"] += "_" + outcome
        derived.source["process"]["name"] += " " + outcome
    fields = {
        "wait_time": "waiting",
        "cycle_time": "processing",
        "changeover_time": "setup",
    }
    for node in derived.nodes:
        key = node["id"]
        if key == "wash_release_queue":
            node["wait_time"] = {"ref": "wash.wait_time"}
        if node["kind"] != "task":
            continue
        cases = [
            case[key]
            for case in ledger.values()
            if key in case
            and (
                outcome is None
                or ("fold_correction" in case) == (outcome == "corrected")
            )
        ]
        cohort = outcome or ("corrected" if key == "fold_correction" else "all")
        for field, metric in fields.items():
            if not cases:
                node[field].pop("analysis_input", None)
                continue
            value = sum(c[metric] for c in cases) / len(cases)
            node[field] = {
                "basis": "simulated",
                "results": {
                    "mean": {"method": "mean", "value": float(value), "unit": "min"}
                },
                "analysis_input": "mean",
                "primary": "mean",
                "observation_unit": "order",
                "observation_count": len(cases),
                "aggregation_level": "order",
                "observation_window": "Representative Friday",
                "cohort": f"Friday 91 {cohort} orders",
                "evidence_ref": f"trial:friday91/order-envelope/{cohort}/{key}/{metric}",
            }
    derived.export()
    return derived


def projection_trial(model, ledger):
    """Check the cohort identity and try to falsify it for each outcome separately."""
    derived = order_projection(model, ledger)
    a = timing(derived)
    require(a.timing_complete and len(a.paths) == 2, "incomplete projection")
    report = {}
    modeled = Decimal(0)
    observed = Decimal(0)
    for route in a.paths:
        corrected = "fold_correction" in route.node_ids
        sample = [
            case for case in ledger.values() if ("fold_correction" in case) == corrected
        ]
        minutes = Decimal(str(route.totals.wait_time_seconds)) / 60
        total = sum(n["waiting"] for case in sample for n in case.values())
        modeled += len(sample) * minutes
        observed += total
        outcome = "corrected" if corrected else "ordinary"
        specific = timing(order_projection(model, ledger, outcome))
        matched = next(p for p in specific.paths if p.node_ids == route.node_ids)
        require(matched.complete, "missing timing on selected path")
        conditional = Decimal(str(matched.totals.wait_time_seconds)) / 60
        require(
            abs(conditional * len(sample) - total) < Decimal("1e-8"), "route mismatch"
        )
        report[outcome] = {
            "cohort_matched_wait": round(conditional, 4),
            "n": len(sample),
            "modeled_wait": round(minutes, 4),
            "actual_mean_wait": round(total / len(sample), 4),
        }
    require(abs(modeled - observed) < Decimal("1e-8"), "cohort mismatch")
    report["weighted_mean_wait"] = round(modeled / len(ledger), 4)
    report["actual_mean_wait"] = round(observed / len(ledger), 4)
    return report


def trial(checkout):
    """Verify the original question against the pinned empirical comparison."""
    text = LAUNDRY.read_text()
    definition = next(
        d for d in yaml.safe_load_all(text) if d["process"] == "notify_customer"
    )
    records, expected = inputs(checkout)
    model = Compiler(text)
    ledger = compare(records, expected, classifications(model))
    # Use row-level identities and the independently specified order convention.
    first_total = load_total = Decimal(0)
    for key, case in records.items():
        washes = [r for _, step, r in case if step == "wash"]
        first = min(Decimal(r["Setup Start (elapsed min)"]) for r in washes) - min(
            Decimal(r["Queue Entry (elapsed min)"]) for r in washes
        )
        require(first == ledger[key]["wash"]["waiting"], "changed order wait")
        first_total += first
        load_total += sum(Decimal(r["W/T (min)"]) for r in washes)
    return {
        "fold": selection_trial(),
        "staging": notice_trial(definition),
        "washer": wash_trial(text),
        "order_projection": projection_trial(model, ledger),
        "interval_counterexample": interval_trial(),
        "friday91": {
            "order_release_minutes": first_total,
            "load_wait_minutes": load_total,
            "orders": len(ledger),
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    print(json.dumps(trial(parser.parse_args().checkout), indent=2, default=float))
