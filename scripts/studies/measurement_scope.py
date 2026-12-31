"""Private Wash & Fold measurement trial. Run as python -m scripts.studies.measurement_scope."""

import argparse
import csv
import hashlib
import json
from collections import defaultdict
from copy import deepcopy
from decimal import Decimal as D
from pathlib import Path

import yaml

from flo import api
from flo.process.analysis import analyze_process_timing
from scripts.experiments.miniflo import Compiler
from scripts.experiments.washnfold_control import (
    FIELDS,
    MANIFEST,
    ROOT,
    TEACHING_IDS,
    checked,
    require,
)

LAUNDRY = ROOT / "scripts/experiments/miniflo/laundry.mini"
TIMES = ["Queue Entry", "Setup Start", "Work Start", "Work End"]
FOLD = "fold_package"


def inputs(checkout):
    """Freeze observations, mapping and independently prepared per-order answers."""
    model = checkout / "tests/fixtures/ecosystem/book-model"
    manifest = json.loads(checked(model / "manifest.json", MANIFEST))
    mapping = json.loads(
        checked(
            model / "activity-mapping.json",
            manifest["artifacts_sha256"]["activity-mapping.json"],
        )
    )
    mapping = {k: TEACHING_IDS.get(v, v) for k, v in mapping.items()}

    def read(name):
        data = checked(
            checkout / "examples/white_belt" / name,
            manifest["observations"]["artifacts_sha256"][name],
        )
        return list(csv.DictReader(data.decode().splitlines()))

    records = defaultdict(list)
    for position, row in enumerate(read("event_log.csv"), 1):
        records[row["Order ID"]].append((position, mapping[row["Activity Name"]], row))
    answers = read("order_summary.csv")
    expected = {r["Order ID"]: r for r in answers}
    require(
        len(expected) == len(answers) == 39 and records.keys() == expected.keys(),
        "case drift",
    )
    return records, expected


def envelope(rows):
    """Use min/min/max/max for a single activity pass, in exact operating minutes."""
    return tuple(
        op(D(row[f"{field} (elapsed min)"]) for _, row in rows)
        for field, op in zip(TIMES, (min, min, max, max), strict=True)
    )


def collapse(records, classes):
    """Validate the fixture's one-pass, all-load policy before rolling up a case."""
    batches = defaultdict(list)
    counts = set()
    for position, step, row in records:
        require(int(row["Pass"]) == 1, "unsupported pass")
        counts.add(int(row["Compatible Loads"]))
        batches[step].append((position, row))
    require(len(counts) == 1, "inconsistent membership counts")
    count = counts.pop()
    required = set(classes) - {"fold_correction"}
    require(required <= batches.keys(), "missing required activity")
    loads = {}
    ledger = {}
    for step, rows in batches.items():
        if step in {"wash", "dry"}:
            ids = {r["Load ID"] for _, r in rows}
            require(
                "" not in ids and len(ids) == len(rows) == count,
                "missing or duplicate load",
            )
            loads[step] = ids
        else:
            require(len(rows) == 1, "unsupported repetition")
        q, s, w, e = envelope(rows)
        require(q <= s <= w <= e, "invalid envelope")
        va = classes[step] == "VA" and all(r["Rework Y/N"] == "N" for _, r in rows)
        ledger[step] = {
            "rows": sorted(pos for pos, _ in rows),
            "start": q,
            "end": e,
            "processing": e - w,
            "waiting": s - q,
            "setup": w - s,
            "value_add": e - w if va else D(0),
        }
    require(loads["wash"] == loads["dry"], "different load identities")
    require(
        ledger["dry"]["end"] == ledger[FOLD]["start"],
        "unreconciled dry-to-fold boundary",
    )
    return ledger


def summarize(ledger):
    """Count the selected serial contributions once and preserve source record identity."""
    ordered = sorted(ledger.values(), key=lambda x: (x["start"], x["end"]))
    cursor = ledger["dropoff"]["start"]
    seen = set()
    for part in ordered:
        require(cursor == part["start"], "gap or overlap")
        cursor = part["end"]
        require(not seen.intersection(part["rows"]), "record counted twice")
        seen.update(part["rows"])
    require(cursor == ledger["send_notification"]["end"], "changed completion")
    arrival = ledger["dropoff"]["start"]
    return dict(
        arrival=arrival,
        readiness=cursor,
        lead_time=cursor - arrival,
        activity_records=len(seen),
        correction_occurrences=int("fold_correction" in ledger),
        **{
            field: sum(a[field] for a in ordered)
            for field in ("processing", "waiting", "setup", "value_add")
        },
    )


def compare(records, expected, classes):
    """Check all case contributions and deadline memberships against the prepared CSV."""
    ledgers = {}
    for key, raw in records.items():
        ledger = collapse(raw, classes)
        totals = summarize(ledger)
        for field, label in FIELDS.items():
            require(totals[field] == D(expected[key][label]), f"{key}: {field} changed")
        eligible = totals["arrival"] <= 120
        missed = "NA" if not eligible else "Y" if totals["readiness"] > 600 else "N"
        require(
            expected[key]["Promise eligible Y/N"] == ("Y" if eligible else "N")
            and expected[key]["Promise missed Y/N/NA"] == missed,
            f"{key}: deadline changed",
        )
        ledgers[key] = ledger
    return ledgers


def revision(model):
    """Pin both the operation and its boundaries for this experiment only."""
    data = json.dumps([model.source, model.groups], sort_keys=True).encode()
    return hashlib.sha256(data).hexdigest()


def refine(text):
    """Retain the measured scope externally while replacing the task with finer work."""
    docs = list(yaml.safe_load_all(text))
    body = next(d for d in docs if d["process"] == "prepare")["steps"]
    original = body[0]
    require(original["process"] == FOLD, "unexpected activity")
    body[0] = {
        "process": FOLD,
        "name": original["name"],
        "steps": [{"process": "fold"}, {"process": "package"}],
    }
    model = Compiler(yaml.safe_dump_all(docs, sort_keys=False))
    model.export()
    prior = Compiler(text)
    scope = {
        "from": revision(prior),
        "to": revision(model),
        "occurrence": FOLD,
        "covers": ["fold", "package"],
        "original": next(n for n in prior.nodes if n["id"] == FOLD),
    }
    return model, json.loads(json.dumps(scope))


def bind(original, refined, scope):
    """Accept only the explicit historical whole, never grant its class to the children."""
    require(
        scope["from"] == revision(original) and scope["to"] == revision(refined),
        "stale revision",
    )
    key = scope["occurrence"]
    require(key == scope["original"]["id"] == FOLD, "wrong occurrence")
    require(
        refined.groups[key]["members"] == scope["covers"] == ["fold", "package"],
        "wrong coverage",
    )
    before = next(n for n in original.nodes if n["id"] == key)
    require(before == scope["original"], "changed historical scope")
    require(
        all(
            not {"cycle_time", "value_class"} & n.keys()
            for n in refined.nodes
            if n["id"] in scope["covers"]
        ),
        "unexpected child evidence",
    )
    # Contract this specific two-step sequence and compare every crossing edge.
    members = scope["covers"]
    internal = []
    crossing = []
    for edge in refined.edges:
        if edge["source"] in members and edge["target"] in members:
            internal.append(edge)
            continue
        crossing.append(
            {
                k: key if k in {"source", "target"} and v in members else v
                for k, v in edge.items()
            }
        )
    require(
        internal == [{"source": "fold", "target": "package"}]
        and crossing == original.edges,
        "changed operational boundary",
    )
    require(
        refined.groups["prepare"]["members"]
        == members + original.groups["prepare"]["members"][1:],
        "changed Prepare membership",
    )
    return classifications(refined) | {key: before["value_class"]}


def classifications(model):
    """Use stable measured IDs, independent of display text."""
    return {n["id"]: n["value_class"] for n in model.nodes if "value_class" in n}


def timing(model):
    """Read real FLO static analysis independently of case reconstruction."""
    result = api.validate(yaml.safe_dump(model.source, sort_keys=False))
    if not result.ok or result.value is None:
        raise ValueError(str(result.diagnostics))
    return analyze_process_timing(result.value)


def notification(definition, refs):
    """Repeat a staging definition and expose each queue outside the definition."""
    steps = [{"start": "begin"}]
    for i, ref in enumerate(refs):
        steps.extend(
            [
                {
                    "queue": f"q{i}",
                    "wait_time": {"ref": f"{ref}__stage_collection.wait_time"},
                },
                {"ref": "notify_customer", "id": f"use{i}"},
            ]
        )
    steps.append({"end": "end"})
    return Compiler(
        yaml.safe_dump_all(
            [{"process": "notice", "name": "Notice", "steps": steps}, definition]
        )
    )


def check_alias(model, pin, queue, occurrence):
    """Compare an explicit intended occurrence with the actual alias destination."""
    require(pin == revision(model), "stale revision")
    node = next(n for n in model.nodes if n["id"] == queue)
    target = node["wait_time"]["ref"].removesuffix(".wait_time")
    require(target in model.groups[occurrence]["members"], "wrong wait occurrence")


def rejects(operation, reason):
    """Check an expected diagnostic rather than silently swallowing errors."""
    try:
        operation()
    except ValueError as exc:
        require(reason in str(exc), str(exc))
        return
    raise ValueError(f"missed {reason}")


def alias_trial(text):
    """Contrast an unresolved link with a plausible but incorrect live link."""
    definition = next(
        d for d in yaml.safe_load_all(text) if d["process"] == "notify_customer"
    )
    waits = {}
    for name, refs in {
        "once": ["use0"],
        "twice": ["use0", "use1"],
        "wrong": ["use0", "use0"],
    }.items():
        model = notification(definition, refs)
        pin = revision(model)
        waits[name] = timing(model).paths[0].totals.wait_time_seconds / 60
        if name == "wrong":
            rejects(
                lambda model=model, pin=pin: check_alias(model, pin, "q1", "use1"),
                "wrong wait occurrence",
            )
        else:
            for i in range(len(refs)):
                check_alias(model, pin, f"q{i}", f"use{i}")
    require(
        waits["twice"] == waits["wrong"] == 2 * waits["once"],
        "wait counterexample changed",
    )
    stale = notification(definition, ["retired"])
    rejects(lambda: timing(stale), "E1507")
    return waits


def select(whole=None, parts=None, *, use=None, extra_setup=0):
    """Toy serial minutes for one comparable measure, with explicit coverage choices."""
    require(use in {None, "whole", "parts"}, "unknown selection")
    components = None if parts is None or None in parts else sum(parts)
    choices = {"whole": whole, "parts": components}
    available = [k for k, v in choices.items() if v is not None]
    if use is None and len(available) == 1:
        use = available[0]
    value = choices.get(use)
    return {
        **choices,
        "component_observations": parts,
        "selected": use,
        "additional_setup": extra_setup,
        "total": None if value is None else value + extra_setup,
        "reason": None
        if value is not None
        else "overlapping coverage"
        if use is None and available
        else "missing coverage",
    }


def coverage_trial():
    """Check that matching numbers cannot authorize double counting."""
    return {
        "whole_only": select(10),
        "parts_only": select(parts=[4, 6]),
        "equal": select(10, [4, 6]),
        "disagree": select(12, [4, 6]),
        "choose_whole": select(12, [4, 6], use="whole"),
        "choose_parts": select(12, [4, 6], use="parts"),
        "separate_setup": select(parts=[4, 6], extra_setup=2),
        "zero": select(parts=[0]),
        "empty_path": select(parts=[]),
        "unknown": select(parts=[None]),
    }


def waits(records, ledgers, model):
    """Compare populations behind the two visible wash waits and modeled paths."""
    raw = [
        D(r["W/T (min)"])
        for case in records.values()
        for _, step, r in case
        if step == "wash"
    ]
    first = [case["wash"]["waiting"] for case in ledgers.values()]
    result = {}
    for step, values, unit in [
        ("wash_release_queue", first, "order"),
        ("wash", raw, "load"),
    ]:
        profile = next(n["wait_time"] for n in model.nodes if n["id"] == step)
        mean = round(sum(values) / len(values), 1)
        require(
            profile["observation_unit"] == unit
            and profile["observation_count"] == len(values)
            and D(str(profile["results"]["mean"]["value"])) == mean,
            "different wash population",
        )
        result[step] = {"mean": mean, "unit": unit, "n": len(values)}
    result["static_path_waits"] = sorted(
        p.totals.wait_time_seconds / 60 for p in timing(model).paths
    )
    result["mean_order_wait"] = round(
        sum(summarize(case)["waiting"] for case in ledgers.values()) / len(ledgers), 4
    )
    docs = list(yaml.safe_load_all(LAUNDRY.read_text()))
    next(d for d in docs if d["process"] == "clean")["steps"][0]["wait_time"].pop(
        "analysis_input"
    )
    unselected = timing(Compiler(yaml.safe_dump_all(docs, sort_keys=False)))
    require(
        not unselected.timing_complete
        and unselected.missing_timing_node_ids == ("wash",),
        "unselected wait silently ignored",
    )
    result["unselected_load_wait_missing"] = unselected.missing_timing_node_ids
    return result


def trial(checkout):
    """Keep original observations and test changing the model without relabeling data."""
    text = LAUNDRY.read_text()
    records, expected = inputs(checkout)
    base = Compiler(text)
    flat = api.export((ROOT / "examples/reference/book_washnfold.flo").read_text())
    if not flat.ok or flat.value is None:
        raise ValueError(str(flat.diagnostics))
    payload = json.loads(flat.value)
    grouped = base.export()
    for key in ("nodes", "edges"):
        require(
            sorted(json.dumps(x, sort_keys=True) for x in payload[key])
            == sorted(json.dumps(x, sort_keys=True) for x in grouped[key]),
            f"{key} changed",
        )
    classes = {
        n["id"]: n["value_class"] for n in payload["nodes"] if "value_class" in n
    }
    ledgers = compare(records, expected, classes)
    require(
        ledgers == compare(records, expected, classifications(base)), "grouping drift"
    )
    refined, scope = refine(text)
    retained = bind(base, refined, scope)
    require(ledgers == compare(records, expected, retained), "refinement drift")
    missing = timing(refined).missing_timing_node_ids
    require(set(missing) == set(scope["covers"]), "invented child timings")
    renamed = Compiler(text.replace("Reunite, fold, and package", "Fold and pack"))
    require(renamed.export() != grouped, "label did not change")
    rejects(lambda: bind(renamed, refined, scope), "stale revision")
    rejects(lambda: bind(base, refined, scope | {"covers": ["fold"]}), "wrong coverage")
    require(
        compare(records, expected, classifications(renamed)) == ledgers, "label drift"
    )
    docs = list(yaml.safe_load_all(text))
    fold = next(d for d in docs if d["process"] == "prepare")["steps"][0]
    fold["value_class"] = "RNVA"
    changed = Compiler(yaml.safe_dump_all(docs, sort_keys=False))
    changed.export()
    require(
        classifications(changed) == classes | {FOLD: "RNVA"}, "wrong sensitivity change"
    )
    scenario = {}
    revised_classes = classifications(changed)
    for key, case in ledgers.items():
        revised = collapse(records[key], revised_classes)
        require(
            revised == case | {FOLD: case[FOLD] | {"value_add": 0}},
            "unrelated contribution changed",
        )
        scenario[key] = summarize(revised)
    sample = deepcopy(records["WNF-003"])
    dry = next(r for _, step, r in sample if step == "dry" and r["Load ID"] == "L2")
    dry["Load ID"] = "L3"
    rejects(lambda: collapse(sample, classes), "different load identities")
    lead = sum(summarize(c)["lead_time"] for c in ledgers.values())
    require(sum(s["lead_time"] for s in scenario.values()) == lead, "lead drift")
    va = sum(summarize(c)["value_add"] for c in ledgers.values())
    alternate = sum(v["value_add"] for v in scenario.values())
    traces = {}
    for key in ("WNF-003", "WNF-006"):
        case = ledgers[key]
        prepare = [case[n] for n in base.groups["prepare"]["members"] if n in case]
        require(
            prepare[-1]["end"] == case["stage_collection"]["start"],
            "wrong Prepare boundary",
        )
        traces[key] = {
            "order": summarize(case),
            "prepare_elapsed": prepare[-1]["end"] - prepare[0]["start"],
            "contributions": case,
        }
    return {
        "control_manifest": MANIFEST,
        "scope": {k: v for k, v in scope.items() if k != "original"},
        "cases_compared": len(ledgers),
        "records": sum(map(len, records.values())),
        "missing_component_times": missing,
        "deadline_eligible": sum(x["arrival"] <= 120 for x in scenario.values()),
        "misses": sum(
            x["arrival"] <= 120 and x["readiness"] > 600 for x in scenario.values()
        ),
        "corrections": sum(x["correction_occurrences"] for x in scenario.values()),
        "lead": lead,
        "va": va,
        "va_after_rnva": alternate,
        "pce_percent": round(100 * va / lead, 8),
        "pce_after_rnva": round(100 * alternate / lead, 8),
        "waits": waits(records, ledgers, base),
        "alias_path_waits": alias_trial(text),
        "synthetic": coverage_trial(),
        "traces": traces,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("checkout", type=Path)
    print(json.dumps(trial(parser.parse_args().checkout), indent=2, default=float))
